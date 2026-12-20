"""Move the translated text libraries (Scripts/text*.txt) out of the patch into textlib.txt.

usage: python -I make_textlib.py <orig Scripts> <built Scripts> <out textlib.txt>

The game cannot load a text library holding this much Japanese: textplot.txt failed to parse
and every line of it (intro scroll, endings) came out empty. So the text*.txt files stay
English, and the DLL serves their lines from textlib.txt ("lib<TAB>line<TAB>EUC-JP text").
Each built text*.txt is compared with the original; changed lines go to textlib.txt and the
built file is removed so that the patch leaves the original file alone.
"""
import os
import re
import sys

# get_lib_text's library numbers (the switch in the exe's library loader)
LIBS = {
    'textcredits.txt': 1, 'textcheevos.txt': 2, 'textskills.txt': 3, 'textdialogs.txt': 4,
    'textspecitems.txt': 5, 'textfortstuff.txt': 6, 'textbooks.txt': 7, 'textstatus.txt': 8,
    'texthints.txt': 9, 'textdocs.txt': 10, 'textdocs2.txt': 11, 'textspelldescs.txt': 12,
    'textcrafting.txt': 13, 'textquests.txt': 16, 'textquests2.txt': 17, 'textplot.txt': 19,
    'textdiary.txt': 23,
}
LINE = re.compile(rb'^\s*(\d+)\s*=\s*"(.*)"\s*;')


def entries(path):
    out = {}
    for raw in open(path, 'rb').read().split(b'\n'):
        m = LINE.match(raw)
        if m:
            out[int(m.group(1))] = m.group(2)
    return out


def main(orig_dir, built_dir, out_path):
    rows = []
    for fn, lib in sorted(LIBS.items(), key=lambda x: x[1]):
        bp = os.path.join(built_dir, fn)
        if not os.path.exists(bp):
            continue
        o, b = entries(os.path.join(orig_dir, fn)), entries(bp)
        if set(o) != set(b):
            raise SystemExit('%s: line numbers differ from the original' % fn)
        n = 0
        for k in sorted(b):
            if b[k] != o[k]:
                if b'\t' in b[k] or b'\n' in b[k]:
                    raise SystemExit('%s %d: tab or newline in text' % (fn, k))
                rows.append(b'%d\t%d\t%s\n' % (lib, k, b[k]))
                n += 1
        os.remove(bp)
        print('%-20s lib %2d: %d lines' % (fn, lib, n))
    with open(out_path, 'wb') as f:
        f.writelines(rows)
    print('%d lines -> %s' % (len(rows), out_path))


if __name__ == '__main__':
    main(*sys.argv[1:4])
