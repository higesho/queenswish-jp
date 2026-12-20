"""Boxes, texts and styles of the Queen's Wish 2: The Tormentor UI images (used by make_images.py).

Coordinates were measured on the original images in
"Queen's Wish 2 Files/Queen's Wish 2 Graphics Core" (boxes are (x0, y0, x1, y1), x1/y1 exclusive).
Only SIL OFL fonts are used (Noto Serif JP, BIZ UDPGothic): see OFL.txt in the release.
Tutorial pictures G550-G563: text sits on transparent pixels; the boxes are cut around the
arrows, which start right after the English lines.
"""

FONTS = 'C:/Windows/Fonts/'
SERIF_BLACK = (FONTS + 'NotoSerifJP-VF.ttf', 0, 'Black')
SERIF_BOLD = (FONTS + 'NotoSerifJP-VF.ttf', 0, 'Bold')
UDP_B = (FONTS + 'BIZ-UDGothicB.ttc', 1)   # BIZ UDPゴシック Bold

TUT = (58, 34, 2)

STYLES = {
    # G158 title menu: light grey letters, dark edge
    'title': {
        'glow': {'colour': (0, 0, 0), 'grow': 3, 'blur': 1.2, 'alpha': 0.7, 'offset': (1, 1)},
        'edge': {'colour': (70, 70, 70), 'width': 3},
        'fill_top': (226, 226, 226), 'fill_bottom': (196, 196, 196),
        'hi': {'colour': (250, 250, 250)},
    },
    # G203 in-game menu rows: dark brown
    'menu': {'fill': (35, 24, 3)},
    'black': {'fill': (8, 6, 4)},
    # G206/G207 captions, G288 heading
    'brown': {'fill': (76, 45, 9)},
    'tut': {'fill': TUT},
    'tutk': {'shadow': {'colour': (0, 0, 0), 'offsets': [(1, 1)], 'alpha': 0.4}, 'fill': (0, 0, 0)},
    'tutb': {'shadow': {'colour': (61, 38, 5), 'offsets': [(1, 1)], 'alpha': 0.4}, 'fill': (61, 38, 5)},
    'travel': {
        'edge': {'colour': (90, 30, 10), 'width': 3},
        'fill_top': (250, 170, 90), 'fill_bottom': (220, 100, 40),
        'hi': {'colour': (255, 230, 190)},
    },
    'adv': {'glow': {'colour': (0, 0, 0), 'grow': 3, 'blur': 1.0, 'alpha': 0.6}, 'fill': (76, 52, 2)},
}


def T(box, lines, size, style='tut', font=SERIF_BLACK, **kw):
    d = dict(box=box, lines=lines, font=font, size=size, style=style)
    d.update(kw)
    return d


def tut(name, boxes, texts):
    return {'erase': [('clear', b) for b in boxes], 'texts': texts}


SPEC = {}

# ---------------------------------------------------------------- title / menus
SPEC['G158.png'] = {
    'erase': [('clear', (0, 0, 380, 500))],
    'texts': [
        T((10, 34, 370, 78), ['ニューゲーム'], 36, 'title'),
        T((10, 84, 370, 128), ['ロード'], 36, 'title'),
        T((10, 176, 370, 219), ['説明書'], 36, 'title'),
        T((10, 226, 370, 270), ['設定'], 36, 'title'),
        T((10, 276, 370, 319), ['メダル'], 36, 'title'),
        T((10, 326, 370, 370), ['クレジット'], 36, 'title'),
        T((10, 376, 370, 420), ['終了'], 36, 'title'),
    ],
    'preview_bg': (90, 60, 40), 'preview_scale': 1,
}

_g203 = ['ゲームに戻る', None, 'セーブ', 'ロード', None, '設定', 'ショートカットキー', 'チートコード入力',
         'メイン画面に戻る', '終了']
SPEC['G203.png'] = {
    'erase': [('clear', (1, 29 * i + 1, 278, 29 * i + 29)) for i in range(10)],
    'texts': [T((4, 29 * i + 2, 275, 29 * i + 29), [s], 21, 'menu') for i, s in enumerate(_g203) if s],
    'preview_bg': (220, 200, 160),
}

for _n in ('G206.png', 'G207.png'):
    # QW2: black captions with a soft shadow on the opaque parchment of the sheet
    SPEC[_n] = {
        'erase': [('inpaint', (182, 4, 296, 31), 'dark', 150, 2), ('grain', (182, 4, 296, 31), (310, 4, 420, 32), 1.0),
                  ('inpaint', (177, 309, 301, 335), 'dark', 150, 2), ('grain', (177, 309, 301, 335), (310, 312, 430, 338), 1.0)],
        'texts': [T((176, 4, 302, 32), ['装備中'], 23, 'tutk'),
                  T((174, 309, 304, 335), ['荷物'], 23, 'tutk')],
        'preview_bg': (200, 180, 140),
    }

SPEC['G288.png'] = {
    'erase': [('clear', (0, 0, 420, 34))],
    'texts': [T((8, 3, 410, 33), ['冒険は続く……'], 30, 'adv', align='left')],
    'preview_bg': (200, 180, 140),
}

# G501: "Travel" button label on the white colour key of an RGB sheet
SPEC['G501.png'] = {
    'erase': [('fill', (0, 203, 96, 231), (255, 255, 255, 255))],
    'texts': [T((0, 203, 96, 231), ['移動'], 26, 'travel', font=UDP_B)],
    'preview_bg': (255, 255, 255),
}
# G133 (QW1: "Loading" stone plate) no longer exists in QW2: the sheet has no such plate.

# ---------------------------------------------------------------- tutorial pictures
# QW2 re-rendered these 450x166 pictures: black letters (G562: brown) with a 1px soft shadow,
# no halo.  Erase boxes are plain rectangles ('clear') stopped just short of the arrow tails
# (arrows carry a white glow of their own); 'restore' polygons put arrow pixels back where a
# letter touched the arrow.
SPEC['G550.png'] = tut('G550', [(140, 42, 314, 92), (170, 92, 280, 117)],
                       [T((166, 42, 312, 116), ['扉や箱を開ける', 'には、それを', '選択します。'], 20, 'tutk')])
SPEC['G551.png'] = tut('G551', [(36, 22, 202, 48), (36, 48, 210, 98)],
                       [T((38, 24, 200, 96), ['箱を選択して', '中の剣を', '取り出します。'], 22, 'tutk')])
SPEC['G552.png'] = tut('G552', [(0, 0, 308, 30), (10, 113, 135, 137), (10, 138, 282, 165)],
                       [T((0, 2, 308, 30), ['剣を手に入れて装備するには：'], 22, 'tutk', align='left', dx=4),
                        T((13, 112, 122, 138), ['1. 剣を選択'], 20, 'tutk', align='left'),
                        T((13, 138, 282, 164), ['2. キャラクターを選択'], 20, 'tutk', align='left')])
SPEC['G552.png']['restore'] = [('poly', [(113, 103), (141, 119), (141, 128), (113, 111)])]
SPEC['G553.png'] = tut('G553', [(10, 58, 141, 125), (10, 125, 129, 150), (318, 8, 445, 76)],
                       [T((12, 60, 130, 148), ['敵を攻撃する', 'には、敵の', 'いるマスを', '選択します。'], 20, 'tutk', align='left'),
                        T((320, 8, 449, 76), ['能力を使う', 'には、この', 'ボタンを押す：'], 19, 'tutk', align='left')])
SPEC['G554.png'] = tut('G554', [(46, 55, 296, 108)],
                       [T((50, 57, 296, 106), ['このボタンを押すと', '戦闘モードを終えます。'], 22, 'tutk')])
SPEC['G555.png'] = tut('G555', [(32, 56, 247, 110)],
                       [T((36, 58, 245, 108), ['キャラクターを選択', 'すると話しかけます。'], 21, 'tutk')])
SPEC['G556.png'] = tut('G556', [(0, 24, 173, 51), (0, 52, 227, 130)],
                       [T((2, 26, 214, 128), ['歯車ボタンで', 'セーブとロード、', '設定の変更、', '終了ができます。'], 21, 'tutk', align='left')])
SPEC['G557.png'] = tut('G557', [(8, 36, 218, 88), (8, 88, 240, 118)],
                       [T((10, 38, 216, 116), ['この石の標識を', '選択すると、建物や', '露店を再建できます。'], 21, 'tutk', align='left')])
SPEC['G558.png'] = tut('G558', [(99, 20, 266, 70), (99, 70, 226, 108), (99, 108, 266, 133)],
                       [T((100, 20, 262, 132), ['建物を買うには：', '1. 購入ボタンを', '押します。', '2. 「+」ボタン', 'で購入します。'], 18, 'tutk', align='left')])
SPEC['G559.png'] = tut('G559', [(99, 4, 289, 160)],
                       [T((101, 4, 288, 158), ['店を置くには：', '1. 配置ボタンを押す。', '2. 置く店を選ぶ。',
                                               '3. 地面の場所を', '選ぶ。'], 19, 'tutk', align='left')])
SPEC['G560.png'] = tut('G560', [(82, 8, 312, 32), (82, 32, 281, 74), (82, 74, 252, 93), (82, 97, 266, 122)],
                       [T((84, 8, 278, 120), ['能力を使うには：', '1. これで能力を使う。', '2. これで物を使う。',
                                              '3. 使う物/能力を', '選びます。'], 18, 'tutk', align='left')])
SPEC['G561.png'] = tut('G561', [(10, 48, 214, 71), (10, 71, 208, 92), (10, 92, 218, 112), (10, 113, 200, 135), (10, 136, 145, 158)],
                       [T((14, 48, 212, 158), ['キャラクターの訓練：', '1. 技能ボタンを押す。', '2. 訓練するタブを選ぶ。',
                                               '3. 技能を選んで', '訓練/解除。'], 19, 'tutk', align='left')])
SPEC['G562.png'] = tut('G562', [(10, 18, 202, 40), (10, 40, 202, 62), (10, 62, 245, 83), (10, 83, 184, 108), (10, 108, 200, 127), (10, 127, 168, 150)],
                       [T((14, 18, 202, 148), ['パーティの編成：', '1. このボタンを押す。', '2. 押すとパーティに',
                                               '加える/外す。', '3. 押すと新しい', 'キャラを作る。'], 19, 'tutb', align='left')])
SPEC['G563.png'] = tut('G563', [(0, 16, 236, 69), (0, 69, 242, 98)],
                       [T((4, 18, 236, 95), ['このボタンで', '近接武器と', '飛び道具を切り替え。'], 22, 'tutk', align='left')])
for _k in SPEC:
    SPEC[_k].setdefault('preview_bg', (226, 206, 160))

# G128: UI atlas - "MAP" / "ROSTER" panel titles, the "Map" button label and the
# ability-category tabs (Combat/Magic/Support/Cultural, on transparent pixels)
SPEC['G128.png'] = {
    'erase': [('inpaint', (812, 4, 868, 25), 'dark', 200, 1),
              ('inpaint', (758, 303, 842, 324), 'dark', 200, 1),
              ('inpaint', (514, 636, 568, 656), 'dark', 130, 1),
              ('clear', (488, 396, 592, 432)), ('clear', (488, 444, 592, 482)),
              ('clear', (484, 492, 592, 528)), ('clear', (484, 540, 592, 576))],
    'texts': [T((780, 4, 900, 27), ['地図'], 17, 'black', font=UDP_B),
              T((740, 302, 858, 325), ['名簿'], 17, 'black', font=UDP_B),
              T((514, 636, 568, 657), ['地図'], 16, 'black', font=UDP_B),
              T((490, 399, 583, 429), ['戦闘'], 22, 'menu'),
              T((490, 448, 583, 478), ['魔法'], 22, 'menu'),
              T((488, 495, 583, 525), ['支援'], 22, 'menu'),
              T((488, 543, 583, 573), ['文化'], 22, 'menu')],
    'preview_bg': (200, 180, 140),
}
