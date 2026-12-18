Queen's Wish: The Conqueror 日本語化パッチ __VERSION__
==================================================

Spiderweb Software の RPG「Queen's Wish: The Conqueror」（Steam 版）を日本語で遊べるようにする非公式パッチです。
会話・本・クエスト・アイテム名・能力の説明・画面の文字・地名・ボタンの画像など、
ゲーム内のほぼすべての文章を日本語にします。

紹介ページ: __PAGE_URL__


■ 対応しているゲーム
  Steam 版 Queen's Wish: The Conqueror（v1.2）で動作を確認しています。
  書き換える場所は起動時に Queen's Wish.exe の中から探すので、ゲームが更新されても多くの場合そのまま動きます。
  見つからない版では日本語化を自動で止め、英語のまま普通に起動します。


■ インストール
  ZIP の中身（version.dll と queenswish_jp フォルダ）を、ゲームのフォルダ
  （Queen's Wish.exe があるフォルダ）にそのままコピーするだけです。
  ゲームのフォルダは、Steam でゲームを右クリック →「管理」→「ローカルファイルを閲覧」で開けます。

  あとは Steam からゲームを起動してください。
  初回の起動時に、お手元のゲームのファイルから日本語版のデータを作り、queenswish_jp\cache フォルダに保存します。
  ゲームの元のファイルは書き換えません。

  このパッチには元のゲームのファイルは入っていません（日本語版との差分だけが入っています）。


■ アンインストール（元に戻す）
  ゲームのフォルダから version.dll と queenswish_jp フォルダを削除します。


■ 設定
  queenswish_jp\queenswish_jp.ini で、日本語フォント（既定: メイリオ太字）・文字の濃さ・大きさ・位置などを変えられます。


■ うまく動かないとき
  ・英語のままの場合: queenswish_jp\queenswish_jp.log を開き、「not translated」と出ていないか確認してください。
    ゲームのファイルが元と違う（更新された、別のMODで変更されている）と、そのファイルは英語のままになります。
    Steam の「ゲームファイルの整合性を確認」を実行すると直ることがあります。
  ・画面の文字だけ英語のままの場合は、queenswish_jp\queenswish_jp.log に「not found」や
    「references differ」と出ていないか確認してください。お使いの Queen's Wish.exe の中で
    書き換える場所が見つからなかったことを示します（ゲームの更新など）。


■ 注意
  ・英語版で作ったセーブデータを読み込むと、セーブに記録済みの文字（キャラクター名やログなど）は英語のまま表示されることがあります。
    新しく始めるのがおすすめです。
  ・キャラクター名は英字で入力してください。
  ・ウィンドウのタイトルバーは英語のままです。
  ・世界地図の絵（地図画面・オープニングの地図）に描かれた地名は英語のままです。本文の表記との対応は次のとおりです。
      Continent of Sacramentum = サクラメンタム大陸    Haven Lands = ヘイヴンの地    The Vol = ヴォル
      Ukat = ウカト    Ahriel = アーリエル    Bemerev Sea = ベメレフ海    Greatport = 大港
      Home Warren = ホーム・ウォーレン    Chinde = チンデ    Nacala = ナカラ    Mecidi = メシディ
      High Elbovo = ハイ・エルホヴォ    Sliven = スリヴェン    Vitasa = ヴィタサ    Thabblen = タブレン
      Mirba = ミルバ    Madraka = マドラカ
  ・このゲームには、台詞の音声が入ったムービーはありません（字幕の対象はありません）。
  ・誤訳や不自然な箇所、表示の崩れがあれば GitHub の Issues でお知らせください。


■ フォント
  画像の日本語の文字は Noto Serif JP と BIZ UDPゴシック（SIL Open Font License 1.1）で描いています。
  詳しくは queenswish_jp\OFL.txt をご覧ください。


■ 更新履歴
__HISTORY__

■ 免責
  本パッチは非公式のファン翻訳であり、Spiderweb Software とは関係ありません。
  使用は自己責任でお願いします。本パッチの使用により生じたいかなる損害についても責任を負いません。
  Queen's Wish は Spiderweb Software の商標です。
