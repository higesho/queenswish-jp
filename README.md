# Queen's Wish: The Conqueror 日本語化パッチ

Spiderweb Software の RPG「Queen's Wish: The Conqueror」（Steam 版）を日本語で遊べるようにする非公式パッチです。会話・本・クエスト・アイテム・画面の文字・説明書まで、ゲーム内のほぼすべての文章を日本語にします。

- **紹介ページ**: https://higesho.github.io/queenswish-jp/
- **ダウンロード**: [Releases](https://github.com/higesho/queenswish-jp/releases/latest) の `QueensWish_JP_<版>.zip`
- **スパイダーウェブ作品の日本語化（作品一覧）**: https://higesho.github.io/spiderweb-ja/

![タイトル画面](docs/img/title.jpg)

## 使い方
1. ZIP の中身（`version.dll` と `queenswish_jp` フォルダ）をゲームのフォルダ（`Queen's Wish.exe` のある場所）にコピーする
2. Steam からゲームを起動する

ゲームの元のファイルは書き換えません。元に戻すときは、コピーしたファイルとフォルダを削除します。詳しくは ZIP 内の `queenswish_jp/README.txt` か紹介ページを見てください。

Steam 版（Windows、v1.2）に対応しています。対応できない版では日本語化を自動で止め、英語のまま起動します。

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
- `tools/` — 翻訳の抽出・検査・組み立て、画像の描き直し、差分パッチ（`make_patch.py`）と配布 ZIP（`build_release.py`）の作成
- `docs/` — 紹介ページ

訳文のデータはこのリポジトリには入れていません。配布 ZIP にだけ入っています。

## 不具合・誤訳の報告
表示の崩れ、誤訳、不自然な言い回しなどは [Issues](https://github.com/higesho/queenswish-jp/issues) にお寄せください。

## 免責
本パッチは非公式のファン翻訳であり、Spiderweb Software とは関係ありません。使用は自己責任でお願いします。Queen's Wish は Spiderweb Software の商標です。
