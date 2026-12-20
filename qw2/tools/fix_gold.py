"""Unify the currency words: kingdom resource "gold" -> 金, party money "coins" -> コイン.

usage: python -I fix_gold.py TRANS_DIR
"""
import glob
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')


def main(tdir):
    n = 0
    for cf in sorted(glob.glob(os.path.join(tdir, 'chunks', '*.json'))):
        jf = os.path.join(tdir, 'ja', os.path.basename(cf))
        if not os.path.exists(jf):
            continue
        units = {str(u['id']): u['en'] for u in json.load(open(cf, encoding='utf-8'))['units']}
        d = json.load(open(jf, encoding='utf-8'))
        ch = False
        for k, v in d.items():
            if k.startswith('_') or not isinstance(v, str) or k not in units:
                continue
            en = units[k]
            w = v
            gold = re.search(r'\b\d+ gold\b', en) and not re.search(r'\bcoins?\b', en)
            coins = re.search(r'\b\d+ coins?\b', en) and not re.search(r'\bgold\b', en)
            if gold:
                w = re.sub(r'(?:コイン|金貨|ゴールド)を(\d+)', r'金を\1', w)
                w = re.sub(r'(\d+)(?:コイン|ゴールド|の金)を', r'金を\1', w)
            if coins:
                w = re.sub(r'金貨(\d+)枚', r'\1コイン', w)
                w = re.sub(r'金貨を(\d+)枚', r'コインを\1', w)
                w = re.sub(r'(?<![資])金を(\d+)', r'コインを\1', w)
            if w != v:
                print(os.path.basename(jf), k, v, '->', w)
                d[k] = w
                ch = True
                n += 1
        if ch:
            json.dump(d, open(jf, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(n, 'changed')


if __name__ == '__main__':
    main(sys.argv[1])
