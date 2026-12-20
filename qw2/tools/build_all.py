"""Build every translated file and the patch from the translations.

usage: python -I build_all.py [--install] [--no-fix]

1. trans/term_fixes.json applied to trans/ja and trans_exe/ja
2. build_data/root/Queen's Wish 2 Files/Scripts          (build_scripts.py)
3. build_data/root/Queen's Wish 2 Files/QW2ScenData.dat   (qw_scen.py, glossary + trans/scen_fix.json)
4. build_data/root/Queen's Wish 2 Files/Graphics Core/<img_out files>
2b. textlib.txt: the text*.txt libraries' translations (make_textlib.py; the files stay English)
5. exe_strings.tsv (exe_build.py), alias.txt (trans_exe/alias.json) and build_data/jp_patch.bin
--install: copies jp_patch.bin, exe_strings.tsv, alias.txt and textlib.txt into <game>/queenswish2_jp.
"""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.dirname(HERE)
GAME = os.path.dirname(MOD)
ROOT = os.path.join(MOD, 'build_data', 'root')
FILES = os.path.join(ROOT, "Queen's Wish 2 Files")


def run(*args):
    print('>', ' '.join(os.path.basename(a) if a.endswith('.py') else a for a in args))
    subprocess.check_call([sys.executable, '-I'] + list(args), cwd=MOD)


def scen_trans():
    """English -> Japanese for QW2ScenData.dat: kept glossary terms, then trans/scen_fix.json."""
    out = {}
    scen = {u['en'] for u in json.load(open(os.path.join(MOD, 'work', 'scen_units.json'), encoding='utf-8'))}
    for t in json.load(open(os.path.join(MOD, 'trans', 'glossary.json'), encoding='utf-8')):
        if t.get('ja') and (t.get('keep') or t['en'] in scen):
            out[t['en']] = t['ja']
    fp = os.path.join(MOD, 'trans', 'scen_fix.json')
    if os.path.exists(fp):
        out.update(json.load(open(fp, encoding='utf-8')))
    p = os.path.join(MOD, 'build_data', 'scen_trans.json')
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=0)
    return p


def write_alias():
    a = json.load(open(os.path.join(MOD, 'trans_exe', 'alias.json'), encoding='utf-8'))
    with open(os.path.join(MOD, 'alias.txt'), 'wb') as f:
        for k, v in sorted(a.items()):
            f.write(b'~' + k.encode('ascii') + b'\t' + v.encode('euc_jp') + b'\n')


def main(argv):
    t = os.path.join(HERE, '{}.py')
    if '--no-fix' not in argv:   # skip while translators are still writing trans/ja
        run(t.format('term_fix'), 'trans/term_fixes.json', 'trans/ja', 'trans_exe/ja')
    shutil.rmtree(ROOT, ignore_errors=True)
    os.makedirs(os.path.join(FILES, 'Scripts'))
    os.makedirs(os.path.join(FILES, "Queen's Wish 2 Graphics Core"))
    run(t.format('build_scripts'), 'orig/Scripts', 'trans', os.path.join(FILES, 'Scripts'))
    run(t.format('make_textlib'), 'orig/Scripts', os.path.join(FILES, 'Scripts'), 'textlib.txt')
    run(t.format('qw_scen'), 'build', 'orig/QW2ScenData.dat', scen_trans(), os.path.join(FILES, 'QW2ScenData.dat'))
    img = os.path.join(MOD, 'img_out')
    if os.path.isdir(img):
        for fn in sorted(os.listdir(img)):
            shutil.copy2(os.path.join(img, fn), os.path.join(FILES, "Queen's Wish 2 Graphics Core", fn))
    run(t.format('exe_build'), 'trans_exe', 'exe_strings.tsv')
    write_alias()
    run(t.format('make_patch'), GAME, ROOT, os.path.join(MOD, 'build_data', 'jp_patch.bin'))
    if '--install' in argv:
        d = os.path.join(GAME, 'queenswish2_jp')
        os.makedirs(d, exist_ok=True)
        for fn in (os.path.join('build_data', 'jp_patch.bin'), 'exe_strings.tsv', 'alias.txt', 'textlib.txt'):
            shutil.copy2(os.path.join(MOD, fn), d)
        print('installed into', d)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
