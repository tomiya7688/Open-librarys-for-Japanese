# Classical music original（演奏データ）

保護期間が満了した作曲作品から、このリポジトリで作った**演奏データ（MIDI）**を置きます。

## 方針

- 対象は作曲者の没後70年を過ぎた作品だけです。境界付近の作曲者は除外します。
- 既存の録音は使いません。原典の楽譜から作り直した演奏データだけを置きます。
- 原典は `sha256` で固定し、一致しない場合はビルドを止めます。
- 作品ごとの取得元・ライセンスの根拠・生成日は [manifest.json](./manifest.json) に記録します。

## 一覧

| 作品ID | 作品 | 作曲者 | 形式 | 取得元 |
| --- | --- | --- | --- | --- |
| bwv846_prelude1 | 平均律クラヴィーア曲集 第1巻 第1番 ハ長調 前奏曲（BWV 846） | J.S.バッハ（没 1750） | MIDI | Mutopia Project の LilyPond 原典 |
| woo59_fur_elise | エリーゼのために（WoO 59） | L.v.ベートーヴェン（没 1827） | MIDI | Mutopia Project の LilyPond 原典 |

## 使い方

MIDI は標準のMIDIファイルです。Python の `mido` で読めます。

```python
import mido

midi = mido.MidiFile("Common/original/classical_music/bwv846_prelude1/bwv846_prelude1.mid")
notes = sum(1 for track in midi.tracks for msg in track if msg.type == "note_on" and msg.velocity > 0)
print(midi.length, notes)  # 約140秒、549音
```

## 再生成

LilyPond（`lilypond` コマンド）が必要です。

```bash
python3 tools/build_classical_music.py --check               # manifest の検査
python3 tools/build_classical_music.py --work bwv846_prelude1  # 作品を1件生成
```

## 注意

- 配布元の楽譜や録音を直接コピーしていません。作品の公開範囲は [manifest.json](./manifest.json) の `license` を確認してください。
- 表現記号（強弱・アーティキュレーション・ペダル）は付けていません。演奏の表情は今後の作業で扱います。
