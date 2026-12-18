"""Boxes, texts and styles of the Queen's Wish: The Conqueror UI images (used by make_images.py).

Coordinates were measured on the original images in
"Queen's Wish Files/Queen's Wish Graphics Core" (boxes are (x0, y0, x1, y1), x1/y1 exclusive).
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
    'travel': {
        'edge': {'colour': (90, 30, 10), 'width': 3},
        'fill_top': (250, 170, 90), 'fill_bottom': (220, 100, 40),
        'hi': {'colour': (255, 230, 190)},
    },
    'loading': {'fill': (30, 30, 30)},
}


def T(box, lines, size, style='tut', font=SERIF_BLACK, **kw):
    d = dict(box=box, lines=lines, font=font, size=size, style=style)
    d.update(kw)
    return d


def tut(name, boxes, texts):
    return {'erase': [('cleartext', b) for b in boxes], 'texts': texts}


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
    SPEC[_n] = {
        'erase': [('inpaint', (170, 4, 300, 34), 'dark', 150, 1), ('clear', (175, 309, 310, 331))],
        'texts': [T((170, 4, 300, 34), ['装備中'], 21, 'brown'),
                  T((170, 309, 310, 331), ['荷物'], 20, 'brown')],
        'preview_bg': (200, 180, 140),
    }

SPEC['G288.png'] = {
    'erase': [('clear', (4, 3, 400, 34))],
    'texts': [T((6, 3, 400, 34), ['冒険は続く……'], 26, 'brown', align='left')],
    'preview_bg': (200, 180, 140),
}

# G501: "Travel" button label on the white colour key of an RGB sheet
SPEC['G501.png'] = {
    'erase': [('fill', (0, 203, 96, 231), (255, 255, 255, 255))],
    'texts': [T((0, 203, 96, 231), ['移動'], 26, 'travel', font=UDP_B)],
    'preview_bg': (255, 255, 255),
}
# G133: "Loading" on the stone plate
SPEC['G133.png'] = {
    'erase': [('inpaint', (112, 290, 215, 312), 'dark', 90, 1)],
    'texts': [T((112, 290, 215, 312), ['読み込み中'], 15, 'loading', font=UDP_B)],
}

# ---------------------------------------------------------------- tutorial pictures
SPEC['G550.png'] = tut('G550', [(125, 25, 305, 120)],
                       [T((128, 28, 302, 112), ['扉や箱を', '開けるには、', 'それを選択します。'], 20)])
SPEC['G551.png'] = tut('G551', [(18, 40, 200, 120)],
                       [T((22, 44, 197, 118), ['箱を選択して', '剣を取り出し', 'ます。'], 22)])
SPEC['G552.png'] = tut('G552', [(0, 0, 310, 37), (5, 108, 295, 162)],
                       [T((0, 0, 308, 36), ['剣を手に入れて装備するには：'], 22, align='left', dx=4),
                        T((8, 110, 136, 135), ['1. 剣を選択'], 20, align='left'),
                        T((8, 135, 289, 160), ['2. キャラクターを選択'], 20, align='left')])
SPEC['G552.png']['erase'].append(('clear', (94, 111, 140, 137)))   # "it." touches the arrow
SPEC['G552.png']['restore'] = [('poly', [(115, 111), (133, 111), (150, 129), (139, 131)])]
SPEC['G553.png'] = tut('G553', [(0, 15, 152, 140), (305, 0, 450, 88)],
                       [T((2, 18, 150, 137), ['敵を攻撃する', 'には、敵の', 'いるマスを', '選択します。'], 20, align='left'),
                        T((308, 0, 450, 86), ['能力を使う', 'には、この', 'ボタンを押す：'], 20, align='left')])
SPEC['G554.png'] = tut('G554', [(48, 52, 305, 110)],
                       [T((50, 55, 302, 108), ['このボタンを押すと', '戦闘モードを終えます。'], 22)])
SPEC['G555.png'] = tut('G555', [(28, 50, 250, 115)],
                       [T((30, 52, 246, 112), ['キャラクターを選択', 'すると話しかけます。'], 21)])
SPEC['G556.png'] = tut('G556', [(0, 22, 240, 130)],
                       [T((2, 25, 236, 126), ['歯車ボタンで', 'セーブとロード、', '設定の変更、', '終了ができます。'], 21, align='left')])
SPEC['G557.png'] = tut('G557', [(5, 35, 240, 115)],
                       [T((8, 38, 238, 112), ['この石の標識を', '選択すると、建物や', '露店を再建できます。'], 21, align='left')])
SPEC['G558.png'] = tut('G558', [(96, 15, 266, 130)],
                       [T((98, 18, 264, 128), ['建物を買うには：', '1. 購入ボタンを', '押します。', '2. 「+」ボタン', 'で購入します。'], 17, align='left')])
SPEC['G559.png'] = tut('G559', [(95, 2, 293, 165)],
                       [T((97, 4, 291, 163), ['店を置くには：', '1. 配置ボタンを押す。', '2. 置く店を選ぶ。',
                                               '3. 地面の場所を', '選ぶ。'], 18, align='left')])
SPEC['G560.png'] = tut('G560', [(77, 2, 308, 120)],
                       [T((79, 4, 306, 117), ['能力を使うには：', '1. これで能力を使う。', '2. これで物を使う。',
                                              '3. 使う物/能力を', '選びます。'], 18, align='left')])
SPEC['G561.png'] = tut('G561', [(12, 46, 222, 162)],
                       [T((14, 49, 207, 160), ['キャラクターの訓練：', '1. 技能ボタンを押す。', '2. 訓練するタブを選ぶ。',
                                               '3. 技能を選んで', '訓練/解除。'], 19, align='left')])
SPEC['G562.png'] = tut('G562', [(12, 42, 255, 180)],
                       [T((14, 44, 252, 177), ['パーティの編成：', '1. このボタンを押す。', '2. 押すとパーティに',
                                               '加える/外す。', '3. 押すと新しい', 'キャラを作る。'], 19, align='left')])
SPEC['G563.png'] = tut('G563', [(0, 2, 245, 82)],
                       [T((0, 4, 242, 79), ['このボタンで', '近接武器と', '飛び道具を切り替え。'], 22, align='left', dx=4)])
# letters that touch an arrow tail
SPEC['G561.png']['erase'] += [('clear', (180, 92, 216, 110)), ('clear', (100, 136, 141, 154))]
SPEC['G560.png']['erase'] += [('clear', (82, 55, 97, 71))]
for _k in SPEC:
    SPEC[_k].setdefault('preview_bg', (226, 206, 160))

# G128: UI atlas - "Map" / "Roster" panel titles and the ability-category tabs
SPEC['G128.png'] = {
    'erase': [('inpaint', (818, 7, 862, 26), 'dark', 200, 1),
              ('inpaint', (770, 304, 822, 324), 'dark', 200, 1),
              ('clear', (486, 398, 582, 428)), ('clear', (486, 446, 582, 478)),
              ('clear', (486, 494, 582, 526)), ('clear', (486, 542, 582, 572))],
    'texts': [T((780, 5, 900, 28), ['地図'], 17, 'black', font=UDP_B),
              T((740, 302, 852, 324), ['名簿'], 17, 'black', font=UDP_B),
              T((486, 398, 582, 428), ['戦闘'], 22, 'menu'),
              T((486, 446, 582, 478), ['魔法'], 22, 'menu'),
              T((486, 494, 582, 526), ['支援'], 22, 'menu'),
              T((486, 542, 582, 572), ['文化'], 22, 'menu')],
    'preview_bg': (200, 180, 140),
}
