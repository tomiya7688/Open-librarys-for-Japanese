"""midi_to_score.py の単体テスト。

実行: python3 -m unittest discover -s tools/tests -p "test_*.py"
  小さな MIDI を作り、できた MusicXML の音価・小節・タイを確かめる。
"""

import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

import mido

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import midi_to_score as m  # noqa: E402


# {"責務":{"make_midi":"テスト用の MIDI を作る（音の開始・長さ・高さの組から）"},
#  "処理":["音ごとに note_on と note_off を時刻つきで書き込む","ファイルに保存する"],
#  "引数":{"path":"保存先","notes":"(開始 tick, 長さ tick, 高さ) の配列","ticks_per_beat":"1拍の tick 数"},
#  "戻り値":{"path":"保存したパス"}}
def make_midi(path, notes, ticks_per_beat=480):
    midi = mido.MidiFile(type=0, ticks_per_beat=ticks_per_beat)
    track = mido.MidiTrack()
    midi.tracks.append(track)
    events = []
    for start, length, pitch in notes:
        events.append((start, 1, pitch))
        events.append((start + length, 0, pitch))
    now = 0
    for tick, kind, pitch in sorted(events):
        delta = tick - now
        now = tick
        if kind:
            track.append(mido.Message("note_on", note=pitch, velocity=80, time=delta))
        else:
            track.append(mido.Message("note_off", note=pitch, velocity=0, time=delta))
    midi.save(str(path))
    return path


# {"責務":{"convert":"MIDI を MusicXML にして、その XML の木を返す"},
#  "処理":["一時フォルダに MIDI と MusicXML を書く","MusicXML を読み、要素の木を返す"],
#  "引数":{"notes":"(開始 tick, 長さ tick, 高さ) の配列","beats":"拍子の分子"},
#  "戻り値":{"root":"score-partwise の要素"}}
def convert(notes, beats=4):
    with tempfile.TemporaryDirectory() as work:
        midi = make_midi(Path(work) / "a.mid", notes)
        out = m.midi_to_musicxml(midi, Path(work) / "a.musicxml", beats=beats, beat_type=4)
        return ET.parse(out).getroot()


# {"責務":{"QuantizeTests":"MIDI の音符を16分音符の格子に丸め、小節が埋まることを確かめる"}}
class QuantizeTests(unittest.TestCase):
    # {"責務":{"test_sequential_quarters":"4分音符が続く音は、4分音符の列になることを確かめる"}}
    def test_sequential_quarters(self):
        root = convert([(0, 480, 60), (480, 480, 62), (960, 480, 64), (1440, 480, 65)])
        types = [n.findtext("type") for n in root.iter("note")]
        self.assertEqual(types, ["quarter"] * 4)

    # {"責務":{"test_bar_is_filled":"各小節の長さが、拍子どおり（4/4 なら 16 単位）になることを確かめる"}}
    def test_bar_is_filled(self):
        root = convert([(0, 480, 60), (480, 480, 62)])
        for measure in root.iter("measure"):
            total = sum(int(n.findtext("duration")) for n in measure.iter("note") if n.find("voice").text == "1")
            self.assertEqual(total, 16)


# {"責務":{"VoiceAndTieTests":"同時に鳴る音を別の声部に分け、小節をまたぐ音をタイでつなぐことを確かめる"}}
class VoiceAndTieTests(unittest.TestCase):
    # {"責務":{"test_simultaneous_notes_use_two_voices":"同時に鳴る2つの音が、別の声部に分かれることを確かめる"}}
    def test_simultaneous_notes_use_two_voices(self):
        root = convert([(0, 960, 60), (0, 960, 67)])
        voices = {n.find("voice").text for n in root.iter("note")}
        self.assertEqual(voices, {"1", "2"})

    # {"責務":{"test_note_across_barline_is_tied":"小節をまたぐ音が、タイでつながれることを確かめる"}}
    def test_note_across_barline_is_tied(self):
        # 4/4 の1小節（16単位）の終わり付近から、次の小節へまたがる音（全音符の長さ 1920 tick の半分 + 960）
        root = convert([(1440, 1440, 60)])
        tied = [n for n in root.iter("note") if n.find("tie") is not None]
        self.assertGreaterEqual(len(tied), 2)
        starts = [t for n in tied for t in n.findall("tie") if t.get("type") == "start"]
        stops = [t for n in tied for t in n.findall("tie") if t.get("type") == "stop"]
        self.assertEqual(len(starts), len(stops))
        self.assertGreater(len(starts), 0)


# {"責務":{"RoundingTests":"開始と終わりの別々の丸めと、声部の重なりの解消を確かめる"}}
class RoundingTests(unittest.TestCase):
    # {"責務":{"test_legato_notes_stay_in_one_voice":"前の音の終わりと次の音の始まりが同じ位置なら、同じ声部に入ることを確かめる"}}
    def test_legato_notes_stay_in_one_voice(self):
        # 1格子（120 tick）が 0.6 格子にずれた、つながる2音
        root = convert([(72, 96, 60), (168, 96, 62)])
        voices = {n.find("voice").text for n in root.iter("note")}
        self.assertEqual(voices, {"1"})

    # {"責務":{"test_tie_comes_before_voice":"タイは duration の後・voice の前に書かれることを確かめる（規格の順）"}}
    def test_tie_comes_before_voice(self):
        # 小節をまたぐ音（半音符の長さ）
        root = convert([(1440, 1440, 60)])
        for note in root.iter("note"):
            tags = [child.tag for child in note]
            if "tie" in tags:
                self.assertLess(tags.index("tie"), tags.index("voice"))
                self.assertLess(tags.index("duration"), tags.index("tie"))

    # {"責務":{"test_note_without_note_off_is_kept":"note_off の無い音が、トラックの終わりまで残ることを確かめる"}}
    def test_note_without_note_off_is_kept(self):
        with tempfile.TemporaryDirectory() as work:
            midi = mido.MidiFile(type=0, ticks_per_beat=480)
            track = mido.MidiTrack()
            midi.tracks.append(track)
            track.append(mido.Message("note_on", note=60, velocity=80, time=0))
            midi.save(str(Path(work) / "a.mid"))
            tracks = m.read_notes(mido.MidiFile(str(Path(work) / "a.mid")))
            self.assertEqual(len(tracks), 1)
            self.assertEqual(tracks[0][0][2], 60)

# {"責務":{"SpellingTests":"黒鍵の音を、井桁の記号（alter）つきの綴りで書くことを確かめる"}}
class SpellingTests(unittest.TestCase):
    # {"責務":{"test_black_key_uses_sharp":"黒鍵は嬰記号（シャープ）で書かれることを確かめる"}}
    def test_black_key_uses_sharp(self):
        root = convert([(0, 480, 61)])
        pitch = next(root.iter("pitch"))
        self.assertEqual(pitch.findtext("step"), "C")
        self.assertEqual(pitch.findtext("alter"), "1")


if __name__ == "__main__":
    unittest.main()
