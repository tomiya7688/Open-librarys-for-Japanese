"""MIDI を楽譜（MusicXML）にするツール。

使い方: python3 tools/midi_to_score.py 入力.mid -o 出力.musicxml [--beats 4 --beat-type 4]

方針:
  - 音の開始と長さを、16分音符の格子に丸める（量子化）。
  - 小節の線をまたぐ音は、タイでつないだ複数の音符にする。
  - 同時に鳴る音は、同じ声部に入らない限り別の声部に分ける（和音にはしない）。
  - 調・装飾・歌詞は推定しない。拍子は指定どおり（既定 4/4）。
"""

import argparse
from fractions import Fraction
from pathlib import Path
import xml.etree.ElementTree as ET

import mido

# 1全音符を何分割するか（16 なら 16分音符が最小の単位）
GRID = 16
# MusicXML の duration の単位（1四分音符あたり）。格子の単位（16分音符）は 4
DIVISIONS = 4
# 音価の名前と、格子の単位数（大きい順に分解する）
NOTE_TYPES = [(16, "whole"), (8, "half"), (4, "quarter"), (2, "eighth"), (1, "16th")]
# 半音の番号（0〜11）を、音名と変化記号に変える（嬰記号で書く）
SPELLING = [("C", 0), ("C", 1), ("D", 0), ("D", 1), ("E", 0), ("F", 0),
            ("F", 1), ("G", 0), ("G", 1), ("A", 0), ("A", 1), ("B", 0)]


# {"責務":{"read_notes":"MIDI の各トラックから、音の開始・終わり・高さを格子の単位で読む"},
#  "処理":["note_on と note_off を組にする（同じ高さは先入れ先出し）","終わりの無い音は、トラックの終わりで閉じる","開始と終わりを、拍と格子の比で格子の単位に丸める","長さが0の音は、声部を分ける時に使うため0のまま残す"],
#  "引数":{"midi":"読み込んだ MIDI オブジェクト"},
#  "戻り値":{"tracks":"トラックごとの (開始, 長さ, 高さ) の配列（格子の単位）"},
#  "補足":["格子の単位 = 全音符 / GRID。1全音符は 4 拍（4 * ticks_per_beat ticks）","長さを1単位以上にするのは fix_lane の役目"]}
def read_notes(midi):
    tracks = []
    for track in midi.tracks:
        now = 0
        open_notes = {}
        notes = []
        for message in track:
            now += message.time
            key = (getattr(message, "channel", 0), getattr(message, "note", None))
            if message.type == "note_on" and message.velocity > 0:
                open_notes.setdefault(key, []).append(now)
            elif message.type in ("note_off", "note_on"):
                starts = open_notes.get(key)
                if starts:
                    notes.append((starts.pop(0), now, message.note))
        # 終わりの無い音（note_off が無い）は、トラックの終わりで閉じる
        for (_, pitch), starts in open_notes.items():
            for begin in starts:
                notes.append((begin, now, pitch))
        quantized = []
        for begin, end, pitch in notes:
            # 開始と終わりを別々に丸め、つながる音が重ならないようにする
            start = round(begin * GRID / (4 * midi.ticks_per_beat))
            stop = round(end * GRID / (4 * midi.ticks_per_beat))
            # 長さは0のまま残す（声部を分けるときに使う）。最後に1単位以上にする
            quantized.append((start, stop - start, pitch))
        if quantized:
            tracks.append(sorted(quantized))
    return tracks


# {"責務":{"fix_lane":"1つの声部の音を、前の音の後ろに続くように開始をずらし、長さを1単位以上にする"},
#  "処理":["前の音が終わった位置より前に始まる音は、その位置に送る","長さが0の音は1単位にする"],
#  "引数":{"voice":"(開始, 長さ, 高さ) の配列（同じ声部で、開始の順）"},
#  "戻り値":{"voice":"重ならず、長さが1単位以上の (開始, 長さ, 高さ) の配列"}}
def fix_lane(voice):
    fixed = []
    cursor = 0
    for start, length, pitch in voice:
        start = max(start, cursor)
        length = max(1, length)
        fixed.append((start, length, pitch))
        cursor = start + length
    return fixed


# {"責務":{"assign_voices":"1トラックの音を、重ならない声部（レーン）に振り分ける"},
#  "処理":["開始の早い順に、終わっている声部の中で最初のものに入れる","空きが無ければ新しい声部を作る"],
#  "引数":{"notes":"(開始, 長さ, 高さ) の配列（開始の順）"},
#  "戻り値":{"voices":"声部ごとの音の配列"}}
def assign_voices(notes):
    voices = []
    ends = []
    for start, length, pitch in notes:
        for index, end in enumerate(ends):
            if end <= start:
                voices[index].append((start, length, pitch))
                ends[index] = start + length
                break
        else:
            voices.append([(start, length, pitch)])
            ends.append(start + length)
    return voices


# {"責務":{"split_units":"長さ（格子の単位）を、小節の線で区切り、各部分を音価の列にする"},
#  "処理":["小節の残りに収まる長さを切り出す","その長さを、大きい音価から順に分解する"],
#  "引数":{"start":"開始（格子の単位）","length":"長さ（格子の単位）","bar":"小節の長さ（格子の単位）"},
#  "戻り値":{"parts":"(長さ, 音価の名前) の配列の列。小節ごとに1つずつ"}}
def split_units(start, length, bar):
    parts = []
    position = start
    remaining = length
    while remaining > 0:
        room = bar - (position % bar)
        take = min(room, remaining)
        units = take
        pieces = []
        for value, name in NOTE_TYPES:
            while units >= value:
                pieces.append((value, name))
                units -= value
        # 1単位（16分音符）未満の端数は無い（格子の単位が最小）
        parts.append(pieces)
        position += take
        remaining -= take
    return parts


# {"責務":{"note_element":"1つの音符（または休符）の MusicXML 要素を作る"},
#  "処理":["休符なら rest を作る","音なら pitch（音名・変化記号・オクターブ）を書く","タイの開始と終わりを tie と notations で書く"],
#  "引数":{"duration":"長さ（MusicXML の単位）","name":"音価の名前","pitch":"MIDI の高さ（休符は None）","tie":"タイの種類（start/stop/None）"},
#  "戻り値":{"element":"note 要素"}}
def note_element(duration, name, pitch, tie):
    element = ET.Element("note")
    if pitch is None:
        ET.SubElement(element, "rest")
    else:
        step, alter = SPELLING[pitch % 12]
        pitch_el = ET.SubElement(element, "pitch")
        ET.SubElement(pitch_el, "step").text = step
        if alter:
            ET.SubElement(pitch_el, "alter").text = str(alter)
        ET.SubElement(pitch_el, "octave").text = str(pitch // 12 - 1)
    ET.SubElement(element, "duration").text = str(duration)
    # 規格の順: duration の後に tie、その後に voice と type
    if pitch is not None and tie:
        if tie in ("start", "both"):
            ET.SubElement(element, "tie", type="start")
        if tie in ("stop", "both"):
            ET.SubElement(element, "tie", type="stop")
    ET.SubElement(element, "voice").text = "1"
    ET.SubElement(element, "type").text = name
    return element


# {"責務":{"timeline_pieces":"1つの音（または休符）を、小節ごとの音価の列にする（小節をまたぐ音はタイでつなぐ）"},
#  "処理":["長さを小節の線で区切る","各部分を音価に分解する","音（休符でない）は、前後とのタイを決める"],
#  "引数":{"start":"開始（格子の単位）","length":"長さ（格子の単位）","bar":"小節の長さ（格子の単位）","pitch":"MIDI の高さ（休符は None）"},
#  "戻り値":{"pieces":"(小節の番号, 長さ, 音価の名前, タイ) の配列"}}
def timeline_pieces(start, length, bar, pitch):
    pieces = []
    for offset, parts in enumerate(split_units(start, length, bar)):
        for value, name in parts:
            pieces.append([start // bar + offset, value, name])
    result = []
    count = len(pieces)
    for k, (bar_index, value, name) in enumerate(pieces):
        tie = None
        if pitch is not None and count > 1:
            has_prev = k > 0
            has_next = k < count - 1
            if has_prev and has_next:
                tie = "both"
            elif has_next:
                tie = "start"
            elif has_prev:
                tie = "stop"
        result.append((bar_index, value, name, tie))
    return result


# {"責務":{"voice_bars":"1つの声部の音を、小節ごとの音符の列にする（足りない所は休符で埋める）"},
#  "処理":["音を開始の順にたどり、間の空きは休符にする","音を小節ごとの音価に分ける","最後の小節まで休符で埋める"],
#  "引数":{"voice":"(開始, 長さ, 高さ) の配列（重ならないもの）","bar":"小節の長さ（格子の単位）","total":"全体の小節数"},
#  "戻り値":{"bars":"小節の番号から、(音価, 音価の名前, 高さ, タイ) の配列への辞書"}}
def voice_bars(voice, bar, total):
    bars = {}
    cursor = 0
    for start, length, pitch in voice + [(total * bar, 0, None)]:
        if start > cursor:
            for bar_index, value, name, tie in timeline_pieces(cursor, start - cursor, bar, None):
                bars.setdefault(bar_index, []).append((value, name, None, tie))
        if length > 0:
            for bar_index, value, name, tie in timeline_pieces(start, length, bar, pitch):
                bars.setdefault(bar_index, []).append((value, name, pitch, tie))
        cursor = max(cursor, start + length)
    return bars


# {"責務":{"part_element":"1つの楽器（トラック）を、measure の列の part 要素にする"},
#  "処理":["音を声部に分ける","小節ごとに、声部の順に音符を書く（声部の間は backup で戻る）","1小節目に拍子と音部記号を書く"],
#  "引数":{"part_id":"part の番号（P1 など）","notes":"(開始, 長さ, 高さ) の配列","bar":"小節の長さ（格子の単位）","beats":"拍子の分子","beat_type":"拍子の分母"},
#  "戻り値":{"part":"part 要素"}}
def part_element(part_id, notes, bar, beats, beat_type):
    part = ET.Element("part", id=part_id)
    voices = [fix_lane(voice) for voice in assign_voices(notes)]
    total = 0
    for voice in voices:
        end = max(start + length for start, length, _ in voice)
        total = max(total, -(-end // bar))
    per_voice = [voice_bars(voice, bar, total) for voice in voices]
    for index in range(total):
        measure = ET.SubElement(part, "measure", number=str(index + 1))
        if index == 0:
            attributes = ET.SubElement(measure, "attributes")
            ET.SubElement(attributes, "divisions").text = str(DIVISIONS)
            time = ET.SubElement(attributes, "time")
            ET.SubElement(time, "beats").text = str(beats)
            ET.SubElement(time, "beat-type").text = str(beat_type)
            clef = ET.SubElement(attributes, "clef")
            # 平均の高さが中央の音（C4 = 60）より高ければ高音部記号
            pitches = [pitch for _, _, pitch in notes] or [60]
            high = sum(pitches) / len(pitches) >= 60
            ET.SubElement(clef, "sign").text = "G" if high else "F"
            ET.SubElement(clef, "line").text = "2" if high else "4"
        for voice_no, bars in enumerate(per_voice, start=1):
            if voice_no > 1:
                backup = ET.SubElement(measure, "backup")
                ET.SubElement(backup, "duration").text = str(bar)
            for value, name, pitch, tie in bars.get(index, []):
                element = note_element(value, name, pitch, tie)
                element.find("voice").text = str(voice_no)
                measure.append(element)
    return part


# {"責務":{"midi_to_musicxml":"MIDI を MusicXML（非圧縮）の楽譜として書き出す"},
#  "処理":["MIDI の音を格子に丸めてトラックごとに読む","拍子から小節の長さを決める","トラックごとに part を作って保存する"],
#  "引数":{"source":"入力の MIDI のパス","out":"出力の .musicxml のパス","beats":"拍子の分子","beat_type":"拍子の分母"},
#  "戻り値":{"out":"出力した楽譜のパス"},
#  "エラー":{"ValueError":"拍子が格子に合わない（小節が格子の整数倍にならない）"},
#  "副作用":{"out":"MusicXML ファイルを作成する"}}
def midi_to_musicxml(source, out, beats=4, beat_type=4):
    midi = mido.MidiFile(str(source))
    bar = Fraction(beats * GRID, beat_type)
    if bar.denominator != 1:
        raise ValueError("拍子が格子に合いません")
    bar = int(bar)
    root = ET.Element("score-partwise", version="3.1")
    part_list = ET.SubElement(root, "part-list")
    tracks = read_notes(midi)
    for index in range(len(tracks)):
        score_part = ET.SubElement(part_list, "score-part", id=f"P{index + 1}")
        ET.SubElement(score_part, "part-name").text = f"Track {index + 1}"
    for index, notes in enumerate(tracks):
        root.append(part_element(f"P{index + 1}", notes, bar, beats, beat_type))
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    out = Path(out)
    tree.write(out, encoding="utf-8", xml_declaration=True)
    return out


# {"責務":{"main":"MIDI を楽譜（MusicXML）にする（コマンドラインの入口）"},
#  "処理":["引数を読む","MIDI を MusicXML にする"],
#  "引数":{"argv":"コマンドラインの引数（省略時は実際の引数）"},
#  "戻り値":{"code":"終了コード（0 は成功）"}}
def main(argv=None):
    parser = argparse.ArgumentParser(description="MIDI を楽譜（MusicXML）にする")
    parser.add_argument("source", help="入力の .mid")
    parser.add_argument("-o", "--output", help="出力する .musicxml（省略時は入力名の .musicxml）")
    parser.add_argument("--beats", type=int, default=4, help="拍子の分子")
    parser.add_argument("--beat-type", type=int, default=4, help="拍子の分母")
    args = parser.parse_args(argv)
    source = Path(args.source)
    output = Path(args.output) if args.output else source.with_suffix(".musicxml")
    print(midi_to_musicxml(source, output, args.beats, args.beat_type))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
