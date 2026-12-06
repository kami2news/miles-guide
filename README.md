# miles-guide

JALマイル（JALマイレージバンク）とデルタ スカイマイルのしくみをまとめた Web ページ「マイル早わかり」です。

- `index.html`・`jal-use.html`・`jal-calc.html` … JAL：貯める／使う／上級会員・計算
- `delta.html`・`delta-use.html`・`delta-calc.html` … デルタ：貯める／使う／メダリオン・計算
- `about.html` … このサイトについて・広告について・お問い合わせ
- `privacy.html` … プライバシーポリシー・免責事項

2026/12/5 時点で公式サイトなどを調べてまとめた内容です。制度は予告なく変わるため、申し込みや予約の前に公式サイトで確認してください。

## 広告と収益化の道具

| すること | コマンド・ファイル |
|---|---|
| 題名・説明・広告の枠・お知らせ・フッターを入れ直す | `python3 tools/site.py apply` |
| 独自ドメインに移す（CNAME・canonical・sitemap.xml・robots.txt） | `python3 tools/site.py domain example.com` |
| AdSense の審査用コードと ads.txt を入れる | `python3 tools/site.py adsense ca-pub-0000000000000000` |
| お問い合わせのメール窓口を入れる | `python3 tools/site.py contact contact@example.com` |
| 紹介リンク（ASP の広告リンク）を貼る | `pr-links.js` の各枠の `links` に書く。空の枠は表示されない |

広告の枠は 7 か所（各ページの本文のまとまりの終わり）。リンクが 1 つでも入ったページでは、題名の下に「このページには広告があります」のお知らせが出る（`pr.js`）。決まりは `about.html` の「広告について」と `pr-links.js` の冒頭に書いた。

designed with KM1
