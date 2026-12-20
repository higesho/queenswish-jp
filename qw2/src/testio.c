// Test harness (test builds only): commands from queenswish2_jp\cmd.txt are run one per
// frame inside SDL_RenderPresent:
//   key <sdl keycode> [shift|ctrl]   click x y [r]   move x y   text <utf8>
//   wait <frames>   shot <file.bmp>   log <text>
// When the queue is empty, queenswish2_jp\done.txt gets the number of the last batch.

typedef struct
{
    uint32_t type, timestamp, windowID;
    uint8_t state, repeat, pad2, pad3;
    int32_t scancode, sym;
    uint16_t mod;
    uint32_t unused;
} KeyEv;
typedef struct
{
    uint32_t type, timestamp, windowID, which;
    uint8_t button, state, clicks, pad;
    int32_t x, y;
} BtnEv;
typedef struct
{
    uint32_t type, timestamp, windowID, which, state;
    int32_t x, y, xrel, yrel;
} MotEv;
typedef struct
{
    uint32_t type, timestamp, windowID;
    char text[32];
} TxtEv;
typedef union
{
    uint32_t type;
    KeyEv key;
    BtnEv btn;
    MotEv mot;
    TxtEv txt;
    uint8_t pad[56];
} Ev;

typedef int(__cdecl *SDL_PushEvent_t)(Ev *);
typedef int(__cdecl *SDL_RenderPresent_t)(void *);
typedef int(__cdecl *SDL_RenderReadPixels_t)(void *, const void *, uint32_t, void *, int);
typedef int(__cdecl *SDL_GetRendererOutputSize_t)(void *, int *, int *);
typedef uint32_t(__cdecl *SDL_GetGlobalMouseState_t)(int *, int *);
typedef void *(__cdecl *SDL_GetWindowFromID_t)(uint32_t);
typedef void(__cdecl *SDL_GetWindowPosition_t)(void *, int *, int *);
typedef uint32_t(__cdecl *SDL_GetScancodeFromKey_t)(int32_t);
static SDL_PushEvent_t tSDL_PushEvent;
static SDL_RenderPresent_t tRealPresent;
static SDL_RenderReadPixels_t tSDL_RenderReadPixels;
static SDL_GetRendererOutputSize_t tSDL_GetRendererOutputSize;
static SDL_GetGlobalMouseState_t tRealGlobalMouse;
static SDL_GetWindowFromID_t tSDL_GetWindowFromID;
static SDL_GetWindowPosition_t tSDL_GetWindowPosition;
static SDL_GetScancodeFromKey_t tSDL_GetScancodeFromKey;

static char g_cmds[256][300];
static int g_ncmd, g_icmd, g_wait, g_frame, g_batch;
static int g_mx = -1, g_my = -1, g_btnHeld;

// every distinct string the game draws, once, to drawn.txt ("<font code>\t<bytes as drawn>")
static unsigned long long g_drawnSeen[1 << 16];
static void test_log_drawn(const char *str, int code)
{
    unsigned long long h = 1469598103934665603ULL;
    const unsigned char *p;
    unsigned slot;
    char path[MAX_PATH];
    FILE *f;
    for (p = (const unsigned char *)str; *p; p++)
        h = (h ^ *p) * 1099511628211ULL;
    h ^= (unsigned long long)(unsigned short)code << 48;
    if (!h)
        h = 1;
    for (slot = (unsigned)h & 0xffff;; slot = (slot + 1) & 0xffff)
    {
        if (g_drawnSeen[slot] == h)
            return;
        if (!g_drawnSeen[slot])
            break;
    }
    g_drawnSeen[slot] = h;
    _snprintf(path, sizeof path, "%s\\drawn.txt", g_dataDir);
    f = fopen(path, "ab");
    if (f)
    {
        fprintf(f, "%d\t%s\n", code, str);
        fclose(f);
    }
}

static void test_log_overflow(const char *str, int code, int mode, int need, int have)
{
    /* once per string: same hash table as drawn.txt, keyed with a different code */
    static unsigned long long seen[4096];
    unsigned long long h = 1469598103934665603ULL ^ (unsigned)mode;
    const unsigned char *p;
    unsigned slot;
    char path[MAX_PATH];
    FILE *f;
    for (p = (const unsigned char *)str; *p; p++)
        h = (h ^ *p) * 1099511628211ULL;
    if (!h)
        h = 1;
    for (slot = (unsigned)h & 4095;; slot = (slot + 1) & 4095)
    {
        if (seen[slot] == h)
            return;
        if (!seen[slot])
            break;
    }
    seen[slot] = h;
    _snprintf(path, sizeof path, "%s\\overflow.txt", g_dataDir);
    f = fopen(path, "ab");
    if (f)
    {
        fprintf(f, "%d\tm%d\t%d>%d\t%s\n", code, mode, need, have, str);
        fclose(f);
    }
}

static void t_shot(const char *file)
{
    void *ren = *(void **)VA(A_RENDERER);
    int w = 0, h = 0;
    BYTE *px;
    FILE *f;
    char path[MAX_PATH];
    if (!ren || tSDL_GetRendererOutputSize(ren, &w, &h) || w <= 0)
        return;
    px = (BYTE *)malloc((size_t)w * h * 4);
    if (tSDL_RenderReadPixels(ren, NULL, SDL_PIXELFORMAT_ARGB8888, px, w * 4) == 0)
    {
        BITMAPFILEHEADER bf = {0};
        BITMAPINFOHEADER bi = {0};
        _snprintf(path, sizeof path, "%s\\%s", g_dataDir, file);
        f = fopen(path, "wb");
        if (f)
        {
            bf.bfType = 0x4d42;
            bf.bfOffBits = sizeof bf + sizeof bi;
            bf.bfSize = bf.bfOffBits + w * h * 4;
            bi.biSize = sizeof bi;
            bi.biWidth = w;
            bi.biHeight = -h;
            bi.biPlanes = 1;
            bi.biBitCount = 32;
            fwrite(&bf, sizeof bf, 1, f);
            fwrite(&bi, sizeof bi, 1, f);
            fwrite(px, 4, (size_t)w * h, f);
            fclose(f);
            jp_log("shot %s %dx%d\n", path, w, h);
        }
    }
    free(px);
}

static void t_key(int sym, int mod, int down)
{
    Ev e;
    memset(&e, 0, sizeof e);
    e.key.type = down ? 0x300 : 0x301;
    e.key.windowID = 1;
    e.key.state = (uint8_t)down;
    e.key.sym = sym;
    e.key.scancode = (int32_t)tSDL_GetScancodeFromKey(sym);
    e.key.mod = (uint16_t)mod;
    tSDL_PushEvent(&e);
}

static int g_askW, g_askH, g_winW, g_winH;
// the game maps mouse positions with the window size it asked for, not the one it got
static int sx(int x) { return g_askW > 0 && g_winW > 0 ? x * g_askW / g_winW : x; }
static int sy(int y) { return g_askH > 0 && g_winH > 0 ? y * g_askH / g_winH : y; }

static void t_move(int x, int y)
{
    Ev e;
    memset(&e, 0, sizeof e);
    e.mot.type = 0x400;
    e.mot.windowID = 1;
    e.mot.x = sx(x);
    e.mot.y = sy(y);
    e.mot.state = g_btnHeld;
    g_mx = x;
    g_my = y;
    tSDL_PushEvent(&e);
}

static void t_button(int x, int y, int button, int down)
{
    Ev e;
    memset(&e, 0, sizeof e);
    e.btn.type = down ? 0x401 : 0x402;
    e.btn.windowID = 1;
    e.btn.button = (uint8_t)button;
    e.btn.state = (uint8_t)down;
    e.btn.clicks = 1;
    e.btn.x = sx(x);
    e.btn.y = sy(y);
    g_btnHeld = down ? (1 << (button - 1)) : 0;
    tSDL_PushEvent(&e);
}

static int g_trace, g_ntr;
static void run_cmd(const char *c)
{
    int a, b;
    char s[260];
    jp_log("cmd: %s\n", c);
    if (sscanf(c, "wait %d", &a) == 1)
        g_wait = a;
    else if (sscanf(c, "shot %259s", s) == 1)
        t_shot(s);
    else if (sscanf(c, "move %d %d", &a, &b) == 2)
        t_move(a, b);
    else if (sscanf(c, "down %d %d", &a, &b) == 2)
        t_move(a, b), t_button(a, b, 1, 1);
    else if (sscanf(c, "up %d %d", &a, &b) == 2)
        t_move(a, b), t_button(a, b, 1, 0);
    else if (sscanf(c, "click %d %d", &a, &b) == 2)
    {
        int btn = strstr(c, " r") ? 3 : 1;
        t_move(a, b);
        t_button(a, b, btn, 1);
        t_button(a, b, btn, 0);
    }
    else if (sscanf(c, "key %d", &a) == 1)
    {
        int mod = strstr(c, "shift") ? 0x1 : strstr(c, "ctrl") ? 0x40 : 0;
        t_key(a, mod, 1);
        t_key(a, mod, 0);
    }
    else if (sscanf(c, "trace %d", &a) == 1)
        g_ntr = 0, g_trace = a;
    else if (strncmp(c, "text ", 5) == 0)
    {
        Ev e;
        memset(&e, 0, sizeof e);
        e.txt.type = 0x303;
        e.txt.windowID = 1;
        strncpy(e.txt.text, c + 5, 31);
        tSDL_PushEvent(&e);
    }
}

static void poll_cmd_file(void)
{
    char path[MAX_PATH], line[300];
    FILE *f;
    _snprintf(path, sizeof path, "%s\\cmd.txt", g_dataDir);
    f = fopen(path, "r");
    if (!f)
        return;
    g_ncmd = g_icmd = 0;
    if (fgets(line, sizeof line, f))
        g_batch = atoi(line);
    while (g_ncmd < 256 && fgets(line, sizeof line, f))
    {
        line[strcspn(line, "\r\n")] = 0;
        if (line[0])
            strcpy(g_cmds[g_ncmd++], line);
    }
    fclose(f);
    DeleteFileA(path);
}

static void t_window_event(uint8_t what)
{
    Ev e;
    memset(&e, 0, sizeof e);
    e.type = 0x200;
    ((uint32_t *)&e)[2] = 1;
    ((uint8_t *)&e)[12] = what;
    tSDL_PushEvent(&e);
}

static DWORD g_lastPresent;

// ---- "trace N": record the exe call chains that reach SDL_RenderCopy(Ex) for N frames
typedef int(__cdecl *RenderCopy_t)(void *, void *, const void *, const void *);
typedef int(__cdecl *RenderCopyEx_t)(void *, void *, const void *, const void *, double, const void *, int);
static RenderCopy_t tRealCopy;
static RenderCopyEx_t tRealCopyEx;
#define NTRACE 512
static struct { void *pc[6]; int n; } g_tr[NTRACE];
static void t_trace_rec(void)
{
    void *bt[10];
    USHORT n = RtlCaptureStackBackTrace(2, 10, bt, NULL), i, k = 0;
    void *pc[6] = {0};
    int j;
    for (i = 0; i < n && k < 6; i++)
        if ((BYTE *)bt[i] >= g_base && (BYTE *)bt[i] < g_base + 0x400000)
            pc[k++] = (void *)((BYTE *)bt[i] - g_base);
    for (j = 0; j < g_ntr; j++)
        if (!memcmp(g_tr[j].pc, pc, sizeof pc))
        {
            g_tr[j].n++;
            return;
        }
    if (g_ntr < NTRACE)
    {
        memcpy(g_tr[g_ntr].pc, pc, sizeof pc);
        g_tr[g_ntr++].n = 1;
    }
}
static void t_trace_dump(void)
{
    char path[MAX_PATH];
    FILE *f;
    int j, k;
    _snprintf(path, sizeof path, "%s\\trace.txt", g_dataDir);
    f = fopen(path, "w");
    if (!f)
        return;
    for (j = 0; j < g_ntr; j++)
    {
        fprintf(f, "%6d", g_tr[j].n);
        for (k = 0; k < 6 && g_tr[j].pc[k]; k++)
            fprintf(f, " %llx", (unsigned long long)(size_t)g_tr[j].pc[k]);
        fprintf(f, "\n");
    }
    fclose(f);
}
static int __cdecl t_copy(void *r, void *t, const void *a, const void *b)
{
    if (g_trace)
        t_trace_rec();
    return tRealCopy(r, t, a, b);
}
static int __cdecl t_copyex(void *r, void *t, const void *a, const void *b, double ang, const void *c, int fl)
{
    if (g_trace)
        t_trace_rec();
    return tRealCopyEx(r, t, a, b, ang, c, fl);
}

static void t_tick(void)
{
    if (g_trace > 0 && --g_trace == 0)
        t_trace_dump();
    g_frame++;
    if (g_frame == 30 || g_frame % 600 == 0)
    {
        t_window_event(12); // FOCUS_GAINED
        t_window_event(10); // ENTER
    }
    if (g_wait > 0)
        g_wait--;
    else if (g_icmd < g_ncmd)
        run_cmd(g_cmds[g_icmd++]);
    else
    {
        if (g_ncmd)
        {
            char path[MAX_PATH];
            FILE *f;
            _snprintf(path, sizeof path, "%s\\done.txt", g_dataDir);
            f = fopen(path, "w");
            if (f)
            {
                fprintf(f, "%d\n", g_batch);
                fclose(f);
            }
            g_ncmd = g_icmd = 0;
        }
        if (g_frame % 5 == 0)
            poll_cmd_file();
    }
}

static int __cdecl t_present(void *ren)
{
    g_lastPresent = GetTickCount();
    t_tick();
    return tRealPresent(ren);
}

typedef int(__cdecl *SDL_PollEvent_t)(void *);
static SDL_PollEvent_t tRealPoll;
static DWORD g_lastPollTick;
// Some screens (the intro slides) wait for input without redrawing: run commands from here then.
static int __cdecl t_poll(void *ev)
{
    DWORD now = GetTickCount();
    if (now - g_lastPresent > 300 && now - g_lastPollTick >= 16)
    {
        g_lastPollTick = now;
        t_tick();
    }
    {
        int r = tRealPoll(ev);
        // the test window never has focus: keep the game from treating itself as inactive
        if (r && ev && *(uint32_t *)ev == 0x200)
        {
            uint8_t *we = (uint8_t *)ev + 12;
            static const uint8_t fix[16] = {0, 1, 1, 3, 4, 5, 8, 7, 8, 9, 10, 10, 12, 12, 14, 15};
            if (*we == 6)
            {
                // un-minimise without activating (no focus stealing)
                HWND hw = FindWindowA(NULL, "QW2JP_TEST");
                if (hw)
                    ShowWindow(hw, SW_SHOWNOACTIVATE);
            }
            if (*we < 16 && fix[*we] != *we)
            {
                jp_log("window event %d -> %d\n", *we, fix[*we]);
                *we = fix[*we];
            }
        }
        return r;
    }
}

static uint32_t __cdecl t_global_mouse(int *x, int *y)
{
    uint32_t r = tRealGlobalMouse(x, y);
    if (g_mx >= 0)
    {
        void *win = tSDL_GetWindowFromID(1);
        int wx = 0, wy = 0;
        if (win)
            tSDL_GetWindowPosition(win, &wx, &wy);
        // the game maps the mouse with the window size it asked for, not the one it got
        if (x)
            *x = wx + sx(g_mx);
        if (y)
            *y = wy + sy(g_my);
        r = g_btnHeld;
        {
            static DWORD last;
            if (GetTickCount() - last > 5000)
            {
                last = GetTickCount();
                RECT rc = {0};
                HWND hw = FindWindowA(NULL, "QW2JP_TEST");
                if (hw)
                    GetClientRect(hw, &rc);
                jp_log("mouse: win %d,%d client %dx%d iconic %d -> %d,%d\n", wx, wy, (int)rc.right, (int)rc.bottom,
                       hw ? (int)IsIconic(hw) : -1, x ? *x : 0, y ? *y : 0);
            }
        }
    }
    return r;
}

typedef void(__cdecl *SDL_GetWindowSize_t)(void *, int *, int *);
static SDL_GetWindowSize_t tRealGetWindowSize;
static void __cdecl t_get_window_size(void *win, int *w, int *h)
{
    static int n;
    tRealGetWindowSize(win, w, h);
    if (n < 20 || n % 2000 == 0)
        jp_log("GetWindowSize -> %d x %d\n", w ? *w : -1, h ? *h : -1);
    n++;
}

// a unique window title, so test tools find this window by name (not the front window)
typedef void *(__cdecl *SDL_CreateWindow_t)(const char *, int, int, int, int, uint32_t);
static SDL_CreateWindow_t tRealCreateWindow;
static void *__cdecl t_create_window(const char *title, int x, int y, int w, int h, uint32_t flags)
{
    char ini[MAX_PATH];
    (void)title;
    // test runs stay out of the user's way: windowed (never full screen), placed where
    // queenswish2_jp.ini [test] says (default: right of the primary screen, i.e. off screen)
    _snprintf(ini, sizeof ini, "%s\\queenswish2_jp.ini", g_dataDir);
    jp_log("game asks window %dx%d at %d,%d flags %x\n", w, h, x, y, flags);
    g_askW = w, g_askH = h;
    flags &= ~0x1001u; // SDL_WINDOW_FULLSCREEN | SDL_WINDOW_FULLSCREEN_DESKTOP
    w = GetPrivateProfileIntA("test", "w", 1600, ini);
    h = GetPrivateProfileIntA("test", "h", 900, ini);
    x = GetPrivateProfileIntA("test", "x", GetSystemMetrics(SM_CXSCREEN) + 40, ini);
    y = GetPrivateProfileIntA("test", "y", 40, ini);
    jp_log("test window %dx%d at %d,%d flags %x\n", w, h, x, y, flags);
    g_winW = w, g_winH = h;
    return tRealCreateWindow("QW2JP_TEST", x, y, w, h, flags);
}

static void test_init(void)
{
    HMODULE h = GetModuleHandleA("SDL2.dll");
    tSDL_PushEvent = (SDL_PushEvent_t)GetProcAddress(h, "SDL_PushEvent");
    tSDL_RenderReadPixels = (SDL_RenderReadPixels_t)GetProcAddress(h, "SDL_RenderReadPixels");
    tSDL_GetRendererOutputSize = (SDL_GetRendererOutputSize_t)GetProcAddress(h, "SDL_GetRendererOutputSize");
    tSDL_GetWindowFromID = (SDL_GetWindowFromID_t)GetProcAddress(h, "SDL_GetWindowFromID");
    tSDL_GetWindowPosition = (SDL_GetWindowPosition_t)GetProcAddress(h, "SDL_GetWindowPosition");
    tSDL_GetScancodeFromKey = (SDL_GetScancodeFromKey_t)GetProcAddress(h, "SDL_GetScancodeFromKey");
    tRealPresent = (SDL_RenderPresent_t)patch_iat("SDL2.dll", "SDL_RenderPresent", (void *)t_present);
    tRealPoll = (SDL_PollEvent_t)patch_iat("SDL2.dll", "SDL_PollEvent", (void *)t_poll);
    tRealGlobalMouse = (SDL_GetGlobalMouseState_t)patch_iat("SDL2.dll", "SDL_GetGlobalMouseState", (void *)t_global_mouse);
    tRealCreateWindow = (SDL_CreateWindow_t)patch_iat("SDL2.dll", "SDL_CreateWindow", (void *)t_create_window);
    tRealGetWindowSize = (SDL_GetWindowSize_t)patch_iat("SDL2.dll", "SDL_GetWindowSize", (void *)t_get_window_size);
    tRealCopy = (RenderCopy_t)patch_iat("SDL2.dll", "SDL_RenderCopy", (void *)t_copy);
    tRealCopyEx = (RenderCopyEx_t)patch_iat("SDL2.dll", "SDL_RenderCopyEx", (void *)t_copyex);
    jp_log("test harness: createwindow=%p present=%p mouse=%p\n", tRealCreateWindow, tRealPresent, tRealGlobalMouse);
}
