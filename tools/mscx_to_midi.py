"""MuseScore のファイル（.mscx、XML）を MIDI に変換するツール。

使い方: python3 tools/mscx_to_midi.py 入力.mscx 出力.mid
  MuseScore を使わずに、楽譜の XML を直接読んで MIDI を作ります。

流れ:
  1. 段（Staff）ごとに、小節・声部（voice）の順に音符と休符を読む。
  2. 音価（durationType・付点・連符）から、各音の長さを拍で求める。
  3. タイでつながる音は、1つの音にまとめる。
  4. テンポ指定（Tempo）を MIDI のテンポにする。
  5. 段ごとに1トラックの MIDI を書き出す。

注意:
  - 反復記号（くり返し・かっこ）は展開しない（既知の制約）。
  - 装飾音符・装飾（アーティキュレーション）・歌詞は MIDI に入れない。
"""

import sys

import defusedxml.ElementTree as ET
from fractions import Fraction
from pathlib import Path

TICKS_PER_BEAT = 480
# 音価の名前から、全音符を1とした長さ（分数）への対応
DURATION_FRACTIONS = {
    "long": Fraction(4),
    "breve": Fraction(2),
    "whole": Fraction(1),
    "half": Fraction(1, 2),
    "quarter": Fraction(1, 4),
    "eighth": Fraction(1, 8),
    "16th": Fraction(1, 16),
    "32nd": Fraction(1, 32),
    "64th": Fraction(1, 64),
    "128th": Fraction(1, 128),
}
DEFAULT_VELOCITY = 80


# {"責務":{"is_grace":"装飾音符（グレースノート）かどうかを判定する"},
#  "処理":["要素の子に grace で始まる要素（grace8・grace16 など）や、acciaccatura・appoggiatura があるか調べる"],
#  "引数":{"element":"Chord の要素"},
#  "戻り値":{"grace":"装飾音符なら True"},
#  "補足":["装飾音符は拍を持たないため、時刻を進めず MIDI にも入れない"]}
def is_grace(element):
    return any(
        child.tag.startswith("grace") or child.tag in ("acciaccatura", "appoggiatura")
        for child in element
    )


# {"責務":{"duration_of":"音符・休符の要素から、全音符を1とした長さを求める"},
#  "処理":["duration 要素（実際の長さ）があれば、それを使う（2音符トレモロの各和音など）","無ければ durationType の音価を読み、付点の数だけ長さを足す","音符に連符の id があればその比、無ければ現在の連符の比を掛ける"],
#  "引数":{"element":"Chord または Rest の要素","tuplets":"連符の id から比（Fraction）へのマップ","active":"現在の連符の比（Tuplet から endTuplet まで有効）"},
#  "戻り値":{"length":"全音符を1とした長さ（分数）"},
#  "エラー":{"ValueError":"未知の音価がある"},
#  "補足":["小節全体の休符（measure）は呼び出し側で小節の長さを使う","MuseScore は連符の内側の音符に id を書かないことがあるため、現在の連符の比も使う"]}
def duration_of(element, tuplets, active=Fraction(1)):
    kind = element.findtext("durationType", default="quarter")
    if kind == "measure":
        return None
    # 実際の長さ（duration）が書かれていれば、音価より優先する（2音符トレモロの各和音など）
    actual = element.findtext("duration")
    if actual:
        return Fraction(actual)
    if kind not in DURATION_FRACTIONS:
        raise ValueError(f"未知の音価: {kind}")
    length = DURATION_FRACTIONS[kind]
    # 付点は、前の長さの半分を順に足す（付点が2つなら 1 + 1/2 + 1/4 倍）
    dots = int(element.findtext("dots", default="0"))
    base = length
    for i in range(dots):
        length += base / (2 ** (i + 1))
    # 連符の中なら、normal/actual の比を掛ける（id があればそれ、無ければ現在の連符）
    tuplet_id = element.findtext("Tuplet")
    if tuplet_id is not None and tuplet_id in tuplets:
        length *= tuplets[tuplet_id]
    else:
        length *= active
    return length


# {"責務":{"measure_length":"小節の長さを全音符の分数で求める"},
#  "処理":["小節の len 属性があれば、その分数を使う","無ければ現在の拍子（sigN/sigD）を使う"],
#  "引数":{"measure":"小節の要素","time_sig":"現在の拍子（全音符の分数）"},
#  "戻り値":{"length":"小節の長さ（全音符の分数）"}}
def measure_length(measure, time_sig):
    text = measure.get("len")
    if text:
        return Fraction(text)
    return time_sig


# {"責務":{"measure_voices":"小節の中の全声部について、要素の一覧を返す"},
#  "処理":["第1声部は小節の直下の要素として置かれるため、それを1つ目の声部にする","第2声部以降は voice 要素で包まれているため、その中身を順に加える"],
#  "引数":{"measure":"小節の要素"},
#  "戻り値":{"voices":"声部ごとの要素の配列（第1声部が先頭）"},
#  "補足":["MuseScore は第1声部を voice で包まない。これを読み落とすと、音符が丸ごと欠ける"]}
def measure_voices(measure):
    # 第1声部: 小節の直下にある要素（voice 以外）
    first = [child for child in measure if child.tag != "voice"]
    # 第2声部以降: voice 要素の中身
    others = [list(voice) for voice in measure.findall("voice")]
    return [first] + others


# {"責務":{"measure_time_sig":"小節の中の拍子記号を先に読み、その小節の拍子を求める"},
#  "処理":["小節の全声部から TimeSig 要素を探す","見つかれば拍子を更新する","見つからなければ前の拍子をそのまま返す"],
#  "引数":{"measure":"小節の要素","time_sig":"前の小節までの拍子（全音符の分数）"},
#  "戻り値":{"time_sig":"この小節の拍子（全音符の分数）"},
#  "補足":["拍子記号は小節の先頭の声部に置かれるため、小節の長さを決める前に読む"]}
def measure_time_sig(measure, time_sig):
    for voice in measure_voices(measure):
        for element in voice:
            if element.tag == "TimeSig":
                time_sig = Fraction(int(element.findtext("sigN")), int(element.findtext("sigD")))
    return time_sig


# {"責務":{"read_score_tempo":"段の全小節から、テンポ指定を時刻つきで集める"},
#  "処理":["小節ごとに、声部の Tempo 要素を探す","小節の開始時刻に、その拍あたりの BPM を記録する"],
#  "引数":{"staves":"段の要素の配列"},
#  "戻り値":{"tempos":"(開始の tick, BPM) の配列（時刻順）"}}
def read_score_tempo(staves):
    found = {}
    for staff in staves:
        start = Fraction(0)
        time_sig = Fraction(1)
        for measure in staff.findall("Measure"):
            time_sig = measure_time_sig(measure, time_sig)
            for voice in measure_voices(measure):
                for element in voice:
                    if element.tag == "Tempo":
                        # MuseScore の tempo は拍（4分音符）あたりの秒数
                        bpm = float(element.findtext("tempo")) * 60
                        found[int(start * 4 * TICKS_PER_BEAT)] = round(bpm)
            start += measure_length(measure, time_sig)
    return sorted(found.items())


# {"責務":{"read_staff_notes":"1段の音符を、絶対時刻つきの音の一覧として読む"},
#  "処理":["小節ごとに声部を順に読み、各声部の時刻を進める","音符は (開始, 長さ, 高さ) にして記録する","タイでつながる音は前の音を延ばす"],
#  "引数":{"staff":"段の要素"},
#  "戻り値":{"notes":"(開始の tick, 長さの tick, 高さ) の配列"},
#  "エラー":{"ValueError":"未知の音価がある"},
#  "補足":["連符の比は Tuplet 要素（normalNotes / actualNotes）から求める"]}
def read_staff_notes(staff):
    notes = []
    open_ties = {}
    start = Fraction(0)
    time_sig = Fraction(1)
    for measure in staff.findall("Measure"):
        # 拍子を先に読み、その拍子で小節の長さを決める
        time_sig = measure_time_sig(measure, time_sig)
        length = measure_length(measure, time_sig)
        # 声部ごとに、小節の先頭から時刻を進める（第1声部は小節の直下にある）
        for voice in measure_voices(measure):
            cursor = start
            tuplets = {}
            # 現在有効な連符の比（Tuplet で始まり endTuplet で終わる）
            active = Fraction(1)
            for element in voice:
                if element.tag == "TimeSig":
                    time_sig = Fraction(int(element.findtext("sigN")), int(element.findtext("sigD")))
                    length = measure_length(measure, time_sig)
                elif element.tag == "Tuplet":
                    normal = int(element.findtext("normalNotes", default="1"))
                    actual = int(element.findtext("actualNotes", default="1"))
                    tuplets[element.get("id")] = Fraction(normal, actual)
                    active = Fraction(normal, actual)
                elif element.tag == "endTuplet":
                    active = Fraction(1)
                elif element.tag == "Rest":
                    dur = duration_of(element, tuplets, active)
                    if dur is None:
                        # 小節全体の休符は、その小節の長さを使う
                        dur = Fraction(element.findtext("duration", default="1")) if element.findtext("duration") else length
                    cursor += dur
                elif element.tag == "Chord":
                    # 装飾音符は拍を持たないので、時刻も進めずに飛ばす
                    if is_grace(element):
                        continue
                    dur = duration_of(element, tuplets, active)
                    if dur is None:
                        raise ValueError("音符に音価が無い")
                    for note in element.findall("Note"):
                        pitch = int(note.findtext("pitch"))
                        tick_start = int(cursor * 4 * TICKS_PER_BEAT)
                        tick_len = int(dur * 4 * TICKS_PER_BEAT)
                        # 前の音がタイで続いていれば、その音を延ばす
                        tied = open_ties.pop((pitch,), None)
                        if tied is not None and tied[0] + tied[1] == tick_start:
                            tied[1] += tick_len
                        else:
                            entry = [tick_start, tick_len, pitch]
                            notes.append(entry)
                            tied = entry
                        # この音がタイの始まりなら、次の音へ延ばせるように覚えておく
                        # タイの始まり（next を持つ）だけを覚える。タイの終わり（prev のみ）は覚えない
                        if any(
                            s.get("type") == "Tie" and s.find("next") is not None
                            for s in note.findall("Spanner")
                        ):
                            open_ties[(pitch,)] = tied
                    cursor += dur
            # 次の小節の先頭は、最も長い声部の終わりではなく、小節の長さで決める
        start += length
    return notes


# {"責務":{"mscx_to_midi":"MuseScore の .mscx を読み、MIDI を書き出す"},
#  "処理":["XML を読む","段ごとに音符を集める","テンポを集める","段ごとのトラックを作って保存する"],
#  "引数":{"source":"入力の .mscx のパス","out":"出力の .mid のパス"},
#  "戻り値":{"out":"出力した MIDI のパス"},
#  "エラー":{"ValueError":"音価や拍子が読めない","FileNotFoundError":"入力が無い"},
#  "副作用":{"out":"MIDI ファイルを作成する"}}
def mscx_to_midi(source, out):
    import mido
    root = ET.parse(str(source)).getroot()
    staves = root.find("Score").findall("Staff")
    midi = mido.MidiFile(type=1, ticks_per_beat=TICKS_PER_BEAT)
    # 1トラック目にテンポを置く
    meta = mido.MidiTrack()
    midi.tracks.append(meta)
    previous = 0
    for tick, bpm in read_score_tempo(staves):
        meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm), time=tick - previous))
        previous = tick
    meta.append(mido.MetaMessage("end_of_track", time=0))
    for staff in staves:
        events = []
        for tick, length, pitch in read_staff_notes(staff):
            events.append((tick, 1, pitch))
            events.append((tick + length, 0, pitch))
        # 同じ時刻では、音を止めてから鳴らす
        events.sort(key=lambda e: (e[0], e[1]))
        track = mido.MidiTrack()
        previous = 0
        for tick, kind, pitch in events:
            if kind == 1:
                track.append(mido.Message("note_on", note=pitch, velocity=DEFAULT_VELOCITY, time=tick - previous))
            else:
                track.append(mido.Message("note_off", note=pitch, velocity=0, time=tick - previous))
            previous = tick
        track.append(mido.MetaMessage("end_of_track", time=0))
        midi.tracks.append(track)
    midi.save(str(out))
    return out


# {"責務":{"main":"コマンドラインの引数から、MuseScore の .mscx を MIDI に変換する"},
#  "処理":["引数の数を確かめる","mscx_to_midi で変換する","結果を標準出力に表示する"],
#  "引数":{"argv":"コマンドラインの引数（プログラム名・入力・出力）"},
#  "戻り値":{"exit_code":"0 は成功、1 は引数の誤り"}}
def main(argv):
    if len(argv) != 3:
        print("使い方: python3 tools/mscx_to_midi.py 入力.mscx 出力.mid", file=sys.stderr)
        return 1
    mscx_to_midi(Path(argv[1]), Path(argv[2]))
    print(f"生成: {argv[2]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
