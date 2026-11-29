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
| bwv846_prelude1 | 平均律クラヴィーア曲集 第1巻 第1番 ハ長調 前奏曲（BWV 846） | Johann Sebastian Bach（没 1750） | MIDI | Mutopia Project の LilyPond 原典 |
| woo59_fur_elise | エリーゼのために（Für Elise）（WoO 59） | Ludwig van Beethoven（没 1827） | MIDI | Mutopia Project の LilyPond 原典 |
| bartokb_rom_folk_dance_1_bartok | Romanian Folk Dance No.2 | Bela Bartok（没 1945） | MIDI | Mutopia Project の LilyPond 原典 |
| behrf_in_may_piano | In May | Franz Behr（没 1898） | MIDI | Mutopia Project の LilyPond 原典 |
| ecclesh_sonata | Sonata | Henri Eccles（没 1742） | MIDI | Mutopia Project の LilyPond 原典 |
| ellorj_diadem | Diadem | J. Ellor（没 1899） | MIDI | Mutopia Project の LilyPond 原典 |
| galileiv_saltarello | Saltarello | Vincenzo Galilei（没 1591） | MIDI | Mutopia Project の LilyPond 原典 |
| lottia_crucifixus_a_10_voce | Crucifixus a 10 voce | Antonio Lotti（没 1740） | MIDI | Mutopia Project の LilyPond 原典 |
| milanl_milan_pavan2 | Pavan 2 | Luis Milan（没 1561） | MIDI | Mutopia Project の LilyPond 原典 |
| muellerae_muller_siciliano | Siciliano | August Eberhardt Müller（没 1817） | MIDI | Mutopia Project の LilyPond 原典 |
| muffatg_gmt1 | Toccata prima | Georg Muffat（没 1704） | MIDI | Mutopia Project の LilyPond 原典 |
| pleyelij_pleyel_menuett | Menuett | Ignaz Joseph Pleyel（没 1831） | MIDI | Mutopia Project の LilyPond 原典 |
| rougetdelislecj_marseillaise1792 | Chant de guerre pour l'Armée du Rhin | Claude Joseph Rouget de Lisle（没 1836） | MIDI | Mutopia Project の LilyPond 原典 |
| smallwoodw_the_harebell | The Harebell | William Smallwood（没 1897） | MIDI | Mutopia Project の LilyPond 原典 |
| speerd_sonata_speer | Sonata in a for 2 cornets and 3 sackbuts and basso continuo | Daniel Speer（没 1707） | MIDI | Mutopia Project の LilyPond 原典 |
| sullivana_constance_28_2 | I've found a Friend | Sir Arthur Sullivan（没 1900） | MIDI | Mutopia Project の LilyPond 原典 |
| vaccain_lessoni | Lesson I | Nicola Vaccai（没 1848） | MIDI | Mutopia Project の LilyPond 原典 |
| abtf_vocalise1 | Vocalise № 1 | Franz Abt（没 1885） | MIDI | Mutopia Project の LilyPond 原典 |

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
