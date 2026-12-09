"""score_to_audio.py の単体テスト。

実行: python3 -m unittest discover -s tools/tests -p "test_*.py"
  fluidsynth と SoundFont が無い環境では、音を出す確認は飛ばす。
"""

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import score_to_audio as s  # noqa: E402

SOUNDFONT_AVAILABLE = shutil.which("fluidsynth") is not None and s.DEFAULT_SOUNDFONT.exists()


# {"責務":{"write_test_midi":"テスト用の短い MIDI（ド・ミ・ソ）を作る"},
#  "処理":["mido で4分音符3つの MIDI を書き出す"],
#  "引数":{"path":"出力する MIDI のパス"},
#  "戻り値":{"path":"書き出した MIDI のパス"}}
def write_test_midi(path):
    import mido
    midi = mido.MidiFile(type=0, ticks_per_beat=480)
    track = mido.MidiTrack()
    midi.tracks.append(track)
    for pitch in (60, 64, 67):
        track.append(mido.Message("note_on", note=pitch, velocity=80, time=0))
        track.append(mido.Message("note_off", note=pitch, velocity=0, time=480))
    midi.save(str(path))
    return path


# {"責務":{"ToMidiTests":"楽譜・MIDI から MIDI への変換（入力の判定と失敗時の例外）を確かめる"}}
class ToMidiTests(unittest.TestCase):
    # {"責務":{"test_midi_passes_through":"MIDI の入力は、そのパスのまま使われることを確かめる"}}
    def test_midi_passes_through(self):
        with tempfile.TemporaryDirectory() as work:
            midi = write_test_midi(Path(work) / "a.mid")
            self.assertEqual(s.to_midi(midi, Path(work)), midi)

    # {"責務":{"test_unknown_extension_raises":"未対応の拡張子は ValueError になることを確かめる"}}
    def test_unknown_extension_raises(self):
        with tempfile.TemporaryDirectory() as work:
            source = Path(work) / "a.wav"
            source.write_bytes(b"")
            with self.assertRaises(ValueError):
                s.to_midi(source, Path(work))

    # {"責務":{"test_missing_input_raises":"入力が無ければ FileNotFoundError になることを確かめる"}}
    def test_missing_input_raises(self):
        with tempfile.TemporaryDirectory() as work:
            with self.assertRaises(FileNotFoundError):
                s.to_midi(Path(work) / "none.mid", Path(work))


# {"責務":{"RenderTests":"fluidsynth で WAV を作る処理と、音源の指定を確かめる"}}
class RenderTests(unittest.TestCase):
    # {"責務":{"test_missing_soundfont_raises":"SoundFont が無ければ FileNotFoundError になることを確かめる"}}
    def test_missing_soundfont_raises(self):
        if shutil.which("fluidsynth") is None:
            self.skipTest("fluidsynth が無い")
        with tempfile.TemporaryDirectory() as work:
            midi = write_test_midi(Path(work) / "a.mid")
            with self.assertRaises(FileNotFoundError):
                s.render_wav(midi, Path(work) / "a.wav", Path(work) / "none.sf2")

    # {"責務":{"test_render_makes_wav":"MIDI を音源で WAV にできることを確かめる（音源がある環境だけ）"}}
    @unittest.skipUnless(SOUNDFONT_AVAILABLE, "fluidsynth か SoundFont が無い")
    def test_render_makes_wav(self):
        with tempfile.TemporaryDirectory() as work:
            midi = write_test_midi(Path(work) / "a.mid")
            wav = s.render_wav(midi, Path(work) / "a.wav", s.DEFAULT_SOUNDFONT)
            self.assertGreater(wav.stat().st_size, 1000)


if __name__ == "__main__":
    unittest.main()
