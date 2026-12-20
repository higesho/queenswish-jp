/* 検索式フックのパターン（tools/mksig.py が Steam 版 v2.0の .text から作る。手で直さない）
   kind 0: 一致位置 + off が目的のコード
   kind 1: 一致位置 + iend + disp32(一致位置 + dpos) が目的のデータ */
typedef struct { const char *name; int kind; const char *pat; int off, dpos, iend; } Sig;
static const Sig g_sigs[] = {
    { "DRAW_TEXT", 0, "48 89 5c 24 20 55 56 57 41 54 41 57", 0, 0, 0 },   /* Steam 1400ab4d0 */
    { "DRAW_ASCII", 0, "40 53 55 57 41 54 41 55 48 81 ec f0 00 00 00", 0, 0, 0 },   /* Steam 1400aef80 */
    { "BLIT", 0, "48 85 c9 0f 84 ?? ?? ?? ?? 4c 8b dc", 0, 0, 0 },   /* Steam 140009d80 */
    { "CLIP_RECT", 0, "48 8b 01 4c 8b c2 4c 8b d0 49 c1 e8 10", 0, 0, 0 },   /* Steam 1400b1b70 */
    { "SUBST", 0, "40 55 53 56 57 48 8d ac 24 a8 fc ff ff", 0, 0, 0 },   /* Steam 1400abe10 */
    { "BROTHER", 0, "48 b8 62 72 6f 74 68 65 72 00 44 88 6c 24 30", 0, 0, 0 },   /* Steam 1400ac09a */
    { "SPRINTF", 0, "48 89 54 24 10 4c 89 44 24 18 4c 89 4c 24 20 53 56 57 48 83 ec 30 48 8b da 48 8d 74 24 60 48 8b f9 e8 ?? ?? ?? ?? 4c 8b cb", 0, 0, 0 },   /* Steam 1400022b0 */
    { "LIB_TEXT", 0, "48 89 5c 24 18 55 56 57 48 81 ec 50 02 00 00 48 8b 05 ?? ?? ?? ?? 48 33 c4 48 89 84 24 40 02 00 00 49 0f bf e8", 0, 0, 0 },   /* Steam 1400b11b0 */
    { "CLIP", 1, "48 8b 15 ?? ?? ?? ?? e8 ?? ?? ?? ?? 48 8d 4c 24 40", 0, 3, 7 },   /* Steam 14013f088 */
    { "OFS_X", 1, "0f b7 05 ?? ?? ?? ?? 33 f6 0f b7 0d ?? ?? ?? ??", 0, 3, 7 },   /* Steam 14018c9b0 */
    { "OFS_Y", 1, "0f b7 0d ?? ?? ?? ?? 41 0f b7 f9 48 89 54 24 38", 0, 3, 7 },   /* Steam 14018c9b4 */
    { "CHARMAP", 1, "48 8d 0d ?? ?? ?? ?? 4c 89 b4 24 28 01 00 00", 0, 3, 7 },   /* Steam 1400e52b0 */
    { "CUR_FONT", 1, "4c 89 05 ?? ?? ?? ?? 66 44 89 1d ?? ?? ?? ?? 66 41 3b f4", 0, 3, 7 },   /* Steam 14018c9b8 */
    { "LINE_ACC", 1, "66 44 89 1d ?? ?? ?? ?? 66 41 3b f4", 0, 4, 8 },   /* Steam 14018c9c4 */
    { "PEN_X", 1, "66 89 05 ?? ?? ?? ?? 0f b7 44 24 38", 0, 3, 7 },   /* Steam 1401920d0 */
    { "PEN_Y", 1, "66 89 05 ?? ?? ?? ?? 0f b7 85 e8 07 00 00 66 89 44 24 20 e8 ?? ?? ?? ?? e9 ?? ?? ?? ?? 0f b7 d6", 0, 3, 7 },   /* Steam 140192960 */
    { "COLOR_R", 1, "f3 44 0f 10 15 ?? ?? ?? ?? 32 c0 f3 44 0f 10 1d ?? ?? ?? ??", 0, 5, 9 },   /* Steam 140100a5c */
    { "COLOR_G", 1, "f3 44 0f 10 1d ?? ?? ?? ?? 33 ed f3 44 0f 10 25 ?? ?? ?? ??", 0, 5, 9 },   /* Steam 140100a54 */
    { "COLOR_B", 1, "f3 44 0f 10 25 ?? ?? ?? ?? 44 0f b7 e5", 0, 5, 9 },   /* Steam 140100a58 */
    { "FONT0", 1, "4c 8d 05 ?? ?? ?? ?? 41 bb 0d 00 00 00", 0, 3, 7 },   /* Steam 14010c720 */
    { "RENDERER", 1, "48 8b 0d ?? ?? ?? ?? 0f 5a c0 41 c0 e1 03", 0, 3, 7 },   /* Steam 14013f098 */
};
enum { S_DRAW_TEXT, S_DRAW_ASCII, S_BLIT, S_CLIP_RECT, S_SUBST, S_BROTHER, S_SPRINTF, S_LIB_TEXT, S_CLIP, S_OFS_X, S_OFS_Y, S_CHARMAP, S_CUR_FONT, S_LINE_ACC, S_PEN_X, S_PEN_Y, S_COLOR_R, S_COLOR_G, S_COLOR_B, S_FONT0, S_RENDERER, S_COUNT };
