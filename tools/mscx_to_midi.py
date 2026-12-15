"""MuseScore のファイル（.mscx、XML）を MIDI に変換するツール。

使い方: python3 tools/mscx_to_midi.py 入力.mscx 出力.mid
  MuseScore を使わずに、楽譜の XML を直接読んで MIDI を作ります。

流れ:
  1. 反復記号（くり返し・かっこ）から、演奏する小節の順を決める。
  2. 段（Staff）ごとに、演奏する小節・声部（voice）の順に音符と休符を読む。
  3. 音価（durationType・付点・連符）から、各音の長さを拍で求める。
  4. タイでつながる音は、1つの音にまとめる。
  5. テンポ指定（Tempo）を MIDI のテンポにする。
  6. 段ごとに1トラックの MIDI を書き出す。

注意:
  - 装飾音符・装飾（アーティキュレーション）・歌詞は MIDI に入れない。
  - 反復記号は、くり返し（startRepeat・endRepeat）と、かっこ（Volta）を展開する。入れ子を含む反復は展開する。D.C.・D.S.・Coda などの飛び先は展開しない（既知の制約）。
"""

import re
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
# 1段に入る声部の数（MuseScore の track = 段の番号 × 4 + 声部の番号）
VOICES_PER_STAFF = 4
# 反復記号（endRepeat）の回数が無いときの既定値（2回＝1回くり返す）
DEFAULT_REPEAT_COUNT = 2
# 演奏する小節の数の上限（反復の回数が大きすぎる譜面を止めるため）
MAX_PLAYED_MEASURES = 100000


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
#  "引数":{"element":"Chord または Rest の要素","tuplets":"連符の id から有効な比（入れ子の外側の比を掛けた値の Fraction）へのマップ","active":"現在の有効な連符の比（最も内側の連符の有効な比。連符の外なら 1）"},
#  "戻り値":{"length":"全音符を1とした長さ（分数）。小節全体の休符（measure）は None"},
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
#  "処理":["小節の直下の音符を、track の番号（段の番号 × 4 + 声部の番号）で声部に分ける","音符の前の tick や連符などの要素は、次の音符の声部に渡す","第2声部以降で voice 要素に包まれたものは、その中身を後ろに加える"],
#  "引数":{"measure":"小節の要素"},
#  "戻り値":{"voices":"声部ごとの要素の配列（第1声部が先頭）"},
#  "補足":["MuseScore は第1声部を voice で包まない。これを読み落とすと、音符が丸ごと欠ける","第2声部が小節の直下に置かれる譜面があり、分けずに読むと声部の音が重なって拍子を超える"]}
def measure_voices(measure):
    # 小節の直下にある要素（voice 以外）を、音符の track（段の中の声部の番号）で声部に分ける
    by_track = {}
    # 音符の前に来た、時刻や連符などの要素（次の音符の声部へ渡す）
    pending = []
    for child in measure:
        if child.tag == "voice":
            continue
        if child.tag in ("Chord", "Rest"):
            track = int(child.findtext("track") or 0) % VOICES_PER_STAFF
            by_track.setdefault(track, []).extend(pending + [child])
            pending = []
        else:
            pending.append(child)
    # 音符の無い末尾の要素は、第1声部へ置く
    first = by_track.pop(0, []) + pending
    # 第2声部以降（小節の直下の分）と、voice 要素の中身
    others = [by_track[k] for k in sorted(by_track)]
    others += [list(voice) for voice in measure.findall("voice")]
    return [first] + others


# {"責務":{"measure_start":"小節の開始時刻を、tick 要素があればその絶対位置から求める"},
#  "処理":["小節に tick 要素があれば、その値（480 ticks/四分音符 = 1920 ticks/全音符）を全音符の分数にする","無ければ、前の小節までの計算値をそのまま返す"],
#  "引数":{"measure":"小節の要素","start":"計算上の開始時刻（全音符の分数）"},
#  "戻り値":{"start":"この小節の開始時刻（全音符の分数）"},
#  "補足":["原譜の並びから計算した時刻は、拍の長さの読み違いで後の小節とずれることがある。MuseScore が tick を書いた小節では、その位置を正とする"]}
def measure_start(measure, start):
    # 音符より前にある tick だけを、小節の開始時刻とみなす（途中の tick は声部の位置）
    for child in measure:
        if child.tag in ("Chord", "Rest", "voice"):
            break
        if child.tag == "tick" and child.text:
            return Fraction(int(child.text), TICKS_PER_BEAT * 4)
    return start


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


# {"責務":{"playback_order":"段の小節を、反復記号に従って演奏する順（小節番号の並び）にする"},
#  "処理":["各小節のかっこ（Volta）の範囲と、対象の回を読む","小節を順にたどり、endRepeat のたびに開始の小節へ戻る（回数の既定は2）","対象でない回のかっこの小節は飛ばす"],
#  "引数":{"staff":"段の要素"},
#  "戻り値":{"order":"演奏する小節番号（0始まり）の配列"},
#  "エラー":{"ValueError":"演奏する小節が多すぎる（反復の回数を確かめる）"},
#  "補足":["かっこは Spanner（type=Volta）の開始側（next を持つもの）だけを使う","範囲は開始の小節から next/location/measures の小節数ぶん"]}
def playback_order(staff):
    measures = staff.findall("Measure")
    count = len(measures)
    # 反復記号が無い譜面では、かっこも反復の一部ではないので、全部を順に演奏する
    if not any(measure.find("endRepeat") is not None for measure in measures):
        return list(range(count))
    # 各小節で有効なかっこの回（None は全回で演奏する）
    endings = [None] * count
    for index, measure in enumerate(measures):
        for spanner in measure.iter("Spanner"):
            if spanner.get("type") != "Volta" or spanner.find("next") is None:
                continue
            span = int(spanner.findtext("next/location/measures", default="1"))
            allowed = {int(n) for n in re.findall(r"\d+", spanner.findtext("Volta/endings", default=""))}
            for k in range(index, min(count, index + span)):
                endings[k] = allowed or None
    order = []
    # 開いている反復の開始（入れ子は積み重ねる）
    stack = []
    # 各開始の小節が、今まで何回くり返したか（かっこの番号を決めるため）
    passes = {}
    # 各反復記号（endRepeat の小節）が、今まで何回戻ったか
    jumps = {}
    i = 0
    while i < count:
        if measures[i].find("startRepeat") is not None and i not in stack:
            stack.append(i)
            passes[i] = 0
        # 開始が無い endRepeat は、曲の先頭へ戻る
        block = stack[-1] if stack else 0
        pass_no = passes.get(block, 0) + 1
        if endings[i] is None or pass_no in endings[i]:
            order.append(i)
        end = measures[i].find("endRepeat")
        if end is not None:
            times = int(end.text) if end.text else DEFAULT_REPEAT_COUNT
            runs = jumps.get(i, 0) + 1
            if runs < times:
                # 回数が残るので、開始へ戻る（この開始より内側の反復は閉じる）
                jumps[i] = runs
                passes[block] = pass_no
                i = block
                if len(order) > MAX_PLAYED_MEASURES:
                    raise ValueError("演奏する小節が多すぎる（反復の回数を確かめる）")
                continue
            # 回数を終えたら、次に通りかかった時に数え直せるように戻す
            jumps[i] = 0
            if stack and stack[-1] == block:
                stack.pop()
        i += 1
    return order


# {"責務":{"build_plan":"段の列から、演奏する小節の順と、tick で時刻を合わせるかどうかを決める"},
#  "処理":["先頭の段から演奏順を求める","演奏順が元の順と同じなら、tick で時刻を合わせる","反復で順が変わるなら、tick を使わず演奏の時刻を積み上げる"],
#  "引数":{"staves":"段の要素の配列"},
#  "戻り値":{"plan":"(演奏する小節番号の配列, tick で時刻を合わせるか) の組"},
#  "補足":["反復で位置が戻ると、tick（原譜の絶対位置）で合わせると時刻が逆戻りするため、使わない"]}
def build_plan(staves):
    if not staves:
        return [], True
    order = playback_order(staves[0])
    use_tick = order == list(range(len(staves[0].findall("Measure"))))
    return order, use_tick


# {"責務":{"played_measures":"段の演奏する小節を順に、開始時刻・拍子・長さつきで返す"},
#  "処理":["演奏順に小節を取り出す","tick で合わせる場合は、小節の開始時刻を tick から求める","拍子と長さを求め、次の小節の開始時刻を積み上げる"],
#  "引数":{"staff":"段の要素","order":"演奏する小節番号の配列","use_tick":"tick で時刻を合わせるか"},
#  "戻り値":{"items":"(小節の要素, 開始時刻, 拍子, 長さ) を順に返す生成器（全音符の分数）"}}
def played_measures(staff, order, use_tick):
    measures = staff.findall("Measure")
    time_sig = Fraction(1)
    clock = Fraction(0)
    for index in order:
        measure = measures[index]
        if use_tick:
            clock = measure_start(measure, clock)
        time_sig = measure_time_sig(measure, time_sig)
        length = measure_length(measure, time_sig)
        yield measure, clock, time_sig, length
        clock += length


# {"責務":{"read_score_tempo":"段の演奏する小節から、テンポ指定を時刻つきで集める"},
#  "処理":["各段の演奏する小節を順にたどる","小節の声部から Tempo 要素を探す","小節の開始時刻に、その拍あたりの BPM を記録する"],
#  "引数":{"staves":"段の要素の配列","plan":"build_plan の結果"},
#  "戻り値":{"tempos":"(開始の tick, BPM) の配列（時刻順）"}}
def read_score_tempo(staves, plan):
    found = {}
    order, use_tick = plan
    for staff in staves:
        for measure, start, _, _ in played_measures(staff, order, use_tick):
            for voice in measure_voices(measure):
                for element in voice:
                    if element.tag == "Tempo":
                        # MuseScore の tempo は拍（4分音符）あたりの秒数
                        bpm = float(element.findtext("tempo")) * 60
                        found[int(start * 4 * TICKS_PER_BEAT)] = round(bpm)
    return sorted(found.items())


# {"責務":{"read_staff_notes":"1段の演奏する音符を、絶対時刻つきの音の一覧として読む"},
#  "処理":["演奏する小節を順にたどり、各声部の時刻を小節の開始から進める","音符は (開始, 長さ, 高さ) にして記録する","タイでつながる音は前の音を延ばす"],
#  "引数":{"staff":"段の要素","plan":"build_plan の結果"},
#  "戻り値":{"notes":"(開始の tick, 長さの tick, 高さ) の配列"},
#  "エラー":{"ValueError":"未知の音価がある"},
#  "補足":["連符の比は Tuplet 要素（normalNotes / actualNotes）から求める","入れ子の連符は、親の有効な比に自分の比を掛けて、連符のスタックで管理する","同じ小節を反復で2回演奏すると、音も2回分になる"]}
def read_staff_notes(staff, plan):
    notes = []
    open_ties = {}
    order, use_tick = plan
    for measure, start, time_sig, length in played_measures(staff, order, use_tick):
        # 声部ごとに、小節の先頭から時刻を進める（第1声部は小節の直下にある）
        for voice in measure_voices(measure):
            cursor = start
            tuplets = {}
            # 開いている連符のスタック（外側から順に (id, 有効な比) を積む）
            stack = []
            # 現在有効な連符の比（スタックの先頭。連符の外なら 1）
            active = Fraction(1)
            for element in voice:
                if element.tag == "TimeSig":
                    time_sig = Fraction(int(element.findtext("sigN")), int(element.findtext("sigD")))
                    length = measure_length(measure, time_sig)
                elif element.tag == "Tuplet":
                    normal = int(element.findtext("normalNotes", default="1"))
                    actual = int(element.findtext("actualNotes", default="1"))
                    # 親の有効な比に掛けて、入れ子の外側の比も残す
                    ratio = active * Fraction(normal, actual)
                    tuplets[element.get("id")] = ratio
                    stack.append((element.get("id"), ratio))
                    active = ratio
                elif element.tag == "endTuplet":
                    # 内側の連符を閉じ、外側の有効な比に戻す（スタックが空なら 1）
                    if stack:
                        stack.pop()
                    active = stack[-1][1] if stack else Fraction(1)
                elif element.tag == "tick" and element.text and use_tick:
                    # 途中の tick は、後続の要素の絶対位置（480 ticks/四分音符）。反復で位置が戻る曲では使わない
                    cursor = Fraction(int(element.text), TICKS_PER_BEAT * 4)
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
                        # タイの始まり（next を持つ）だけを覚える。タイの終わり（prev のみ）は覚えない
                        if any(
                            s.get("type") == "Tie" and s.find("next") is not None
                            for s in note.findall("Spanner")
                        ):
                            open_ties[(pitch,)] = tied
                    cursor += dur
    return notes


# {"責務":{"mscx_to_midi":"MuseScore の .mscx を読み、MIDI を書き出す"},
#  "処理":["XML を読む","反復の演奏順を決める","段ごとに音符を集める","テンポを集める","段ごとのトラックを作って保存する"],
#  "引数":{"source":"入力の .mscx のパス","out":"出力の .mid のパス"},
#  "戻り値":{"out":"出力した MIDI のパス"},
#  "エラー":{"ValueError":"音価や拍子が読めない","FileNotFoundError":"入力が無い"},
#  "副作用":{"out":"MIDI ファイルを作成する"}}
def mscx_to_midi(source, out):
    import mido
    root = ET.parse(str(source)).getroot()
    staves = root.find("Score").findall("Staff")
    plan = build_plan(staves)
    midi = mido.MidiFile(type=1, ticks_per_beat=TICKS_PER_BEAT)
    # 1トラック目にテンポを置く
    meta = mido.MidiTrack()
    midi.tracks.append(meta)
    previous = 0
    for tick, bpm in read_score_tempo(staves, plan):
        meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm), time=tick - previous))
        previous = tick
    meta.append(mido.MetaMessage("end_of_track", time=0))
    for staff in staves:
        events = []
        for tick, length, pitch in read_staff_notes(staff, plan):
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
