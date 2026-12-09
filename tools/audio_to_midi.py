"""音源（WAV など）を MIDI に採譜するツール（採譜モデル: basic-pitch、Apache-2.0）。

使い方: python3 tools/audio_to_midi.py 入力.wav -o 出力.mid [--musicxml 出力.musicxml]
  - 採譜は tools/midi_to_score.py と組み合わせると、楽譜（MusicXML）まで作れる。
  - basic-pitch は別途インストールが必要: pip install basic-pitch（ONNX で動く）。

注意:
  - 採譜の精度は音源に強く依存する（独奏楽器ほど良い。オーケストラは難しい）。
  - 採譜結果は、段階1の音（既知の MIDI から作った音）で往復させて確かめること。
"""

import argparse
from pathlib import Path

import midi_to_score

ENGINE_NAME = "basic-pitch"


# {"責務":{"audio_to_midi":"音源を採譜し、MIDI ファイルに書き出す"},
#  "処理":["採譜モデルを読み、音源を解析する","推定された音の列を MIDI として書き出す"],
#  "引数":{"audio":"入力の音源（WAV など）のパス","midi":"出力する MIDI のパス"},
#  "戻り値":{"midi":"出力した MIDI のパス"},
#  "エラー":{"FileNotFoundError":"入力が無い","RuntimeError":"basic-pitch が入っていない"},
#  "副作用":{"midi":"MIDI ファイルを作成する"}}
def audio_to_midi(audio, midi):
    audio = Path(audio)
    if not audio.exists():
        raise FileNotFoundError(f"入力が見つかりません: {audio}")
    try:
        from basic_pitch.inference import predict
    except ImportError as error:
        raise RuntimeError("basic-pitch が入っていません（pip install basic-pitch）") from error
    # predict は（音の行列、PrettyMIDI、音の列）を返す。MIDI は PrettyMIDI をそのまま書き出す
    _, pretty_midi, _ = predict(audio)
    pretty_midi.write(str(midi))
    return Path(midi)


# {"責務":{"main":"音源を MIDI（と、指定があれば楽譜）にする（コマンドラインの入口）"},
#  "処理":["引数を読む","音源を MIDI に採譜する","楽譜の出力が指定されていれば、MIDI を MusicXML にする"],
#  "引数":{"argv":"コマンドラインの引数（省略時は実際の引数）"},
#  "戻り値":{"code":"終了コード（0 は成功）"}}
def main(argv=None):
    parser = argparse.ArgumentParser(description="音源を MIDI に採譜する（楽譜の出力も指定できる）")
    parser.add_argument("audio", help="入力の音源（WAV など）")
    parser.add_argument("-o", "--output", help="出力する MIDI（省略時は入力名の .mid）")
    parser.add_argument("--musicxml", help="続けて出力する楽譜（.musicxml）")
    args = parser.parse_args(argv)
    audio = Path(args.audio)
    midi_path = Path(args.output) if args.output else audio.with_suffix(".mid")
    audio_to_midi(audio, midi_path)
    print(midi_path)
    if args.musicxml:
        print(midi_to_score.midi_to_musicxml(midi_path, Path(args.musicxml)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
