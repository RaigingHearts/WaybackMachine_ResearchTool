# WaybackMachine_ResearchTool

Wayback Machine の保存記録を調査し、指定した参照 URL のアーカイブ候補と取得結果を記録するための小さな調査ツールです。

## 調査対象

このリポジトリの初期調査対象は、データセット内で参照されていた次の 3 URL です。

1. http://www.ab.cyberhome.ne.jp/~vocj/detasyu/morseqcode.htm
2. http://scout.o.oo7.jp/mourusu.pdf
3. https://www.tele.soumu.go.jp/horei/law_honbun/72393000.html

## 調査上の注意

- Wayback Machine の CDX 検索結果に記録があることと、保存コンテンツが完全・真正であることは同義ではありません。
- 保存日時、HTTP ステータス、MIME type などのメタデータと、実際に取得した保存コンテンツを分けて確認します。
- アーカイブの取得に失敗した URL があっても、ほかの URL の調査を継続できる設計にします。
- このリポジトリの初期化時点では、対象 URL のアーカイブ有無や内容の検証結果は確定していません。

## 開発環境

主な動作確認対象は Python 3.8.10 / Windows 7 です。実際の Wayback Machine への接続確認は、ネットワーク接続可能な環境で別途実施します。

## Status

Repository initialized. The research script, tests, and usage instructions will be added on a working branch.
