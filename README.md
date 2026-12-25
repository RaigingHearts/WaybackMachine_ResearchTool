# WaybackMachine_ResearchTool

Wayback Machine の保存記録を調査し、指定した参照 URL のアーカイブ候補と取得結果を記録する Python ツールです。

## 調査対象

データセット末尾の「参照元資料」欄に記載された 8 URL を対象にします。

1. 総務省「無線局運用規則」
   https://www.tele.soumu.go.jp/horei/law_honbun/72393000.html
2. JARL「モールス符号 早見表（2017）」
   https://www.jarl.org/Japanese/A_Shiryo/A-C_Morse/morse_2017.pdf
3. Scout「モールス符号一覧表」
   http://scout.o.oo7.jp/mourusu.pdf
4. A1 CLUB「モールス通信資料室」
   https://a1club.org/info/CW.htm
5. A1 CLUB「和文符号（イロハ）と欧文(ABC)との対応表」
   https://a1club.org/info/jap.htm
6. 旧 cyberhome「モールス符号表」
   http://www.ab.cyberhome.ne.jp/~vocj/detasyu/morseqcode.htm
7. かそログ「モールス信号の『・』『－』を『あ』『ん』に変えると喘ぎ声になる」
   http://ksklog.blog108.fc2.com/blog-entry-966.html
8. アンサイクロペディア「モールス淫語」
   https://ja.uncyclopedia.info/wiki/モールス淫語

各資料は役割が異なります。法令の符号表・略符号、一般向け符号表、キーボード制御符号、V7符号の変換表を区別して調査します。資料間の不一致は統合せず、出典ごとに記録します。

## 動作環境

- Python 3.8 以降
- Windows 7 / Python 3.8.10 を主な手動確認対象とする
- ネットワーク接続（Wayback Machine へのアクセス時）

## インストール

リポジトリのルートで実行します。

\`\`\`console
python -m pip install -r requirements.txt
\`\`\`

## 実行

最新 8 件ずつのスナップショット情報を取得し、アーカイブ本文をダウンロードします。

\`\`\`console
python wayback_research.py
\`\`\`

保存先を指定する場合:

\`\`\`console
python wayback_research.py --output results
\`\`\`

メタデータだけを取得し、アーカイブ本文をダウンロードしない場合:

\`\`\`console
python wayback_research.py --metadata-only
\`\`\`

取得件数や待機時間を指定する場合:

\`\`\`console
python wayback_research.py --max-snapshots 20 --pause 2
\`\`\`

- \`--max-snapshots 0\`: CDX API から返された全件を対象にします。
- \`--pause\`: ダウンロード間の待機秒数です。既定値は 1 秒です。
- \`--metadata-only\`: スナップショットのメタデータのみ記録します。

## 出力

既定では \`wayback_results/\` に次を出力します。

- \`wayback_report.json\`: URL ごとの照会結果、スナップショットメタデータ、ダウンロード結果またはエラー
- 保存コンテンツ: MIME type に応じた拡張子を付けたファイル

ダウンロード結果には HTTP ステータス、Content-Type、保存バイト数、SHA-256 を記録します。SHA-256 は取得したファイルの同一性確認用であり、アーカイブ内容の真正性を保証するものではありません。

## テスト

ネットワークアクセスを伴わないモックテストです。

\`\`\`console
python -m unittest -v
\`\`\`

## 調査上の注意

- CDX にスナップショットが記録されていることは、保存コンテンツが完全・真正であることを意味しません。
- HTTP ステータスや MIME type だけでなく、取得した HTML / PDF の本文を確認し、データセットのどの記述を裏付けるか個別に評価してください。
- ある URL の照会やダウンロードが失敗しても、ほかの URL の調査は継続します。
- このツールの初期化時点では、対象 URL のアーカイブ有無や内容の検証結果は確定していません。
- Wayback Machine 側の API 仕様・利用制限・ネットワーク状態によって、取得件数や結果が変わる場合があります。

## 参考資料

- [waybackpy (GitHub)](https://github.com/akamhy/waybackpy)
- [waybackpy (PyPI)](https://pypi.org/project/waybackpy/)
- [Wayback CDX Server API](https://github.com/internetarchive/wayback/blob/master/wayback-cdx-server/README.md)

## 開発状況

初期実装とオフラインのモックテストを追加済みです。実際の Wayback Machine に対するライブ照会・ダウンロードは、ネットワーク接続可能な環境で別途検証が必要です。
