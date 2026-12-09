"""audio_to_midi.py の単体テスト。

実行: python3 -m unittest discover -s tools/tests -p "test_*.py"
  採譜の確認は、basic-pitch・fluidsynth・SoundFont が揃う環境だけで行う（無ければ飛ばす）。
"""

import importlib.util
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import audio_to_midi as a  # noqa: E402
import score_to_audio as s  # noqa: E402
from test_score_to_audio import write_test_midi  # noqa: E402

ROUND_TRIP_READY = (
    importlib.util.find_spec("basic_pitch") is not None
    and shutil.which("fluidsynth") is not None
    and s.DEFAULT_SOUNDFONT.exists()
)


# {"責務":{"AudioToMidiTests":"音源→MIDI（採譜）の入力チェックと、往復の採譜試験を行う"}}
class AudioToMidiTests(unittest.TestCase):
    # {"責務":{"test_missing_audio_raises":"入力の音源が無ければ FileNotFoundError になることを確かめる"}}
    def test_missing_audio_raises(self):
        with tempfile.TemporaryDirectory() as work:
            with self.assertRaises(FileNotFoundError):
                a.audio_to_midi(Path(work) / "none.wav", Path(work) / "out.mid")

    # {"責務":{"test_round_trip_pitches":"既知の MIDI を音にして採譜し直すと、同じ高さの音が含まれることを確かめる"}}
    @unittest.skipUnless(ROUND_TRIP_READY, "basic-pitch・fluidsynth・SoundFont のいずれかが無い")
    def test_round_trip_pitches(self):
        import pretty_midi
        with tempfile.TemporaryDirectory() as work:
            midi = write_test_midi(Path(work) / "a.mid")
            wav = s.render_wav(midi, Path(work) / "a.wav", s.DEFAULT_SOUNDFONT)
            out = a.audio_to_midi(wav, Path(work) / "back.mid")
            pitches = {note.pitch for note in pretty_midi.PrettyMIDI(str(out)).instruments[0].notes}
            self.assertTrue({60, 64, 67}.issubset(pitches), pitches)


if __name__ == "__main__":
    unittest.main()
