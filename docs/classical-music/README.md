# クラシック音楽の演奏データ

## 目的

保護期間が満了したクラシック作品について、Mutopia Project の LilyPond 原典から演奏データ（MIDI）を自動で作り、`Common/original/classical_music/` に置く流れを定めます。

## 状態

- 状態: 運用中（収録 54 件。発見・生成を繰り返して増やす段階）
- 最終確認日: 2026-11-29

## 対象と範囲

- 対象: 作曲者の没年が 1955 年以前で、原典のヘッダーに「Public Domain」と書かれた作品です。
- 対象外: 既存の録音、表現記号（強弱・ペダル等）の付与、MusicXML への変換です。

## 全体の流れ

1. `tools/build_classical_music.py --discover N` が Mutopia から候補を探し、manifest に追加する（1回の上限は 60 件）。
2. 候補は、実績のある作曲者 → 未試行の作曲者 → 失敗のみの作曲者の順に調べる。同じ階層では作品数の少ない作曲者を先にする。
3. `tools/build_classical_music.py` が原典を取得し、sha256 を検査する。
4. 原典を一時コピーし、`convert-ly` で古い記法を現在の記法へ変換する。
5. LilyPond で MIDI を生成し、`Common/original/classical_music/<作品ID>/` に置く。
6. 生成できた作品は manifest に残し、一覧 README を作り直す。できなかった作品は `failed` に理由と原典 URL を残す。

## 設計の判断

- 成果物は MIDI にします。LilyPond は MusicXML を直接出力できず、MIDI からの変換では記譜が崩れるためです。
- 原典は sha256 で固定し、一致しない場合は生成を止めます。変換は検査済みの原典を複製した派生ファイルに対して行います。
- 古い記法は、LilyPond 公式の `convert-ly` で直します。独自の書き換えは行いません。
- 失敗した作品は `failed` に残し、次回の発見で再取得しません。原典の URL を残すので、後から再試行できます。
- 録音は使いません。権利が残るためです。

## 既知の制約

- 原典の未定義変数（`staff-space` などのレイアウト設定）による失敗は、`convert-ly` では直りません。成功率は回によって約2割です。
- Mutopia の「Public Domain」は組版者の表示です。近代の編曲には別の権利が残る可能性があります。

## 未解決事項

- 表現記号（強弱・アーティキュレーション・ペダル）の付け方を決めていません。
- 未定義変数の失敗を救う方法（原典ごとのレイアウト補完）を決めていません。

## 関連文書

- [全体の目次](../README.md)
- [Common/original（演奏データ）](../../Common/original/classical_music/README.md)
- [Common/external（楽譜の配布元）](../../Common/external/classical_music/README.md)
