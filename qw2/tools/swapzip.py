"""Make the next release ZIP from the previous one, replacing only the DLL and the README.

usage: python -I swapzip.py OLD_ZIP NEW_ZIP VERSION PAGE_URL HISTORY_TXT
The DLL comes from src/build/release; README.txt from dist_src (same placeholders as build_release.py).
"""
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.dirname(HERE)


def main(argv):
    if len(argv) != 5:
        print(__doc__)
        return 2
    old, new, version, page, hist = argv
    dll = open(os.path.join(MOD, 'src', 'build', 'release', 'version.dll'), 'rb').read()
    if b'cmd.txt' in dll:
        raise SystemExit('the release DLL contains the test harness')
    h = open(hist, encoding='utf-8').read().strip('\n')
    t = open(os.path.join(MOD, 'dist_src', 'README.txt'), encoding='utf-8').read()
    t = t.replace('__VERSION__', version).replace('__PAGE_URL__', page).replace('__HISTORY__', h)
    t = t.replace('\r\n', '\n').replace('\n', '\r\n')
    readme = t.encode('utf-8-sig')
    with zipfile.ZipFile(old) as zi, zipfile.ZipFile(new, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as zo:
        for info in zi.infolist():
            name = info.filename
            if name == 'version.dll':
                data = dll
            elif name == 'queenswish2_jp/README.txt':
                data = readme
            else:
                data = zi.read(name)
            zo.writestr(name, data)
    print(new)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
