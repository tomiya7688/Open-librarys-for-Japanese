# 算用数字と漢数字（および大字）を相互に変換する、標準ライブラリだけのモジュールです。
# 対象は整数で、絶対値が 9999兆9999億9999万9999 以下のものです。

# 対象の絶対値の上限（9999兆9999億9999万9999）
MAX_VALUE = 9999_9999_9999_9999

# 漢数字の一〜九と値の対応
_KANJI_DIGITS = {1: "一", 2: "二", 3: "三", 4: "四", 5: "五", 6: "六", 7: "七", 8: "八", 9: "九"}
# 大字の壱〜玖と値の対応
_DAIJI_DIGITS = {1: "壱", 2: "弐", 3: "参", 4: "肆", 5: "伍", 6: "陸", 7: "漆", 8: "捌", 9: "玖"}
# 漢数字の千・百・十の位と単位
_KANJI_SMALL_UNITS = ((1000, "千"), (100, "百"), (10, "十"))
# 大字の阡・佰・拾の位と単位
_DAIJI_SMALL_UNITS = ((1000, "阡"), (100, "佰"), (10, "拾"))
# 漢数字の兆・億・万の単位（大きい順）
_KANJI_BIG_UNITS = ((10**12, "兆"), (10**8, "億"), (10**4, "万"))
# 大字の兆・億・萬の単位（大きい順）
_DAIJI_BIG_UNITS = ((10**12, "兆"), (10**8, "億"), (10**4, "萬"))
# 変換を受け付ける漢数字の数字（一〜九）と値
_PARSE_DIGITS = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
# 千・百・十の単位と値（解析用）
_PARSE_SMALL_UNITS = {"千": 1000, "百": 100, "十": 10}
# 兆・億・万の単位と値（解析用、大きい順）
_PARSE_BIG_UNITS = (("兆", 10**12), ("億", 10**8), ("万", 10**4))
# 0 を表す文字（「零」と「〇」）
_ZERO_CHARS = ("零", "〇")
# 負の符号
_NEGATIVE_SIGN = "負"


# {
#   "責務": { "_check_number": "変換対象が整数で、範囲内であることを確かめる" },
#   "処理": ["bool を除外して整数型かを確かめる", "絶対値が上限以下かを確かめる", "そのまま返す"],
#   "引数": { "number": "確かめる値" },
#   "戻り値": { "number": "検査を通った同じ整数" },
#   "エラー": {
#     "TypeError": "整数型ではない、または bool である",
#     "ValueError": "絶対値が MAX_VALUE を超えている"
#   },
#   "補足": ["bool は int の派生だが、数として扱わない"]
# }
def _check_number(number):
    # bool は整数の派生型なので、数として扱わず型エラーにする
    if isinstance(number, bool) or not isinstance(number, int):
        raise TypeError("整数を指定してください")
    # 絶対値が範囲を超えたらエラーにする
    if abs(number) > MAX_VALUE:
        raise ValueError("範囲は 9999兆9999億9999万9999 までです")
    return number


# {
#   "責務": { "_format_group": "1以上9999以下の値を、千百十と一の位の文字列にする" },
#   "処理": ["千・百・十の位ごとに数字を取り出す", "数字が0の位は飛ばす", "省略が有効で数字が1の時は単位だけを書く", "一の位の数字を末尾に付ける"],
#   "引数": {
#     "value": "1以上9999以下の整数",
#     "digits": "数字（1〜9）と文字の対応",
#     "small_units": "千・百・十の位と単位の組の並び",
#     "omit_one": "数字が1の時に、位の単位だけを書くかどうか"
#   },
#   "戻り値": { "text": "4桁以下の区切りを表す文字列" },
#   "補足": ["一の位の1は省略しない（一）"]
# }
def _format_group(value, digits, small_units, omit_one):
    text = ""
    # 千・百・十の位を大きい順に見る
    for place, unit in small_units:
        d = value // place % 10
        # この位が0なら単位も書かない
        if d == 0:
            continue
        # 1の時は「一十」「一百」のように書かず、単位だけを書く
        if d == 1 and omit_one:
            text += unit
        else:
            text += digits[d] + unit
    # 一の位の数字は単位を付けずに末尾へ書く
    ones = value % 10
    if ones:
        text += digits[ones]
    return text


# {
#   "責務": { "_to_text": "0以上の整数を、漢数字または大字の文字列にする" },
#   "処理": ["0なら零を返す", "兆・億・万の単位ごとに区切る", "区切りの値を _format_group で文字列にする", "残りの区切りを末尾に付ける"],
#   "引数": {
#     "magnitude": "0以上 MAX_VALUE 以下の整数",
#     "digits": "数字（1〜9）と文字の対応",
#     "small_units": "千・百・十の位と単位の組の並び",
#     "big_units": "兆・億・万の単位と値の組の並び（大きい順）",
#     "omit_one": "数字が1の時に位の単位だけを書くかどうか",
#     "zero": "0を表す文字列"
#   },
#   "戻り値": { "text": "変換した文字列" },
#   "補足": ["単位の区切りが0の時は単位も書かない"]
# }
def _to_text(magnitude, digits, small_units, big_units, omit_one, zero):
    # 0 は専用の文字で表す
    if magnitude == 0:
        return zero
    parts = []
    rest = magnitude
    # 兆・億・万の単位を大きい順に取り出す
    for place, unit in big_units:
        q = rest // place
        if q:
            parts.append(_format_group(q, digits, small_units, omit_one) + unit)
        rest %= place
    # 万未満の残りを末尾に付ける
    if rest:
        parts.append(_format_group(rest, digits, small_units, omit_one))
    return "".join(parts)


# {
#   "責務": { "to_kanji": "整数を漢数字の文字列にする" },
#   "処理": ["引数を検査する", "絶対値を漢数字に変換する", "負の数なら負の符号を前に付ける"],
#   "引数": { "number": "変換する整数（絶対値は MAX_VALUE 以下）" },
#   "戻り値": { "text": "漢数字の文字列（例: 1234 → 千二百三十四）" },
#   "エラー": {
#     "TypeError": "整数型ではない、または bool である",
#     "ValueError": "絶対値が MAX_VALUE を超えている"
#   },
#   "補足": [
#     "0 は「零」になる",
#     "一十は十、一百は百、一千は千と書く（一の位の一を省略する）",
#     "一万などの単位の前の一は省略しない"
#   ]
# }
def to_kanji(number):
    value = _check_number(number)
    # 絶対値を漢数字にする
    text = _to_text(abs(value), _KANJI_DIGITS, _KANJI_SMALL_UNITS, _KANJI_BIG_UNITS, True, "零")
    # 負の数は符号を付ける
    return _NEGATIVE_SIGN + text if value < 0 else text


# {
#   "責務": { "to_daiji": "整数を大字の文字列にする" },
#   "処理": ["引数を検査する", "絶対値を大字に変換する", "負の数なら負の符号を前に付ける"],
#   "引数": { "number": "変換する整数（絶対値は MAX_VALUE 以下）" },
#   "戻り値": { "text": "大字の文字列（例: 1234 → 壱阡弐佰参拾肆）" },
#   "エラー": {
#     "TypeError": "整数型ではない、または bool である",
#     "ValueError": "絶対値が MAX_VALUE を超えている"
#   },
#   "補足": [
#     "0 は「零」になる",
#     "大字では改ざんを防ぐため、壱・拾・佰・阡も省略せずに書く",
#     "万は萬と書く"
#   ]
# }
def to_daiji(number):
    value = _check_number(number)
    # 絶対値を大字にする（1の位も省略しない）
    text = _to_text(abs(value), _DAIJI_DIGITS, _DAIJI_SMALL_UNITS, _DAIJI_BIG_UNITS, False, "零")
    # 負の数は符号を付ける
    return _NEGATIVE_SIGN + text if value < 0 else text


# {
#   "責務": { "_parse_group": "4桁未満の区切り（千百十と一の位）を整数にする" },
#   "処理": ["空の文字列を拒否する", "各文字を数字・0・単位のトークンに分ける", "単位の直後の〇・零だけを位の空きとして認める", "千・百・十の順に位が下がることを確かめる", "数字と単位を組み合わせて値を足す"],
#   "引数": { "text": "兆・億・万を含まない、区切りの文字列" },
#   "戻り値": { "value": "0以上9999以下の整数" },
#   "エラー": { "ValueError": "空、未知の文字、または並びが不正" },
#   "補足": ["〇・零は「二百〇五」「二百零五」の両方で使える", "単独の〇・零はこの関数の外で扱う"]
# }
def _parse_group(text):
    # 空の区切りは不正
    if text == "":
        raise ValueError("空の区切りがあります")
    # 文字を数字・0・単位のトークンに分ける
    tokens = []
    for ch in text:
        if ch in _PARSE_DIGITS:
            tokens.append(("digit", _PARSE_DIGITS[ch]))
        elif ch in _ZERO_CHARS:
            tokens.append(("zero", 0))
        elif ch in _PARSE_SMALL_UNITS:
            tokens.append(("unit", _PARSE_SMALL_UNITS[ch]))
        else:
            raise ValueError("変換できない文字があります: " + ch)
    value = 0
    # 直前の位（大きい順になっているか確かめる）
    prev_place = 10**4
    i = 0
    n = len(tokens)
    while i < n:
        kind, v = tokens[i]
        # 〇・零は単位の直後で、次が数字の時だけ位の空きとして認める
        if kind == "zero":
            if i == 0 or tokens[i - 1][0] != "unit" or i + 1 >= n or tokens[i + 1][0] != "digit":
                raise ValueError("〇・零の位置が不正です")
            i += 1
            continue
        # 数字に続けて単位がある時は「二百」のように位と係数を取る
        if kind == "digit" and i + 1 < n and tokens[i + 1][0] == "unit":
            place = tokens[i + 1][1]
            coef = v
            i += 2
        # 数字だけの時は一の位
        elif kind == "digit":
            place = 1
            coef = v
            i += 1
        # 単位だけの時は「十」のように係数1
        else:
            place = v
            coef = 1
            i += 1
        # 位が大きい順になっていなければ不正
        if place >= prev_place:
            raise ValueError("単位の順序が不正です")
        prev_place = place
        value += coef * place
    return value


# {
#   "責務": { "_parse_unsigned": "負の符号を除いた漢数字の文字列を0以上の整数にする" },
#   "処理": ["空の文字列を拒否する", "零・〇なら0を返す", "兆・億・万で順に区切る", "区切りごとに _parse_group で値を求め、単位の値を掛けて足す", "残りを _parse_group で足す"],
#   "引数": { "body": "負の符号を除いた漢数字の文字列" },
#   "戻り値": { "value": "0以上 MAX_VALUE 以下の整数" },
#   "エラー": { "ValueError": "空、未知の文字、または単位の並びが不正" },
#   "補足": ["兆・億・万はそれぞれ1回だけ、大きい順に現れる必要がある"]
# }
def _parse_unsigned(body):
    # 空の文字列は不正
    if body == "":
        raise ValueError("空の文字列です")
    # 0 は単独の文字で表す
    if body in _ZERO_CHARS:
        return 0
    total = 0
    rest = body
    # 兆・億・万を大きい順に区切る
    for unit, place in _PARSE_BIG_UNITS:
        if unit in rest:
            head, rest = rest.split(unit, 1)
            total += _parse_group(head) * place
    # 最後の残りは万未満の区切り
    if rest:
        total += _parse_group(rest)
    return total


# {
#   "責務": { "to_arabic": "漢数字の文字列を整数にする" },
#   "処理": ["引数が文字列か確かめる", "先頭の負の符号を外す", "残りを _parse_unsigned で整数にする", "負の符号があれば符号を反転する"],
#   "引数": { "text": "漢数字の文字列（例: 千二百三十四、二百〇五、負五）" },
#   "戻り値": { "number": "変換した整数" },
#   "エラー": {
#     "TypeError": "文字列ではない",
#     "ValueError": "空、未知の文字、単位の並びが不正、または範囲外"
#   },
#   "補足": [
#     "「零」と「〇」の両方を 0 として受け付ける",
#     "大字（壱・弐・萬など）は受け付けない",
#     "前後の空白は受け付けない"
#   ]
# }
def to_arabic(text):
    # 文字列以外は型エラーにする
    if not isinstance(text, str):
        raise TypeError("文字列を指定してください")
    body = text
    negative = False
    # 負の符号を外す
    if body.startswith(_NEGATIVE_SIGN):
        negative = True
        body = body[1:]
    value = _parse_unsigned(body)
    return -value if negative else value
