"""mscx_to_midi.py の単体テスト。

実行: python3 -m unittest discover -s tools/tests -p "test_*.py"
  小さな合成の譜面（XML の文字列）で、音価・連符・タイ・反復・かっこ・tick を確かめる。
"""

import sys
import unittest
import unittest.mock
from pathlib import Path

import defusedxml.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import mscx_to_midi as m  # noqa: E402


# {"責務":{"staff_of":"テスト用の段の XML 文字列から、Staff 要素を作る"},
#  "処理":["文字列を XML として読む"],
#  "引数":{"body":"Staff の中身の XML 文字列"},
#  "戻り値":{"staff":"Staff 要素"}}
def staff_of(body):
    return ET.fromstring(f"<Staff>{body}</Staff>")


# {"責務":{"chord":"テスト用の音符（Chord）の XML を作る"},
#  "処理":["音価と高さを入れた Chord 文字列を返す"],
#  "引数":{"kind":"音価の名前","pitch":"MIDI の高さ"},
#  "戻り値":{"xml":"Chord の XML 文字列"}}
def chord(kind, pitch):
    return f"<Chord><durationType>{kind}</durationType><Note><pitch>{pitch}</pitch></Note></Chord>"


# {"責務":{"DurationTests":"音価・付点・duration 要素の長さを確かめる単体テスト"}}
class DurationTests(unittest.TestCase):
    # {"責務":{"test_dotted":"付点の音価が、元の長さに付点分を足した長さになることを確かめる"}}
    def test_dotted(self):
        element = ET.fromstring("<Chord><durationType>quarter</durationType><dots>1</dots></Chord>")
        self.assertEqual(m.duration_of(element, {}), 3 * m.Fraction(1, 8))

    # {"責務":{"test_actual_duration_wins":"duration 要素（実際の長さ）が音価より優先されることを確かめる"}}
    def test_actual_duration_wins(self):
        element = ET.fromstring("<Chord><durationType>half</durationType><duration>3/8</duration></Chord>")
        self.assertEqual(m.duration_of(element, {}), m.Fraction(3, 8))


# {"責務":{"TieAndTupletTests":"タイ・連符の音価と時刻を確かめる単体テスト"}}
class TieAndTupletTests(unittest.TestCase):
    # {"責務":{"test_tie_merges_and_next_note_kept":"タイで続く音は1つにまとまり、タイの後の同じ高さの音は消えないことを確かめる"}}
    def test_tie_merges_and_next_note_kept(self):
        body = (
            '<Measure><voice>'
            '<Chord><durationType>half</durationType><Note><pitch>60</pitch>'
            '<Spanner type="Tie"><next><location><fractions>0</fractions></location></next></Spanner></Note></Chord>'
            '<Chord><durationType>quarter</durationType><Note><pitch>60</pitch>'
            '<Spanner type="Tie"><prev><location><fractions>0</fractions></location></prev></Spanner></Note></Chord>'
            '<Chord><durationType>eighth</durationType><Note><pitch>60</pitch></Note></Chord>'
            '<Rest><durationType>eighth</durationType></Rest>'
            '</voice></Measure>'
        )
        notes = m.read_staff_notes(staff_of(body), ([0], False))
        self.assertEqual(notes, [[0, 1440, 60], [1440, 240, 60]])

    # {"責務":{"test_tuplet_ratio_until_end":"Tuplet から endTuplet までの音符に、連符の比が掛かることを確かめる"}}
    def test_tuplet_ratio_until_end(self):
        body = (
            '<Measure><voice>'
            '<Tuplet id="1"><normalNotes>2</normalNotes><actualNotes>3</actualNotes></Tuplet>'
            + chord("eighth", 60) + chord("eighth", 62) + chord("eighth", 64) +
            '<endTuplet/>'
            '</voice></Measure>'
        )
        notes = m.read_staff_notes(staff_of(body), ([0], False))
        # 八分音符3つの連符は、合計で四分音符1つ分（480 ticks）
        self.assertEqual([n[1] for n in notes], [160, 160, 160])
        self.assertEqual(notes[-1][0] + notes[-1][1], 480)

    # {"責務":{"test_nested_tuplet_keeps_outer_ratio":"内側の連符を閉じた後も、外側の連符の比が残ることを確かめる"}}
    def test_nested_tuplet_keeps_outer_ratio(self):
        # 外側 2:3 の中に、内側 2:3 の八分音符3つと、外側だけの八分音符1つがある
        inner = "".join(
            f'<Chord><Tuplet>2</Tuplet><durationType>eighth</durationType><Note><pitch>{p}</pitch></Note></Chord>'
            for p in (60, 62, 64)
        )
        body = (
            '<Measure><voice>'
            '<Tuplet id="1"><normalNotes>2</normalNotes><actualNotes>3</actualNotes></Tuplet>'
            '<Tuplet id="2"><normalNotes>2</normalNotes><actualNotes>3</actualNotes></Tuplet>'
            + inner +
            '<endTuplet/>'
            + chord("eighth", 66) +
            '<endTuplet/>'
            '</voice></Measure>'
        )
        notes = m.read_staff_notes(staff_of(body), ([0], False))
        # 内側の3つは、合わせて 1/6 全音符（320 ticks）。次の音は 320 から始まる
        # 外側だけの八分音符は 1/8 × 2/3 = 1/12 全音符（160 ticks）。合計は 480 ticks（四分音符1つ分）
        self.assertEqual(notes[-1], [320, 160, 66])
        self.assertEqual(notes[-1][0] + notes[-1][1], 480)


# {"責務":{"RepeatTests":"反復・かっこ・tick の扱いを確かめる単体テスト"}}
class RepeatTests(unittest.TestCase):
    # {"責務":{"test_repeat_order":"endRepeat（回数2）で、開始から2回演奏されることを確かめる"}}
    def test_repeat_order(self):
        body = (
            '<Measure><startRepeat/><voice>' + chord("whole", 60) + '</voice></Measure>'
            '<Measure><endRepeat>2</endRepeat><voice>' + chord("whole", 62) + '</voice></Measure>'
            '<Measure><voice>' + chord("whole", 64) + '</voice></Measure>'
        )
        self.assertEqual(m.playback_order(staff_of(body)), [0, 1, 0, 1, 2])

    # {"責務":{"test_volta_order":"かっこ（1番・2番）が、対応する回だけ演奏されることを確かめる"}}
    def test_volta_order(self):
        # {"責務":{"volta":"かっこ（Volta）の記号の XML を作る"},"引数":{"number":"かっこの番号"},"戻り値":{"xml":"Volta の Spanner の XML 文字列"}}
        def volta(number):
            return (
                f'<Spanner type="Volta"><Volta><endings>{number}</endings></Volta>'
                '<next><location><measures>1</measures></location></next></Spanner>'
            )
        body = (
            '<Measure><voice>' + chord("whole", 60) + '</voice></Measure>'
            '<Measure><voice>' + volta(1) + chord("whole", 62) + '</voice><endRepeat>2</endRepeat></Measure>'
            '<Measure><voice>' + volta(2) + chord("whole", 64) + '</voice></Measure>'
            '<Measure><voice>' + chord("whole", 66) + '</voice></Measure>'
        )
        self.assertEqual(m.playback_order(staff_of(body)), [0, 1, 0, 2, 3])

    # {"責務":{"test_tick_used_only_without_repeat":"反復が無い譜面では tick で時刻を合わせ、反復があれば合わせないことを確かめる"}}
    def test_tick_used_only_without_repeat(self):
        plain = '<Measure><voice>' + chord("whole", 60) + '</voice></Measure>'
        self.assertEqual(m.build_plan([staff_of(plain)]), ([0], True))
        repeated = '<Measure><startRepeat/><voice>' + chord("whole", 60) + '</voice></Measure><Measure><endRepeat>2</endRepeat><voice>' + chord("whole", 62) + '</voice></Measure>'
        order, use_tick = m.build_plan([staff_of(repeated)])
        self.assertEqual(order, [0, 1, 0, 1])
        self.assertFalse(use_tick)

    # {"責務":{"test_nested_repeat_order":"入れ子の反復で、内側が先に閉じ、外側の回数で全体がくり返されることを確かめる"}}
    def test_nested_repeat_order(self):
        body = (
            '<Measure><startRepeat/><voice>' + chord("whole", 60) + '</voice></Measure>'
            '<Measure><startRepeat/><voice>' + chord("whole", 62) + '</voice></Measure>'
            '<Measure><voice>' + chord("whole", 64) + '</voice></Measure>'
            '<Measure><endRepeat>2</endRepeat><voice>' + chord("whole", 66) + '</voice></Measure>'
            '<Measure><voice>' + chord("whole", 68) + '</voice></Measure>'
            '<Measure><endRepeat>2</endRepeat><voice>' + chord("whole", 70) + '</voice></Measure>'
        )
        self.assertEqual(
            m.playback_order(staff_of(body)),
            [0, 1, 2, 3, 1, 2, 3, 4, 5, 0, 1, 2, 3, 1, 2, 3, 4, 5],
        )

    # {"責務":{"test_tick_ignored_when_order_changes":"演奏順が変わる譜面では tick を使わず、小節の長さで時刻を進めることを確かめる"}}
    def test_tick_ignored_when_order_changes(self):
        body = '<Measure><voice><tick>960</tick>' + chord("whole", 60) + '</voice></Measure>'
        self.assertEqual(m.read_staff_notes(staff_of(body), ([0], True)), [[960, 1920, 60]])
        self.assertEqual(m.read_staff_notes(staff_of(body), ([0], False)), [[0, 1920, 60]])

    # {"責務":{"test_repeat_cap_raises":"演奏する小節の上限を超えると ValueError になることを確かめる"}}
    def test_repeat_cap_raises(self):
        body = '<Measure><startRepeat/><voice>' + chord("whole", 60) + '</voice></Measure><Measure><endRepeat>1000</endRepeat><voice>' + chord("whole", 62) + '</voice></Measure>'
        with unittest.mock.patch.object(m, "MAX_PLAYED_MEASURES", 50):
            with self.assertRaises(ValueError):
                m.playback_order(staff_of(body))

    # {"責務":{"test_volta_without_repeat":"反復記号の無い譜面では、かっこを全部順に演奏することを確かめる"}}
    def test_volta_without_repeat(self):
        body = (
            '<Measure><voice><Spanner type="Volta"><Volta><endings>1</endings></Volta><next><location><measures>1</measures></location></next></Spanner>' + chord("whole", 60) + '</voice></Measure>'
            '<Measure><voice><Spanner type="Volta"><Volta><endings>2</endings></Volta><next><location><measures>1</measures></location></next></Spanner>' + chord("whole", 62) + '</voice></Measure>'
        )
        self.assertEqual(m.playback_order(staff_of(body)), [0, 1])

    # {"責務":{"test_empty_staves":"段が無い譜面は、空の演奏順と tick 利用の組を返すことを確かめる"}}
    def test_empty_staves(self):
        self.assertEqual(m.build_plan([]), ([], True))

    # {"責務":{"test_repeat_without_start_goes_to_top":"開始の無い反復記号は曲の先頭へ戻り、回数を使い切ると止まることを確かめる"}}
    def test_repeat_without_start_goes_to_top(self):
        body = (
            '<Measure><voice>' + chord("whole", 60) + '</voice></Measure>'
            '<Measure><endRepeat>2</endRepeat><voice>' + chord("whole", 62) + '</voice></Measure>'
            '<Measure><voice>' + chord("whole", 64) + '</voice></Measure>'
            '<Measure><endRepeat>2</endRepeat><voice>' + chord("whole", 66) + '</voice></Measure>'
        )
        self.assertEqual(m.playback_order(staff_of(body)), [0, 1, 0, 1, 2, 3, 0, 1, 0, 1, 2, 3])

    # {"責務":{"test_track_splits_voices":"小節の直下の音符が track の番号で声部に分かれ、同じ声部の時刻は小節の先頭から進むことを確かめる"}}
    def test_track_splits_voices(self):
        body = (
            '<Measure>'
            '<Chord><durationType>half</durationType><Note><pitch>60</pitch></Note></Chord>'
            '<tick>960</tick>'
            '<Chord><track>5</track><durationType>half</durationType><Note><pitch>48</pitch></Note></Chord>'
            '</Measure>'
        )
        measure = staff_of(body).find("Measure")
        voices = m.measure_voices(measure)
        self.assertEqual(len(voices), 2)
        self.assertEqual([c.tag for c in voices[0]], ["Chord"])
        self.assertEqual([c.tag for c in voices[1]], ["tick", "Chord"])
        # 第2声部は小節の先頭から始まる（tick は、その音符の位置を指定する）
        plan = ([0], True)
        notes = m.read_staff_notes(staff_of(body), plan)
        self.assertEqual(sorted(notes), sorted([[0, 960, 60], [960, 960, 48]]))


if __name__ == "__main__":
    unittest.main()
