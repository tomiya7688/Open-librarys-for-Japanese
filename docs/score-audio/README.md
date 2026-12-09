# 楽譜と音源の相互変換

## 目的

楽譜・MIDI・音源を、相互に変換する道具をそろえます。演奏データの作成と採点に使い、音源の認識（採譜）の検証にも使います。

## 要約

楽譜（.mscx）と MIDI から音源（WAV）を作る道具、MIDI から楽譜（MusicXML）を作る道具、音源から MIDI と楽譜を作る道具を、このリポジトリに置きます。音源 → 楽譜は、MIDI → 楽譜を土台にして作ります。

## 状態

- 文書の状態: 作成中
- 最終確認日: 2026-12-09
- 関連文書: [クラシック音楽の演奏データ](../classical-music/README.md)

## 適用範囲と対象外

- 適用範囲: 3つの段階（楽譜・MIDI → 音源、MIDI → 楽譜、音源 → 楽譜）の道具と、その検証。
- 対象外: 録音の音色の再現、和音・調・装飾・反復記号（D.C.・D.S.・Coda）の推定や展開、音源の配布。

## 段階

| 段階 | 入力 → 出力 | 道具 | 状態 |
| --- | --- | --- | --- |
| 1 | 楽譜（.mscx）・MIDI → 音源（WAV） | `tools/score_to_audio.py` | 実装済み |
| 2 | MIDI → 楽譜（MusicXML） | `tools/midi_to_score.py` | 実装済み |
| 3 | 音源 → MIDI（採譜モデル） → 楽譜 | `tools/audio_to_midi.py`（basic-pitch、Apache-2.0） | 実装済み |

## 楽譜 → 音源（段階1）

- 楽譜（.mscx）は `tools/mscx_to_midi.py` で MIDI にしてから、fluidsynth と SoundFont で WAV にします（44.1kHz）。
- MIDI の入力は、そのまま音にします。
- 既定の SoundFont は `/usr/share/sounds/sf2/FluidR3_GM.sf2` です。`--soundfont` で別の音源に変えられます。
- 使い方: `python3 tools/score_to_audio.py 入力.mscx -o 出力.wav`

### 注意

- 音源（SoundFont）のライセンスは、作った音声を配布する前に確かめます。音声そのものは、このリポジトリに保存しません。
- 採点（`tools/score_classical_music.py`）も、同じ変換（fluidsynth）を使っています。

## MIDI → 楽譜（段階2）

- MIDI の音符（開始・長さ・高さ）を、拍子と小節に当てはめて MusicXML に書き出します。
- 音の長さは、4分音符・8分音符などの基本の長さに丸めます（量子化）。開始と終わりは、それぞれ別に丸めます。
- 同時に鳴る音は、和音ではなく別の声部に分けます（和音の表記は未対応）。
- 拍子は既定で 4/4 とし、`--beats`・`--beat-type` で指定できます。MIDI 内の拍子情報は、まだ読みません。
- 調や装飾は推定しません。結果は、楽譜として読めるかの確認が必要です。
- 使い方: `python3 tools/midi_to_score.py 入力.mid -o 出力.musicxml`

## 音源 → 楽譜（段階3）

- 採譜には basic-pitch（Spotify、Apache-2.0）を使います。ONNX で動き、CPU でも動きます。
- 音源を採譜モデルで MIDI にしてから、段階2で楽譜にします。
- 使い方: `python3 tools/audio_to_midi.py 入力.wav -o 出力.mid --musicxml 出力.musicxml`
- basic-pitch の本体は、環境の Python の numpy の版と合わない場合があります。その時は `pip install --no-deps basic-pitch` で入れてから、必要な依存（onnxruntime・librosa・pretty_midi・mir_eval・resampy など）を個別に入れます。
- 採用するモデルは、ライセンスと動作環境（CPU で動くか）を確かめてから決めました。

### 検証の範囲

- 往復の確認（既知の MIDI → 音（段階1）→ 採譜）で、同じ高さの音が戻ることを確かめる試験があります。basic-pitch・fluidsynth・SoundFont が揃った環境でだけ動き、CI では実行していません。
- 採譜の精度は音源の種類に強く依存します（独奏楽器ほど良く、オーケストラは難しい）。精度は、段階1で作った音（既知の MIDI）を使って測ります。

## 既知の制約

- 段階1の音は、General MIDI の音源の音色です。録音の音色とは違います。
- 段階2は、和音・拍子の推定・調の推定をしていません。
- 段階3の精度は、音源ごとに確かめる必要があります。和音の表記・拍子の推定は、段階2と同じく未対応です。
