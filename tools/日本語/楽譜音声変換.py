"""楽譜または MIDI を音源で WAV（音声）にするツールの日本語名ラッパー。

対応する英語モジュール: tools/score_to_audio.py
英語名の公開関数に、日本語名の別名を付けるだけです。動作は英語名の関数と同じで、変更していません。
英語名との対応（英語名 → 日本語名）:
- to_midi → MIDIを用意する
- render_wav → WAVに書き出す
- main → 実行

使い方: from 日本語 import 楽譜音声変換 として、楽譜音声変換.<日本語名>(...) の形で呼ぶ。
"""

from score_to_audio import (
    to_midi,
    render_wav,
    main,
)


# {"責務":{"MIDIを用意する":"入力が楽譜なら MIDI に変換し、MIDI ならそのパスを返す"},
#  "処理":["拡張子で入力の種類を決める","楽譜（.mscx）は作業フォルダに MIDI を作る","MIDI はそのパスを返す"],
#  "引数":{"source":"入力の .mscx または .mid のパス","work_dir":"変換した MIDI を置く作業フォルダ"},
#  "戻り値":{"midi":"音にする MIDI のパス"},
#  "エラー":{"ValueError":"未対応の拡張子","FileNotFoundError":"入力が無い"},
#  "副作用":{"work_dir":"楽譜から変換した MIDI を作る"}}
MIDIを用意する = to_midi


# {"責務":{"WAVに書き出す":"MIDI を SoundFont の音源で WAV にする"},
#  "処理":["fluidsynth の存在を確認する","音源と MIDI を読み、WAV に書き出す"],
#  "引数":{"midi":"MIDI のパス","wav":"出力する WAV のパス","soundfont":"SoundFont（.sf2）のパス"},
#  "戻り値":{"wav":"出力した WAV のパス"},
#  "エラー":{"RuntimeError":"fluidsynth が無い、または変換に失敗した","FileNotFoundError":"SoundFont が無い"},
#  "副作用":{"wav":"WAV ファイルを作成する"}}
WAVに書き出す = render_wav


# {"責務":{"実行":"楽譜または MIDI を WAV にする（コマンドラインの入口）"},
#  "処理":["引数を読む","入力を MIDI にする（楽譜の場合）","MIDI を音源で WAV にする"],
#  "引数":{"argv":"コマンドラインの引数（省略時は実際の引数）"},
#  "戻り値":{"code":"終了コード（0 は成功）"},
#  "エラー":{"RuntimeError":"音源の変換に失敗した"}}
実行 = main
