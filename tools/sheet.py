"""Contact sheets of the images in a folder (for spotting baked-in text).

usage: python -I sheet.py SRC_DIR OUT_PREFIX [MIN] [MAX]
"""
import glob
import os
import re
import sys

from PIL import Image, ImageDraw


def main(src, out, lo=0, hi=99999):
    files = []
    for f in sorted(glob.glob(os.path.join(src, '*.png')) + glob.glob(os.path.join(src, '*.jpg')), key=lambda p: int(re.sub(r'\D', '', os.path.basename(p)) or 0)):
        n = int(re.sub(r'\D', '', os.path.basename(f)) or 0)
        if lo <= n <= hi:
            files.append(f)
    W = 1600
    page, x, y, rowh, k = None, 0, 0, 0, 0

    def flush():
        nonlocal page, k
        if page is not None:
            page.save('%s_%02d.png' % (out, k))
            k += 1
        page = Image.new('RGB', (W, 1200), (80, 80, 80))

    flush()
    for f in files:
        im = Image.open(f).convert('RGBA')
        s = min(1.0, 500 / im.width, 300 / im.height)
        if s < 1:
            im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))))
        if x + im.width > W:
            x, y, rowh = 0, y + rowh + 16, 0
        if y + im.height + 16 > 1200:
            flush()
            x, y, rowh = 0, 0, 0
        page.paste(im, (x, y + 14), im)
        ImageDraw.Draw(page).text((x + 2, y), os.path.basename(f), fill=(255, 255, 0))
        x += im.width + 6
        rowh = max(rowh, im.height)
    page.save('%s_%02d.png' % (out, k))
    print(k + 1, 'pages')


if __name__ == '__main__':
    a = sys.argv[1:]
    main(a[0], a[1], *(int(v) for v in a[2:]))
