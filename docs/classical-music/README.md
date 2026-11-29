# クラシック音楽の演奏データ

## 目的

保護期間が満了したクラシック作品について、配布元の楽譜（原典）から演奏データ（MIDI）を作り、`Common/` に置く流れを定めます。

## 状態

- 状態: 作成中（パイロット1作品を生成済み）
- 最終確認日: 2026-11-29

## 対象と範囲

- 対象: 作曲者の没後70年を過ぎた作品です。境界付近の作曲者は除外します。
- 対象外: 既存の録音、表現記号（強弱・ペダル等）の付与、MusicXML への変換です。

## 全体の流れ

1. 配布元を [Common/external/classical_music](../../Common/external/classical_music/README.md) で選ぶ。
2. 作品を [manifest.json](../../Common/original/classical_music/manifest.json) に登録する（取得元 URL・sha256・ライセンスの根拠）。
3. `tools/build_classical_music.py` が原典を取得し、sha256 を検査し、LilyPond で MIDI を生成する。
4. 生成した MIDI を `Common/original/classical_music/<作品ID>/` に置き、一覧を更新する。

## 設計の判断

- 成果物は MIDI にします。LilyPond は MusicXML を直接出力できず、MIDI からの変換では記譜が崩れるためです。
- 原典は sha256 で固定し、一致しない場合は生成を止めます。
- 録音は使いません。権利が残るためです。

## 未解決事項

- 表現記号（強弱・アーティキュレーション・ペダル）の付け方を決めていません。
- 作品数を増やす順番と基準（有名度・楽譜の入手性）を決めていません。
- 日本の保護期間の判定（戦時加算を含む）は、作品ごとに確認が必要です。

## 関連文書

- [全体の目次](../README.md)
- [Common/original（演奏データ）](../../Common/original/classical_music/README.md)
- [Common/external（楽譜の配布元）](../../Common/external/classical_music/README.md)
