# クラシック音楽の演奏データ

## 目的

保護期間が満了したクラシック作品について、Mutopia Project の LilyPond 原典から演奏データ（MIDI）を自動で作り、`Common/original/classical_music/` に置く流れを定めます。

## 状態

- 状態: 運用中（収録 289 件: Mutopia 136 件（PD・CC-BY）と OpenScore Lieder 153 件（CC0）。全件採点済み。発見・生成を繰り返して増やす段階）
- 最終確認日: 2026-12-05

## 対象と範囲

- 対象: 作曲者の没年が 1955 年以前で、原典の権利表記が次のいずれかの作品です。
  - **PD**：「Public Domain」と書かれたもの。
  - **CC-BY**：Creative Commons Attribution のみのもの。SA（継承）・NC（非営利）・ND（改変禁止）の制限があるものは除外します。
- 対象外: 既存の録音、表現記号（強弱・ペダル等）の付与、MusicXML への変換です。
- 帰属表示: CC-BY の作品には出典の表示が必要です。`tools/build_classical_music.py --attribution` が manifest から [ATTRIBUTION.md](../../Common/original/classical_music/ATTRIBUTION.md) を生成します。

## 全体の流れ

0. 入力源は2つあります。
   - Mutopia（LilyPond 原典。PD・CC-BY）：`--discover N` で探し、LilyPond で MIDI にする。
   - OpenScore Lieder（MuseScore 形式の楽譜。CC0）：`--openscore N` で探し、`tools/mscx_to_midi.py` で MIDI にする。作曲者の没年が 1955 年以前のものだけを採ります。
1. `tools/build_classical_music.py --discover N` が Mutopia から候補を探し、manifest に追加する（1回の上限は 60 件）。
2. 候補は、実績のある作曲者 → 未試行の作曲者 → 失敗のみの作曲者の順に調べる。同じ階層では作品数の少ない作曲者を先にする。
3. `tools/build_classical_music.py` が原典を取得し、sha256 を検査する。
4. 原典を一時コピーし、`convert-ly` で古い記法を現在の記法へ変換する。
5. LilyPond で MIDI を生成し、`Common/original/classical_music/<作品ID>/` に置く。
6. 生成できた作品は manifest に残し、一覧 README を作り直す。できなかった作品は `failed` に理由と原典 URL を残す。
7. `tools/score_classical_music.py` が MIDI を fluidsynth で音声化し（先頭60秒）、Meta の Audiobox Aesthetics で採点する。CE・CU・PC・PQ の4軸を `aesthetics` に記録し、CE・CU・PQ の平均を `aesthetics_mean` として並べ替えに使う。

## 設計の判断

- 成果物は MIDI にします。LilyPond は MusicXML を直接出力できず、MIDI からの変換では記譜が崩れるためです。
- 原典は sha256 で固定し、一致しない場合は生成を止めます。変換は検査済みの原典を複製した派生ファイルに対して行います。
- 古い記法は、LilyPond 公式の `convert-ly` で直します。独自の書き換えは行いません。
- 生成に失敗した原典は、印刷用のブロックを段階的に除いて再試行します。1段目は `\paper` と `\layout`、2段目は `\header` も除きます。これらは楽譜の印刷の体裁で、MIDI の生成には不要なためです（`--retry-failed`）。MWfan は2段目で生成できました。
- 失敗した作品は `failed` に残し、次回の発見で再取得しません。原典の URL を残すので、後から再試行できます。
- 録音は使いません。権利が残るためです。
- CC-BY の作品は、SA・NC・ND の制限がないものだけを採ります。派生と再配布の条件を、リポジトリ側の制限と揃えるためです。
- 帰属表示は、手で書かずに manifest から生成します。作品を増やしても表示の漏れが起きないようにするためです。
- 一覧 README の表も、`--readme` で manifest から生成します。手作業の書き換えによる食い違いを防ぐためです。
- `\score` が複数ある原典は、\score ごとに番号付きの MIDI（`<作品ID>-2.mid`・`<作品ID>-2-1.mid` など）ができます。番号を数の並びとして比べ、原典の \score の順（楽章の順）に連結して1つの MIDI にします（`merge_midi`）。連結の前後で、テンポ指定の順と音数の合計が原典と一致することを確認しています。
- 生成できなかった作品は作品一覧（works）に残さず、失敗記録（failed）だけに置きます。`--retry-failed` で一覧へ戻した作品が、失敗後に重複しないようにするためです。
- MuseScore 4 の経路は使いません。MuseScore 4 の配布元はダウンロードの前に確認画面（bot 対策）を返し、ネットワークの許可を広げても解消しないためです。代わりに、OpenScore の .mscx（XML）を直接読む独自の変換（`tools/mscx_to_midi.py`）を使います。MuseScore 3 は 3.6 以降の形式を読めないため、これも使えません。
- 独自の変換の要点は次のとおりです。
  - 第1声部は `<voice>` で包まれず、小節の直下に置かれます。第2声部以降だけが `<voice>` で包まれるため、両方を読みます（これを読み落とすと、音符が丸ごと欠けます）。
  - 連符は `Tuplet` から `endTuplet` までの間、比（normal/actual）を音価に掛けます。
  - 装飾音符（grace）は拍を持たないので、時刻を進めず MIDI にも入れません。
  - タイでつながる音は1つの音にまとめます。
  - 段（Staff）ごとに1トラックにし、テンポ指定（Tempo）は先頭のトラックに置きます。
  - 音量は一定（既定の強さ 80）です。表現記号（強弱・アーティキュレーション）は入れません。
- OpenScore の作品は、原典（.mscx）の sha256 を manifest に記録します。変換は、検査済みの原典から行います。

## 評価の方針

- 良し悪しの判定には、音声評価モデルの推定を使います。モデルは音声の特徴から採点するもので、楽曲の良し悪しを保証しません。
- 採点は汎用の General MIDI 音源で行い、先頭60秒だけを対象にします。曲の後半は評価に入りません。
- 上位と下位の差は小さい（約6.4〜8.0）ため、並べ替えの根拠としては弱いです。
- 音声の全長を一度に推論するとメモリ不足になったため、切り詰めと1件ずつの推論にしました。

## 既知の制約

- 体裁を除いても生成できない原典は、`failed` に残します（現在 3 件）。内訳は次のとおりです。
  - Minuit：楽譜の本体（音符の部分）に Guile のエラーがあり、体裁の除去では直らない。
  - Bmh：`\setTextCresc` が未定義（本体の記述）。`convert-ly` も失敗する。
  - Veni Creator：歌詞の `\ae` が未定義で、`\new` の構文も誤っている（本体の記述）。
- 独自の変換の制約（`tools/mscx_to_midi.py`）は次のとおりです。
  - 反復記号（くり返し・かっこ・ダ・カーポ等）は展開しません。原譜の1回分だけになります。
  - 歌詞・装飾（アーティキュレーション）・装飾音符は MIDI に入れません。
  - 小節の音価の合計が拍子と合わない小節があります（全譜のうち約 615 小節の声部、29 ファイル。原譜の書き方によるもの）。その小節は原譜どおりの音価を使い、次の小節の開始時刻は拍子から決めます。そのため、ずれは超過した小節の中に限られ、後の小節へは累積しません。
  - 声部の音価の合計が小節より短い小節（約 755 件）は、末尾の休符が省かれているためとみなし、そのまま扱います。
  - 音量・表現（強弱の変化、ペダル）は入りません。
- Mutopia の「Public Domain」は組版者の表示です。近代の編曲には別の権利が残る可能性があります。

## 未解決事項

- 表現記号（強弱・アーティキュレーション・ペダル）の付け方を決めていません。
- リポジトリ全体の利用条件（LICENSE）を定めていません。CC-BY の派生物の扱いは、その決定に従います。
- 未定義変数の失敗を救う方法（原典ごとのレイアウト補完）を決めていません。

## 関連文書

- [全体の目次](../README.md)
- [Common/original（演奏データ）](../../Common/original/classical_music/README.md)
- [Common/external（楽譜の配布元）](../../Common/external/classical_music/README.md)
