"""Player-visible strings of QW2ScenData.dat (Queen's Wish 2: The Tormentor).

usage:
    python -I qw_scen.py extract ORIGINAL_DAT OUT_JSON
    python -I qw_scen.py build ORIGINAL_DAT TRANS_JSON OUTPUT_DAT

Layout found by inspection (no full parser):
    0x0000  u16 outdoor count (130), u16 town count (43), ...
    0x0040  130 outdoor sections of 0x5290 bytes: +0 u16 index, +8 name (30-byte field),
            +0x26 script name
    towns   variable size; name in a 26-byte field followed by the town script (tNN...)
    signs / area names: 0x100-byte fields (arrays with a 0x100 stride)
    automap labels: 40-byte fields
Each string field is zero filled after its text. The writable size of a field is taken as
the run of zero bytes after the text, capped by the field kind (zone 29, town 25, label 39,
sign 255 bytes + NUL). Every occurrence of an English string gets its translation.

extract writes [{"en", "kind", "max_bytes", "count"}] (one entry per distinct text).
build reads {"English": "日本語"} and writes EUC-JP (zero filled) into every field.
"""
import json
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
OUT_N, OUT_SIZE, OUT_BASE = 130, 0x5290, 0x40
JUNK = re.compile(r'^[@$A-E]+$|^[@$a-eA-E]+$')
NORMALIZE = str.maketrans({'～': '〜', '－': '−'})


def fields(d):
    """Yield (offset, text, kind, capacity_bytes_without_nul)."""
    out_names = set()
    for i in range(OUT_N):
        o = OUT_BASE + i * OUT_SIZE + 8
        out_names.add(o)
    for m in re.finditer(rb'(?<=\x00)[ -~]{2,}?\x00', d):
        o = m.start()
        b = m.group()[:-1]
        s = b.decode('mac_roman')
        if not re.search(r'[A-Za-z]{2}', s) or JUNK.match(s):
            continue
        if re.fullmatch(r'[a-z0-9_]+|[A-Za-z]+[0-9]+[A-Za-z0-9]*|NullZoneSc|[a-z]+[A-Z0-9][A-Za-z0-9]*', s):
            continue  # script names, internal ids
        # run of zero bytes after the text
        e = o + len(b)
        z = e
        while z < len(d) and d[z] == 0 and z - o < 0x100:
            z += 1
        run = z - o - 1  # bytes usable for text (one NUL kept)
        if o in out_names:
            kind, cap = 'zone', 29
            run = 29  # fixed 30-byte field
        elif re.fullmatch(rb't\d\d[A-Za-z0-9_]+', d[o + 26:o + 26 + 24].split(b'\0')[0] or b'-'):
            kind, cap = 'town', 25
            run = 25  # town names may keep old bytes after their NUL
        elif any(d[o + k * 0x100 - 1:o + k * 0x100] == b'\0' and re.match(rb'[ -~]{2}', d[o + k * 0x100:o + k * 0x100 + 2])
                 for k in (-2, -1, 1, 2)) or len(b) > 39 or '|' in s:
            kind, cap = 'sign', 255
        else:
            kind, cap = 'label', 39
        yield o, s, kind, min(cap, run)


def extract(src, out):
    d = open(src, 'rb').read()
    ent = {}
    for o, s, kind, cap in fields(d):
        e = ent.setdefault(s, {'en': s, 'kind': kind, 'max_bytes': cap, 'count': 0})
        e['count'] += 1
        e['max_bytes'] = min(e['max_bytes'], cap)
        if kind in ('zone', 'town', 'sign'):
            e['kind'] = kind
    lst = sorted(ent.values(), key=lambda x: (x['kind'], x['en']))
    json.dump(lst, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    import collections
    print(len(lst), 'strings', dict(collections.Counter(x['kind'] for x in lst)))


def build(src, tpath, out):
    d = bytearray(open(src, 'rb').read())
    tr = json.load(open(tpath, encoding='utf-8'))
    n = errors = 0
    for o, s, kind, cap in list(fields(bytes(d))):
        ja = tr.get(s)
        if not ja:
            continue
        b = ja.translate(NORMALIZE).encode('euc_jp')
        if len(b) > cap:
            print(f'too long ({len(b)} > {cap}): {s} -> {ja}')
            errors += 1
            continue
        old = len(s)
        d[o:o + max(old, len(b)) + 1] = b + b'\0' * (max(old, len(b)) + 1 - len(b))
        n += 1
    open(out, 'wb').write(d)
    print(f'{n} fields translated -> {out}; {errors} errors')
    return 1 if errors else 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'extract':
        extract(a[1], a[2])
    elif a and a[0] == 'build':
        sys.exit(build(a[1], a[2], a[3]))
    else:
        print(__doc__)
