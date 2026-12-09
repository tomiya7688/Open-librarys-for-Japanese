"""楽譜（MuseScore の .mscx）または MIDI を、音源（SoundFont）で WAV に変換するツール。

使い方: python3 tools/score_to_audio.py 入力.mscx -o 出力.wav
  - .mscx は tools/mscx_to_midi.py で MIDI にしてから音にする。
  - .mid はそのまま音にする。
  - 音源は fluidsynth（General MIDI の SoundFont）を使う。既定の SoundFont は --soundfont で変えられる。

注意:
  - 出力は WAV（44.1kHz）。音源の SoundFont のライセンスは、音声を配布する前に確かめること。
"""

import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

import mscx_to_midi

DEFAULT_SOUNDFONT = Path("/usr/share/sounds/sf2/FluidR3_GM.sf2")
SAMPLE_RATE = 44100
RENDER_TIMEOUT_SECONDS = 300


# {"責務":{"to_midi":"入力が楽譜なら MIDI に変換し、MIDI ならそのパスを返す"},
#  "処理":["拡張子で入力の種類を決める","楽譜（.mscx）は作業フォルダに MIDI を作る","MIDI はそのパスを返す"],
#  "引数":{"source":"入力の .mscx または .mid のパス","work_dir":"変換した MIDI を置く作業フォルダ"},
#  "戻り値":{"midi":"音にする MIDI のパス"},
#  "エラー":{"ValueError":"未対応の拡張子","FileNotFoundError":"入力が無い"},
#  "副作用":{"work_dir":"楽譜から変換した MIDI を作る"}}
def to_midi(source, work_dir):
    source = Path(source)
    if not source.exists():
        raise FileNotFoundError(f"入力が見つかりません: {source}")
    suffix = source.suffix.lower()
    if suffix == ".mid":
        return source
    if suffix == ".mscx":
        return mscx_to_midi.mscx_to_midi(source, work_dir / f"{source.stem}.mid")
    raise ValueError(f"未対応の拡張子です（.mscx か .mid）: {source.suffix}")


# {"責務":{"render_wav":"MIDI を SoundFont の音源で WAV にする"},
#  "処理":["fluidsynth の存在を確認する","音源と MIDI を読み、WAV に書き出す"],
#  "引数":{"midi":"MIDI のパス","wav":"出力する WAV のパス","soundfont":"SoundFont（.sf2）のパス"},
#  "戻り値":{"wav":"出力した WAV のパス"},
#  "エラー":{"RuntimeError":"fluidsynth が無い、または変換に失敗した","FileNotFoundError":"SoundFont が無い"},
#  "副作用":{"wav":"WAV ファイルを作成する"}}
def render_wav(midi, wav, soundfont):
    if shutil.which("fluidsynth") is None:
        raise RuntimeError("fluidsynth が見つかりません")
    if not Path(soundfont).exists():
        raise FileNotFoundError(f"SoundFont が見つかりません: {soundfont}")
    # -ni: 対話しない / -F: 出力ファイル（WAV）を指定する
    cmd = ["fluidsynth", "-ni", "-r", str(SAMPLE_RATE), "-T", "wav", "-F", str(wav), str(soundfont), str(midi)]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=False, timeout=RENDER_TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired as error:
        raise RuntimeError(f"WAV の変換が {RENDER_TIMEOUT_SECONDS} 秒を超えました") from error
    if result.returncode != 0 or not Path(wav).exists():
        raise RuntimeError(f"WAV の変換に失敗: {result.stderr[-500:]}")
    return Path(wav)


# {"責務":{"main":"楽譜または MIDI を WAV にする（コマンドラインの入口）"},
#  "処理":["引数を読む","入力を MIDI にする（楽譜の場合）","MIDI を音源で WAV にする"],
#  "引数":{"argv":"コマンドラインの引数（省略時は実際の引数）"},
#  "戻り値":{"code":"終了コード（0 は成功）"},
#  "エラー":{"RuntimeError":"音源の変換に失敗した"}}
def main(argv=None):
    parser = argparse.ArgumentParser(description="楽譜（.mscx）または MIDI を WAV に変換する")
    parser.add_argument("source", help="入力の .mscx または .mid")
    parser.add_argument("-o", "--output", help="出力する WAV のパス（省略時は入力名の .wav）")
    parser.add_argument("--soundfont", default=str(DEFAULT_SOUNDFONT), help="SoundFont（.sf2）のパス")
    args = parser.parse_args(argv)
    source = Path(args.source)
    output = Path(args.output) if args.output else source.with_suffix(".wav")
    with tempfile.TemporaryDirectory() as work:
        midi = to_midi(source, Path(work))
        render_wav(midi, output, args.soundfont)
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
