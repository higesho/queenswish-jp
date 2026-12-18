# 検索式フックのパターンを Steam 版 exe（v1.2）の .text から作り、src/sigs.h に書く
#   python -I tools/mksig.py
# 各パターンは「伏せ字付きバイト列」。実行時は DLL が .text を検索して一意な一致位置を得る。
#   伏せる: call/jmp/jcc の rel32、RIP 相対の disp32、イメージ内を指す即値
# 種類
#   code: 一致位置 + off が目的のコード位置
#   rip : 一致位置 + dpos にある disp32 を読み、一致位置 + iend（命令の終わり）に足したものが目的のデータ
import os
import re
import struct
import sys

import capstone
import pefile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
EXE = os.path.join(ROOT, '..', "Queen's Wish.exe")

pe = pefile.PE(EXE, fast_load=True)
BASE = pe.OPTIONAL_HEADER.ImageBase
SIZE = pe.OPTIONAL_HEADER.SizeOfImage
tx = next(s for s in pe.sections if s.Name.rstrip(b'\0') == b'.text')
TVA = BASE + tx.VirtualAddress
CODE = tx.get_data()[:tx.Misc_VirtualSize]

md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
md.detail = True
md.skipdata = True
INS = [i for i in md.disasm(CODE, TVA)]
ADDRS = [i.address for i in INS]
import bisect

MASK = bytearray(b'\1') * len(CODE)  # 1 = 比べる
RIPREF = {}  # data VA -> [(ins)]
for ins in INS:
    if ins.id == 0:
        continue
    o = ins.address - TVA
    b0 = CODE[o]
    if ins.group(capstone.CS_GRP_JUMP) or ins.group(capstone.CS_GRP_CALL):
        if ins.size >= 5 and (b0 in (0xe8, 0xe9) or (b0 == 0x0f and 0x80 <= CODE[o + 1] <= 0x8f)):
            for k in range(ins.size - 4, ins.size):
                MASK[o + k] = 0
    # capstone は 66 前置の命令で disp_size を 2 と返すが、RIP 相対の disp は常に 4 バイト
    if ins.disp_size:
        for op in ins.operands:
            if op.type == capstone.x86.X86_OP_MEM and op.mem.base == capstone.x86.X86_REG_RIP:
                for k in range(4):
                    MASK[o + ins.disp_offset + k] = 0
                RIPREF.setdefault(ins.address + ins.size + op.mem.disp, []).append(ins)
            elif op.type == capstone.x86.X86_OP_MEM and ins.disp_size == 4 and abs(op.mem.disp) >= 0x10000:
                for k in range(4):
                    MASK[o + ins.disp_offset + k] = 0
    if ins.imm_size in (4, 8):
        v = int.from_bytes(CODE[o + ins.imm_offset:o + ins.imm_offset + ins.imm_size], 'little')
        if BASE <= v < BASE + SIZE or (ins.imm_size == 4 and 0x1000 <= v < SIZE):
            for k in range(ins.imm_size):
                MASK[o + ins.imm_offset + k] = 0


def hits(lo, hi, limit=2):
    rx = b''.join(re.escape(bytes([CODE[j]])) if MASK[j] else b'.' for j in range(lo, hi))
    out = []
    for m in re.finditer(b'(?=' + rx + b')', CODE, re.DOTALL):
        out.append(m.start())
        if len(out) >= limit:
            break
    return out


def make_at(start):
    """start（命令の先頭、.text 内の位置）から始まる最短の一意なパターン"""
    i = bisect.bisect_left(ADDRS, TVA + start)
    hi = start
    while i < len(INS) and hi - start < 160:
        hi = INS[i].address - TVA + INS[i].size
        i += 1
        if hi - start < 12 or sum(MASK[start:hi]) < 8:
            continue
        if hits(start, hi) == [start]:
            return hi
    return None


def pat(lo, hi):
    return ' '.join('%02x' % CODE[j] if MASK[j] else '??' for j in range(lo, hi))


def sig_code(name, va):
    t = va - TVA
    # 目的の位置から始めるのを優先し、駄目なら手前の命令から
    i = bisect.bisect_left(ADDRS, va)
    for back in range(0, 6):
        if i - back < 0:
            break
        lo = INS[i - back].address - TVA
        hi = make_at(lo)
        if hi:
            return dict(name=name, kind=0, pat=pat(lo, hi), off=t - lo, dpos=0, iend=0, steam=va)
    raise SystemExit('not unique: %s %x' % (name, va))


def sig_rip(name, va, prefer=()):
    cands = RIPREF.get(va, [])
    if not cands:
        raise SystemExit('no RIP reference: %s %x' % (name, va))
    best = None
    # 決まった関数の中の参照を優先（同じ版で形が崩れにくい）
    order = sorted(cands, key=lambda ins: (not any(lo <= ins.address < hi for lo, hi in prefer), ins.address))
    for ins in order:
        lo = ins.address - TVA
        hi = make_at(lo)
        if hi and (best is None or hi - lo < best[1] - best[0] - 8):
            best = (lo, hi, ins)
        if best and any(lo2 <= best[2].address < hi2 for lo2, hi2 in prefer):
            break
    if not best:
        raise SystemExit('not unique: %s %x' % (name, va))
    lo, hi, ins = best
    return dict(name=name, kind=1, pat=pat(lo, hi), off=0, dpos=ins.disp_offset, iend=ins.size, steam=va, site=ins.address)


DRAW_TEXT, DRAW_ASCII = 0x1400a69e0, 0x1400aa400
NEAR = [(DRAW_TEXT, DRAW_TEXT + 0x1200), (DRAW_ASCII, DRAW_ASCII + 0x800), (0x1400ace20, 0x1400ace20 + 0x200)]
SIGS = [
    sig_code('DRAW_TEXT', DRAW_TEXT),
    sig_code('DRAW_ASCII', DRAW_ASCII),
    sig_code('BLIT', 0x140009fe0),
    sig_code('CLIP_RECT', 0x1400ace20),
    sig_code('SUBST', 0x1400a7320),
    sig_code('BROTHER', 0x1400a75aa),  # movabs rax, "brother"
    sig_code('SPRINTF', 0x1400022e0),
    sig_rip('CLIP', 0x140138168, NEAR),
    sig_rip('OFS_X', 0x140185830, NEAR),
    sig_rip('OFS_Y', 0x140185834, NEAR),
    sig_rip('CHARMAP', 0x1400dfc40, NEAR),
    sig_rip('CUR_FONT', 0x140185838, NEAR),
    sig_rip('LINE_ACC', 0x140185844, NEAR),
    sig_rip('PEN_X', 0x14018aeb0, NEAR),
    sig_rip('PEN_Y', 0x14018b730, NEAR),
    sig_rip('COLOR_R', 0x1400f9a5c, NEAR),
    sig_rip('COLOR_G', 0x1400f9a54, NEAR),
    sig_rip('COLOR_B', 0x1400f9a58, NEAR),
    sig_rip('FONT0', 0x140105800, NEAR),
    sig_rip('RENDERER', 0x140138178, NEAR),
]

if __name__ == '__main__':
    rows = []
    for s in SIGS:
        rows.append('    { "%s", %d, "%s", %d, %d, %d },   /* Steam %x */' % (s['name'], s['kind'], s['pat'], s['off'], s['dpos'], s['iend'], s['steam']))
        print('%-10s kind=%d len=%3d%s' % (s['name'], s['kind'], len(s['pat'].split()), ' site=%x' % s['site'] if 'site' in s else ''))
    hdr = ('/* 検索式フックのパターン（tools/mksig.py が Steam 版 v1.2 の .text から作る。手で直さない）\n'
           '   kind 0: 一致位置 + off が目的のコード\n'
           '   kind 1: 一致位置 + iend + disp32(一致位置 + dpos) が目的のデータ */\n'
           'typedef struct { const char *name; int kind; const char *pat; int off, dpos, iend; } Sig;\n'
           'static const Sig g_sigs[] = {\n' + '\n'.join(rows) + '\n};\n'
           'enum { ' + ', '.join('S_' + s['name'] for s in SIGS) + ', S_COUNT };\n')
    open(os.path.join(ROOT, 'src', 'sigs.h'), 'w', encoding='utf-8', newline='\r\n').write(hdr)
    print('src/sigs.h')
