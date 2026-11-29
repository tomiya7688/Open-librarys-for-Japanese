# クラシック音楽の楽譜の配布元（external）

保護期間が満了したクラシック作品の楽譜を探すための配布元をまとめます。データ本体はこのリポジトリにコピーしません。

## 一覧

| 配布元 | 形式 | 特徴 | 利用条件 |
| --- | --- | --- | --- |
| [IMSLP（International Music Score Library Project）](https://imslp.org/) | PDF・ほか | 楽譜の蔵書が大規模。版ごとに権利が異なる | 版・国ごとに表示が違うため、個別に確認する |
| [Mutopia Project](https://www.mutopiaproject.org/) | LilyPond ソース・PDF・MIDI | ソースが公開されており、組版と演奏データを再生成しやすい | 作品ページの表示（Public Domain など）を確認する |
| [KernScores](https://kern.ccarh.org/) | Humdrum（**kern）など | 研究向けの記号データ。解析や変換に向く | サイトの表示を確認する |

## 取り込みの前に確認すること

1. 作曲者の没年を確認し、没後70年を過ぎているかを見る（日本の保護期間の目安です）。
2. 楽譜の**版**に権利が残っていないかを見る。古い作曲でも、現代の校訂者・出版社の版は別扱いです。
3. 既存の**録音**は使わない。録音はPDでも、権利が残る場合があります。
4. 取り込む場合は、取得元・ライセンスの根拠・sha256 を [`Common/original/classical_music/manifest.json`](../../original/classical_music/manifest.json) に記録する。

## このリポジトリでの方針

- 配布元の楽譜を使える作品は、[演奏データ](../../original/classical_music/README.md) として作り直して置きます。
- 楽譜がない・使えない作品は、配布元の記録を残したうえで作業対象から外します。

> 各楽譜の著作権・利用条件は、それぞれの配布元に従います。このページは案内であり、利用許諾を与えるものではありません。
