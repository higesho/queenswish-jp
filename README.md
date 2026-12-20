# Queen's Wish 日本語化パッチ

Spiderweb Software の RPG「Queen's Wish」シリーズ（Steam 版）を日本語で遊べるようにする非公式パッチです。

| 作品 | 紹介ページ | ダウンロード | ソース |
|---|---|---|---|
| Queen's Wish: The Conqueror | https://higesho.github.io/queenswish-jp/ | [v1.1](https://github.com/higesho/queenswish-jp/releases/tag/v1.1) `QueensWish_JP_v1.1.zip` | `src/` `tools/` `dist_src/` |
| Queen's Wish 2: The Tormentor | https://higesho.github.io/queenswish-jp/qw2/ | [qw2-v1.0](https://github.com/higesho/queenswish-jp/releases/tag/qw2-v1.0) `QueensWish2_JP_v1.0.zip` | `qw2/` |

QW2 の作りは QW1 とほぼ同じです（`qw2/src` の `version.dll`、`qw2/tools`）。違いは、テキストライブラリ（`text*.txt`）をゲームのファイルとしては英語のまま残し、訳を `queenswish2_jp/textlib.txt` から DLL が返すことです。日本語の量が多いと、ゲームが `textplot.txt` を読み込めなくなるためです。

---

## Queen's Wish: The Conqueror

Spiderweb Software の RPG「Queen's Wish: The Conqueror」（Steam 版）を日本語で遊べるようにする非公式パッチです。会話・本・クエスト・アイテム・画面の文字・説明書まで、ゲーム内のほぼすべての文章を日本語にします。

- **紹介ページ**: https://higesho.github.io/queenswish-jp/
- **ダウンロード**: [Releases](https://github.com/higesho/queenswish-jp/releases/tag/v1.1) の `QueensWish_JP_<版>.zip`
- **スパイダーウェブ作品の日本語化（作品一覧）**: https://higesho.github.io/spiderweb-ja/

![タイトル画面](docs/img/title.jpg)

## 使い方
1. ZIP の中身（`version.dll` と `queenswish_jp` フォルダ）をゲームのフォルダ（`Queen's Wish.exe` のある場所）にコピーする
2. Steam からゲームを起動する

ゲームの元のファイルは書き換えません。元に戻すときは、コピーしたファイルとフォルダを削除します。詳しくは ZIP 内の `queenswish_jp/README.txt` か紹介ページを見てください。

Steam 版（Windows、v1.2）で動作を確認しています。書き換える場所は起動時に `Queen's Wish.exe` の中から探すので（v1.1 から）、ゲームが更新されても多くの場合そのまま動きます。見つからない版では日本語化を自動で止め、英語のまま起動します。

## 翻訳の規模
| 対象 | 件数 |
|---|---|
| 会話・本・イベント・説明の文 | 20,402 |
| 人物・アイテム・能力・地名の名前 | 1,318 |
| 画面・メッセージ・操作の文字 | 898 |
| 文字入りの画像 | 22 枚 |

全文を英語の原文と一文ずつ突き合わせて見直しています。

## 中身
- `src/` — `version.dll`（プロキシ DLL）。日本語の描画、ファイルの差し替え、exe 内の文字列の置き換え。`build.bat` で配布版、`build.bat test` で試験用（配布しない）
  - フックする関数と使う変数は固定アドレスを持たず、`sigs.h` の伏せ字付きバイト列で `.text` を検索して求める（`tools/mksig.py` が Steam 版 v1.2 の exe から作る）
  - exe 内の文字列は英文の中身で探し、参照する命令は `.text` を一度なめて見つける。見つかった参照の種類と数が表と合うときだけ置き換える
- `tools/` — 翻訳の抽出・検査・組み立て、画像の描き直し、差分パッチ（`make_patch.py`）と配布 ZIP（`build_release.py`、前の版からの差し替えは `swapzip.py`）の作成
- `docs/` — 紹介ページ

訳文のデータはこのリポジトリには入れていません。配布 ZIP にだけ入っています。

## 不具合・誤訳の報告
表示の崩れ、誤訳、不自然な言い回しなどは [Issues](https://github.com/higesho/queenswish-jp/issues) にお寄せください。

## 免責
本パッチは非公式のファン翻訳であり、Spiderweb Software とは関係ありません。使用は自己責任でお願いします。Queen's Wish は Spiderweb Software の商標です。
