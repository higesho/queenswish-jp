// exe UI strings: queenswish_jp\exe_strings.tsv (UTF-8, tab separated)
//   rva(hex)  english(escaped)  japanese(escaped, UTF-8)  code refs  pointer refs
// code refs: "disp_rva+offset:tail,..." -- the disp32 of an instruction that points at (string + offset);
//            offset > 0 for inlined copies that load the string in pieces; ":r" = [imagebase + index + rva].
// pointer refs: "rva,..." -- 64-bit pointers to the string in data tables.
// The rvas are those of Steam v1.2 and are only hints. At start-up every string is looked up by its
// English text, and its references are found by one pass over .text (RIP-relative operands and
// [base + index + rva] operands) and over the base relocations (pointers). A string is replaced only
// when the references found match the kinds and number listed for it; otherwise it stays English.
// Each translated string is copied (as EUC-JP) into a block allocated within 2 GB of the exe, and
// every reference is redirected to it. The exe's own bytes stay as they are (except char arrays).
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

extern void jp_log(const char *fmt, ...);
extern char g_dataDirExt[MAX_PATH];

static BYTE *g_xbase;
static BYTE *g_pool, *g_poolEnd, *g_poolCur;

#define MAX_CAND 16
#define MAX_REF 32

typedef struct
{
    int off, tail; // tail < 0: [imagebase + index + rva]
} Ref;

typedef struct
{
    uint32_t hint;
    char *en, *euc;
    int enLen, n, arr; // arr: size of a char array written in place (0 = redirected)
    int nref, nptr;
    Ref ref[MAX_REF];
    uint32_t site[MAX_REF]; // Steam v1.2 disp rvas (test check only)
    int ncand;
    BYTE *cand[MAX_CAND];
    BYTE *chosen;
} Row;

typedef struct
{
    uint64_t key; // RIP target address, or rva for [base + index + rva]
    int row, cand, off, byRva;
} Ent;

typedef struct
{
    int row, cand, off, tail; // tail -2: pointer
    BYTE *site;
} Hit;

static Row *g_rows;
static int g_nrows;
static Ent *g_ents;
static int g_nents;
static Hit *g_hits;
static int g_nhits, g_capHits;

static void *alloc_near(size_t size)
{
    IMAGE_DOS_HEADER *dos = (IMAGE_DOS_HEADER *)g_xbase;
    IMAGE_NT_HEADERS64 *nt = (IMAGE_NT_HEADERS64 *)(g_xbase + dos->e_lfanew);
    uint64_t p = ((uint64_t)g_xbase + nt->OptionalHeader.SizeOfImage + 0xFFFF) & ~0xFFFFull;
    int i;
    for (i = 0; i < 4096; i++, p += 0x10000)
    {
        void *r = VirtualAlloc((void *)p, size, MEM_RESERVE | MEM_COMMIT, PAGE_READWRITE);
        if (r)
            return r;
    }
    return NULL;
}

static void unescape(char *s)
{
    char *d = s;
    while (*s)
    {
        if (*s == '\\' && s[1])
        {
            s++;
            switch (*s)
            {
            case 'n': *d++ = '\n'; break;
            case 't': *d++ = '\t'; break;
            case 'r': *d++ = '\r'; break;
            case 'x':
            {
                int v = 0, k;
                for (k = 1; k <= 2 && s[k]; k++)
                    v = v * 16 + (s[k] <= '9' ? s[k] - '0' : (s[k] | 0x20) - 'a' + 10);
                *d++ = (char)v;
                s += 2;
                break;
            }
            default: *d++ = *s;
            }
            s++;
        }
        else
            *d++ = *s++;
    }
    *d = 0;
}

static int to_euc(const char *utf8, char *out, int cap)
{
    WCHAR w[2048];
    int n = MultiByteToWideChar(CP_UTF8, 0, utf8, -1, w, 2048);
    if (n <= 0)
        return -1;
    n = WideCharToMultiByte(20932, 0, w, -1, out, cap, NULL, NULL);
    return n > 0 ? n - 1 : -1;
}

static IMAGE_NT_HEADERS64 *nt_of(void)
{
    IMAGE_DOS_HEADER *dos = (IMAGE_DOS_HEADER *)g_xbase;
    return (IMAGE_NT_HEADERS64 *)(g_xbase + dos->e_lfanew);
}

static int in_image(uint64_t rva)
{
    return rva > 0x1000 && rva + 8 < nt_of()->OptionalHeader.SizeOfImage;
}

static void write_bytes(void *at, const void *src, size_t n)
{
    DWORD old;
    VirtualProtect(at, n, PAGE_EXECUTE_READWRITE, &old);
    memcpy(at, src, n);
    VirtualProtect(at, n, old, &old);
}

static int force_scan(void)
{
#ifdef QWJP_TEST
    char v[8];
    return GetEnvironmentVariableA("QWJP_FORCESCAN", v, sizeof v) > 0 && v[0] == '1';
#else
    return 0;
#endif
}

// candidates: every place in the initialised data sections that holds en + NUL
static void find_candidates(Row *r, int force)
{
    IMAGE_NT_HEADERS64 *nt = nt_of();
    IMAGE_SECTION_HEADER *sec = IMAGE_FIRST_SECTION(nt);
    int i;
    r->ncand = 0;
    if (!force && in_image(r->hint) && memcmp(g_xbase + r->hint, r->en, r->enLen + 1) == 0)
    {
        r->cand[r->ncand++] = g_xbase + r->hint;
        return;
    }
    for (i = 0; i < nt->FileHeader.NumberOfSections && r->ncand < MAX_CAND; i++)
    {
        const BYTE *lo, *hi, *s;
        if ((sec[i].Characteristics & IMAGE_SCN_MEM_EXECUTE) || !(sec[i].Characteristics & IMAGE_SCN_CNT_INITIALIZED_DATA))
            continue;
        lo = g_xbase + sec[i].VirtualAddress;
        hi = lo + sec[i].Misc.VirtualSize;
        for (s = lo; s + r->enLen + 1 <= hi && r->ncand < MAX_CAND; s++)
        {
            s = (const BYTE *)memchr(s, (BYTE)r->en[0], (size_t)(hi - s) - r->enLen);
            if (!s)
                break;
            if (memcmp(s, r->en, r->enLen + 1) == 0)
                r->cand[r->ncand++] = (BYTE *)s;
        }
    }
}

static int ent_cmp(const void *a, const void *b)
{
    const Ent *x = (const Ent *)a, *y = (const Ent *)b;
    if (x->byRva != y->byRva)
        return x->byRva - y->byRva;
    return x->key < y->key ? -1 : x->key > y->key;
}

static void add_hit(int row, int cand, int off, int tail, BYTE *site)
{
    if (g_nhits == g_capHits)
    {
        g_capHits = g_capHits ? g_capHits * 2 : 4096;
        g_hits = (Hit *)realloc(g_hits, g_capHits * sizeof(Hit));
    }
    g_hits[g_nhits].row = row;
    g_hits[g_nhits].cand = cand;
    g_hits[g_nhits].off = off;
    g_hits[g_nhits].tail = tail;
    g_hits[g_nhits].site = site;
    g_nhits++;
}

// entries whose key equals k; references to a string's own start win over loads inside another string
static void lookup(uint64_t k, int byRva, int tail, BYTE *site)
{
    int lo = 0, hi = g_nents, i, any0 = 0;
    Ent key;
    key.key = k;
    key.byRva = byRva;
    while (lo < hi)
    {
        int m = (lo + hi) / 2;
        if (ent_cmp(&g_ents[m], &key) < 0)
            lo = m + 1;
        else
            hi = m;
    }
    for (i = lo; i < g_nents && g_ents[i].key == k && g_ents[i].byRva == byRva; i++)
        if (g_ents[i].off == 0)
            any0 = 1;
    for (i = lo; i < g_nents && g_ents[i].key == k && g_ents[i].byRva == byRva; i++)
        if (!any0 || g_ents[i].off == 0)
            add_hit(g_ents[i].row, g_ents[i].cand, g_ents[i].off, tail, site);
}

// opcodes that take a memory operand and read or address a string (lea, mov, movzx, movups/movaps, cmp ...);
// checking the byte before the ModRM keeps chance matches (e.g. the 05 of "jne +5") out
static int mem_opcode(BYTE op)
{
    switch (op)
    {
    case 0x10: case 0x11: case 0x28: case 0x29: case 0x6f: case 0x7f: // movups/movaps/movdqu (0f xx)
    case 0xb6: case 0xb7: case 0xbe: case 0xbf:                       // movzx/movsx (0f xx)
    case 0x88: case 0x89: case 0x8a: case 0x8b: case 0x8d:            // mov, lea
    case 0x38: case 0x39: case 0x3a: case 0x3b: case 0x80: case 0x81: case 0x83: case 0xc6: case 0xc7:
        return 1;
    }
    return 0;
}

static void scan_refs(unsigned tails)
{
    IMAGE_NT_HEADERS64 *nt = nt_of();
    IMAGE_SECTION_HEADER *sec = IMAGE_FIRST_SECTION(nt);
    IMAGE_DATA_DIRECTORY *rd = &nt->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_BASERELOC];
    int i;
    for (i = 0; i < nt->FileHeader.NumberOfSections; i++)
    {
        BYTE *lo, *hi, *d;
        if (!(sec[i].Characteristics & IMAGE_SCN_MEM_EXECUTE))
            continue;
        lo = g_xbase + sec[i].VirtualAddress;
        hi = lo + sec[i].Misc.VirtualSize;
        for (d = lo + 3; d + 4 <= hi; d++)
        {
            int32_t disp = *(int32_t *)d;
            if ((d[-1] & 0xC7) == 0x05 && mem_opcode(d[-2])) // ModRM mod=00 rm=101: [rip + disp32]
            {
                int t;
                for (t = 0; t < 8; t++)
                    if (tails & (1u << t))
                        lookup((uint64_t)(d + 4 + t + disp), 0, t, d);
            }
            // [base + index + disp32]: ModRM mod=10 rm=100, then SIB
            if (disp > 0 && (d[-2] & 0xC7) == 0x84 && mem_opcode(d[-3]))
                lookup((uint64_t)disp, 1, -1, d);
        }
    }
    // pointers in data: the base relocations list every 64-bit address the loader fixed up
    if (rd->VirtualAddress && rd->Size)
    {
        BYTE *p = g_xbase + rd->VirtualAddress, *end = p + rd->Size;
        while (p + 8 <= end)
        {
            IMAGE_BASE_RELOCATION *b = (IMAGE_BASE_RELOCATION *)p;
            WORD *e = (WORD *)(b + 1);
            int n;
            if (b->SizeOfBlock < 8)
                break;
            n = (b->SizeOfBlock - 8) / 2;
            for (i = 0; i < n; i++)
                if ((e[i] >> 12) == IMAGE_REL_BASED_DIR64)
                {
                    BYTE *at = g_xbase + b->VirtualAddress + (e[i] & 0xFFF);
                    int lo = 0, hi = g_nents, k;
                    uint64_t v = *(uint64_t *)at;
                    Ent key;
                    key.key = v;
                    key.byRva = 0;
                    while (lo < hi)
                    {
                        int m = (lo + hi) / 2;
                        if (ent_cmp(&g_ents[m], &key) < 0)
                            lo = m + 1;
                        else
                            hi = m;
                    }
                    for (k = lo; k < g_nents && g_ents[k].key == v && !g_ents[k].byRva; k++)
                        if (g_ents[k].off == 0)
                            add_hit(g_ents[k].row, g_ents[k].cand, 0, -2, at);
                }
            p += b->SizeOfBlock;
        }
    }
}

static int ref_cmp(const void *a, const void *b)
{
    const Ref *x = (const Ref *)a, *y = (const Ref *)b;
    return x->off != y->off ? x->off - y->off : x->tail - y->tail;
}

// do the references found for (row, cand) match the kinds and number listed?
static int cand_ok(Row *r, int row, int cand)
{
    Ref got[MAX_REF];
    int n = 0, np = 0, i;
    for (i = 0; i < g_nhits; i++)
        if (g_hits[i].row == row && g_hits[i].cand == cand)
        {
            if (g_hits[i].tail == -2)
                np++;
            else if (n < MAX_REF)
            {
                got[n].off = g_hits[i].off;
                got[n].tail = g_hits[i].tail;
                n++;
            }
            else
                return 0;
        }
    if (n != r->nref || np != r->nptr)
        return 0;
    qsort(got, n, sizeof(Ref), ref_cmp);
    for (i = 0; i < n; i++)
        if (got[i].off != r->ref[i].off || got[i].tail != r->ref[i].tail)
            return 0;
    return 1;
}

static int read_rows(FILE *f, unsigned *tails)
{
    static char line[16384];
    int cap = 0;
    while (fgets(line, sizeof line, f))
    {
        char *col[5], *p = line, *q;
        char euc[4096];
        int k, n;
        Row *r;
        line[strcspn(line, "\r\n")] = 0;
        for (k = 0; k < 5; k++)
        {
            col[k] = p;
            q = strchr(p, '\t');
            if (!q)
            {
                k++;
                break;
            }
            *q = 0;
            p = q + 1;
        }
        if (k < 5 || line[0] == '#' || !col[2][0])
            continue;
        unescape(col[1]);
        unescape(col[2]);
        n = to_euc(col[2], euc, sizeof euc);
        if (n < 0 || !col[1][0])
            continue;
        if (g_nrows == cap)
        {
            cap = cap ? cap * 2 : 1024;
            g_rows = (Row *)realloc(g_rows, cap * sizeof(Row));
        }
        r = &g_rows[g_nrows];
        memset(r, 0, sizeof *r);
        r->hint = (uint32_t)strtoul(col[0], NULL, 16);
        r->en = _strdup(col[1]);
        r->enLen = (int)strlen(col[1]);
        r->euc = (char *)malloc(n + 1);
        memcpy(r->euc, euc, n + 1);
        r->n = n;
        if (col[3][0] == '=') // a char array in .data: written in place, zero filled to the field size
            r->arr = (int)strtoul(col[3] + 1, NULL, 16);
        else
        {
            for (p = col[3]; *p && r->nref < MAX_REF;)
            {
                Ref *rf = &r->ref[r->nref];
                r->site[r->nref++] = (uint32_t)_strtoui64(p, &q, 16);
                rf->off = 0;
                rf->tail = 0;
                if (*q == '+')
                    rf->off = (int)_strtoui64(q + 1, &q, 16);
                if (*q == ':' && q[1] == 'r')
                    rf->tail = -1, q += 2;
                else if (*q == ':')
                    rf->tail = (int)_strtoui64(q + 1, &q, 16);
                if (rf->tail >= 0 && rf->tail < 8)
                    *tails |= 1u << rf->tail;
                p = (*q == ',') ? q + 1 : q;
            }
            for (p = col[4]; *p;)
            {
                _strtoui64(p, &q, 16);
                r->nptr++;
                p = (*q == ',') ? q + 1 : q;
            }
            qsort(r->ref, r->nref, sizeof(Ref), ref_cmp);
        }
#ifdef QWJP_TEST
        for (k = 0; k + 1 < r->nref; k++) // sites sorted (insertion sort, short lists)
        {
            int m;
            for (m = k + 1; m < r->nref; m++)
                if (r->site[m] < r->site[k])
                {
                    uint32_t t = r->site[k];
                    r->site[k] = r->site[m];
                    r->site[m] = t;
                }
        }
#endif
        g_nrows++;
    }
    return g_nrows;
}

static int claimed(BYTE *p, int upto)
{
    int i;
    for (i = 0; i < upto; i++)
        if (g_rows[i].chosen == p)
            return 1;
    return 0;
}

int exestr_init(void)
{
    char path[MAX_PATH];
    FILE *f;
    unsigned tails = 1;
    int done = 0, bad = 0, i, j, k, force, moved = 0;
    g_xbase = (BYTE *)GetModuleHandleA(NULL);
    _snprintf(path, sizeof path, "%s\\exe_strings.tsv", g_dataDirExt);
    f = fopen(path, "rb");
    if (!f)
    {
        jp_log("exe strings: %s not found\n", path);
        return 0;
    }
    read_rows(f, &tails);
    fclose(f);
    g_pool = (BYTE *)alloc_near(1 << 20);
    if (!g_pool)
    {
        jp_log("exe strings: no memory near the exe\n");
        return 0;
    }
    g_poolCur = g_pool;
    g_poolEnd = g_pool + (1 << 20);
    force = force_scan();
    // 1. where each English string is (the Steam rva when it still holds the text, else a search)
    for (i = 0; i < g_nrows; i++)
        find_candidates(&g_rows[i], force);
    // 2. what refers to each candidate
    for (i = 0; i < g_nrows; i++)
    {
        Row *r = &g_rows[i];
        if (r->arr)
            continue;
        for (j = 0; j < r->ncand; j++)
        {
            int offs[MAX_REF + 1], no = 0, m;
            offs[no++] = 0;
            for (k = 0; k < r->nref; k++)
            {
                for (m = 0; m < no && offs[m] != r->ref[k].off; m++)
                    ;
                if (m == no)
                    offs[no++] = r->ref[k].off;
            }
            for (m = 0; m < no; m++)
            {
                int byRva;
                for (byRva = 0; byRva < 2; byRva++)
                {
                    Ent *e;
                    if (g_nents % 4096 == 0)
                        g_ents = (Ent *)realloc(g_ents, (g_nents + 4096) * sizeof(Ent));
                    e = &g_ents[g_nents++];
                    e->key = byRva ? (uint64_t)(r->cand[j] - g_xbase) + offs[m] : (uint64_t)r->cand[j] + offs[m];
                    e->row = i;
                    e->cand = j;
                    e->off = offs[m];
                    e->byRva = byRva;
                }
            }
        }
    }
    qsort(g_ents, g_nents, sizeof(Ent), ent_cmp);
    scan_refs(tails);
    // 3. choose, then redirect
    for (i = 0; i < g_nrows; i++)
    {
        Row *r = &g_rows[i];
        BYTE *orig, *dst;
        int c = -1;
        for (j = 0; j < r->ncand && c < 0; j++)
            if (!claimed(r->cand[j], i) && (r->arr || cand_ok(r, i, j)))
                c = j;
        if (c < 0)
        {
            bad++;
            if (bad <= 10)
                jp_log("exe strings: %x not found or references differ (other version?)\n", r->hint);
            continue;
        }
        orig = r->chosen = r->cand[c];
        if ((uint64_t)(orig - g_xbase) != r->hint)
            moved++;
        if (r->arr)
        {
            char buf[4096];
            if (r->n >= r->arr || r->enLen >= r->arr || r->arr > (int)sizeof buf)
            {
                bad++;
                continue;
            }
            memcpy(buf, r->euc, r->n);
            memset(buf + r->n, 0, r->arr - r->n);
            write_bytes(orig, buf, r->arr);
            done++;
            continue;
        }
        if (g_poolCur + r->n + r->enLen + 2 > g_poolEnd)
            break;
        dst = g_poolCur;
        memcpy(dst, r->euc, r->n + 1);
        // inlined copies read up to the English length: pad with NULs
        if (r->n < r->enLen)
            memset(dst + r->n + 1, 0, r->enLen - r->n);
        g_poolCur += (r->n > r->enLen ? r->n : r->enLen) + 1;
        g_poolCur = (BYTE *)(((uint64_t)g_poolCur + 15) & ~15ull); // movaps reads inlined copies: keep 16-byte alignment
        for (k = 0; k < g_nhits; k++)
        {
            Hit *h = &g_hits[k];
            if (h->row != i || h->cand != c)
                continue;
            if (h->tail == -2)
            {
                BYTE *np = dst;
                write_bytes(h->site, &np, 8);
            }
            else
            {
                // disp is relative to the end of the instruction (or is the rva): it moves with the target
                int32_t disp = *(int32_t *)h->site;
                disp = (int32_t)((int64_t)disp + (int64_t)(dst - orig));
                write_bytes(h->site, &disp, 4);
            }
        }
#ifdef QWJP_TEST
        { // on Steam v1.2 the references found must be exactly those listed
            uint32_t got[MAX_REF];
            int n = 0, m, same = 1;
            for (k = 0; k < g_nhits; k++)
                if (g_hits[k].row == i && g_hits[k].cand == c && g_hits[k].tail != -2 && n < MAX_REF)
                    got[n++] = (uint32_t)(g_hits[k].site - g_xbase);
            for (k = 0; k + 1 < n; k++)
                for (m = k + 1; m < n; m++)
                    if (got[m] < got[k])
                    {
                        uint32_t t = got[k];
                        got[k] = got[m];
                        got[m] = t;
                    }
            for (k = 0; k < n; k++)
                if (got[k] != r->site[k])
                    same = 0;
            if (!same || orig - g_xbase != r->hint)
                jp_log("exe strings: TEST %x found at %llx with other sites\n", r->hint, (unsigned long long)(orig - g_xbase));
        }
#endif
        done++;
    }
    jp_log("exe strings: %d/%d replaced, %d skipped, %d not at the Steam v1.2 address%s\n", done, g_nrows, bad, moved,
           force ? " (forced search)" : "");
    return done;
}
