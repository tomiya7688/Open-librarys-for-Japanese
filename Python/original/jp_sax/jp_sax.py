"""時系列を SAX（Symbolic Aggregate approXimation）で記号列に変換し、記号列の距離の下限を求める（標準ライブラリのみ）。

正規化 → PAA（区分平均）→ 正規分布の等確率分割による記号化、の順に行う。
式は Lin・Keogh・Lonardi・Chiu（2003）の SAX による。正規分布の分位点は statistics.NormalDist で求める。
"""

import bisect
import math
import statistics

# 記号の数（分割数）の許される範囲
_MIN_ALPHABET = 2
_MAX_ALPHABET = 10
# 記号の文字（a から順に使う）
_SYMBOLS = "abcdefghij"


# {
#   "責務": {"_check_int": "int（bool を除く）であることを確かめる"},
#   "処理": [
#     "bool または int 以外なら TypeError を送出する"
#   ],
#   "引数": {
#     "value": "検査する値",
#     "name": "エラーメッセージに使う表示名"
#   },
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "int でない、または bool である"}
# }
def _check_int(value, name) -> None:
    # bool は int の部分類だが、フラグを個数として渡した誤りを防ぐため拒否する
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は int である必要があります")


# {
#   "責務": {"_check_alphabet": "記号の数が 2 以上 10 以下の int であることを確かめる"},
#   "処理": [
#     "int でなければ TypeError を送出する",
#     "2 未満または 10 を超えれば ValueError を送出する"
#   ],
#   "引数": {"alphabet_size": "記号の数（分割数）"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "int でない、または bool である",
#     "ValueError": "2 未満または 10 を超える"
#   }
# }
def _check_alphabet(alphabet_size) -> None:
    _check_int(alphabet_size, "alphabet_size")
    if not (_MIN_ALPHABET <= alphabet_size <= _MAX_ALPHABET):
        raise ValueError("alphabet_size は 2 以上 10 以下である必要があります")


# {
#   "責務": {"_breakpoints": "標準正規分布を alphabet_size 個の等確率に分ける境界値を求める"},
#   "処理": [
#     "1 から alphabet_size - 1 までの k について、確率 k / alphabet_size の分位点を求める",
#     "求めた分位点を昇順の list で返す"
#   ],
#   "引数": {"alphabet_size": "記号の数（2 以上 10 以下で検査済み）"},
#   "戻り値": {"cuts": "境界値の list（長さは alphabet_size - 1）"},
#   "エラー": {},
#   "補足": ["分位点は statistics.NormalDist().inv_cdf で求める", "境界の値は毎回計算するため、呼び出し側で保持しない"]
# }
def _breakpoints(alphabet_size):
    normal = statistics.NormalDist()
    return [normal.inv_cdf(k / alphabet_size) for k in range(1, alphabet_size)]


# {
#   "責務": {"_check_series": "時系列を検査し、有限な実数の list にする"},
#   "処理": [
#     "list・tuple 以外なら TypeError を送出する",
#     "空なら ValueError を送出する",
#     "各要素を int・float（bool を除く）として検査し、NaN・無限大を拒否する",
#     "検査した値を float の list にして返す"
#   ],
#   "引数": {"series": "時系列（list・tuple）"},
#   "戻り値": {"values": "float の list"},
#   "エラー": {
#     "TypeError": "list・tuple でない、または要素が数値でない（bool を含む）",
#     "ValueError": "空である、または要素が NaN・無限大"
#   }
# }
def _check_series(series):
    if not isinstance(series, (list, tuple)):
        raise TypeError("series は list か tuple である必要があります")
    if len(series) == 0:
        raise ValueError("series は 1 つ以上の値が必要です")
    values = []
    for value in series:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("series の要素は int または float である必要があります")
        if not math.isfinite(value):
            raise ValueError("series の要素は有限な数である必要があります")
        values.append(float(value))
    return values


# {
#   "責務": {"_znormalize": "時系列を平均 0・標準偏差 1 に正規化する"},
#   "処理": [
#     "全要素が同じ値なら、標準偏差が 0 なので None を返す",
#     "平均と母標準偏差（n で割る）を求める",
#     "各要素を (x - 平均) / 標準偏差 に変換して返す"
#   ],
#   "引数": {"values": "検査済みの float の list（空ではない）"},
#   "戻り値": {"normalized": "正規化した list。全要素が同じなら None"},
#   "エラー": {},
#   "補足": ["全要素の同一判定は差の計算による誤差を避けるため、値そのものの比較で行う"]
# }
def _znormalize(values):
    # 全要素が同じなら、標準偏差が 0 になるため正規化しない（呼び出し側で扱う）
    if all(value == values[0] for value in values):
        return None
    mean = statistics.fmean(values)
    # 母標準偏差（n で割る）を使う。SAX の原論文の定義に合わせる
    std = statistics.pstdev(values)
    # 誤差で 0 になった場合も定数の系列として扱う
    if std == 0:
        return None
    return [(value - mean) / std for value in values]


# {
#   "責務": {"_paa": "系列を区分数に分け、各区分の平均を求める（PAA）"},
#   "処理": [
#     "区分 i の範囲を floor(i * n / segments) 以上 floor((i + 1) * n / segments) 未満とする",
#     "各範囲の平均を求める",
#     "区分平均の list を返す"
#   ],
#   "引数": {
#     "values": "PAA をかける値の list（長さ n）",
#     "segments": "区分数（1 以上 n 以下で検査済み）"
#   },
#   "戻り値": {"means": "区分平均の list（長さは segments）"},
#   "エラー": {},
#   "補足": [
#     "n が segments で割り切れない場合も、区分の長さは最大 1 だけ違うように近づける",
#     "segments <= n なので、どの区分も空にはならない"
#   ]
# }
def _paa(values, segments):
    n = len(values)
    means = []
    for i in range(segments):
        # 区分の開始と終了（終了は含まない）を整数の割り算で求める
        start = (i * n) // segments
        end = ((i + 1) * n) // segments
        means.append(statistics.fmean(values[start:end]))
    return means


# {
#   "責務": {"_symbol_for": "1 つの値に対応する記号の添字を、境界値との比較で求める"},
#   "処理": [
#     "境界値の list で、値以下の境界の数を数える（bisect_right）",
#     "その数を記号の添字として返す"
#   ],
#   "引数": {
#     "value": "記号化する値（正規化済みの区分平均）",
#     "cuts": "昇順の境界値の list"
#   },
#   "戻り値": {"index": "記号の添字（0 から alphabet_size - 1）"},
#   "エラー": {},
#   "補足": ["値が境界と等しい場合は、大きい側の記号になる（b_{i-1} <= 値 < b_i の区間）"]
# }
def _symbol_for(value, cuts):
    return bisect.bisect_right(cuts, value)


# {
#   "責務": {"sax_transform": "時系列を SAX の記号列（文字列）に変換する"},
#   "処理": [
#     "系列・区分数・記号の数を検査する",
#     "系列を平均 0・標準偏差 1 に正規化する。標準偏差が 0 なら中央の記号を区分数だけ並べて返す",
#     "正規化した系列を PAA で区分数に縮約する",
#     "記号の境界値を求め、各区分平均を記号の添字に変換する",
#     "添字を a から始まる文字に変えて連結し、記号列を返す"
#   ],
#   "引数": {
#     "series": "時系列（list・tuple。要素は数値）",
#     "segments": "PAA の区分数（1 以上、系列の長さ以下）",
#     "alphabet_size": "記号の数（分割数。2 以上 10 以下）"
#   },
#   "戻り値": {"word": "記号列（長さは segments の str）"},
#   "エラー": {
#     "TypeError": "引数の型が仕様と違う（bool を含む）",
#     "ValueError": "系列が空、数値が NaN・無限大、segments が範囲外、alphabet_size が範囲外"
#   },
#   "補足": [
#     "標準偏差が 0 の系列は全体を中央の記号にする。中央の記号は、値 0 が割り当てられる記号（添字は alphabet_size // 2）",
#     "記号は 'a' から順に使う"
#   ]
# }
def sax_transform(series, segments, alphabet_size):
    # 引数の型と値を先に確かめる
    values = _check_series(series)
    _check_int(segments, "segments")
    if not (1 <= segments <= len(values)):
        raise ValueError("segments は 1 以上、系列の長さ以下である必要があります")
    _check_alphabet(alphabet_size)

    # 正規化できない（全要素が同じ）場合は、中央の記号を区分数だけ並べる
    normalized = _znormalize(values)
    if normalized is None:
        # 値 0 が割り当てられる記号と同じ添字（alphabet_size // 2）
        return _SYMBOLS[alphabet_size // 2] * segments

    # 区分平均を求め、等確率の境界値で記号に変換する
    cuts = _breakpoints(alphabet_size)
    means = _paa(normalized, segments)
    return "".join(_SYMBOLS[_symbol_for(mean, cuts)] for mean in means)


# {
#   "責務": {"sax_mindist": "同じ長さの 2 つの記号列について、元の系列の距離の下限を求める"},
#   "処理": [
#     "記号の数・元の系列の長さを検査する",
#     "2 つの記号列が同じ長さで、記号が a から alphabet_size 未満の文字だけか確かめる",
#     "各位置の記号の組について、隣接（差が 1 以下）なら 0、それ以外は境界値の差を求める",
#     "各位置の値を二乗して合計し、sqrt(series_length / 記号列の長さ) を掛けて平方根を返す"
#   ],
#   "引数": {
#     "word_a": "記号列 1（str）",
#     "word_b": "記号列 2（str）",
#     "alphabet_size": "記号の数（2 以上 10 以下）",
#     "series_length": "元の時系列の長さ（記号列の長さ以上）"
#   },
#   "戻り値": {"distance": "元の系列の距離の下限（0 以上の float）"},
#   "エラー": {
#     "TypeError": "記号列が str でない、または整数の引数が int でない",
#     "ValueError": "記号列の長さが違う・空である、記号が範囲外、alphabet_size や series_length が範囲外"
#   },
#   "補足": [
#     "同じ記号列、または隣接する記号だけからなる組の距離は 0 になる",
#     "境界値の差は、cell(r, c) = beta[max - 1] - beta[min]（|r - c| > 1 のとき）で求める"
#   ]
# }
def sax_mindist(word_a, word_b, alphabet_size, series_length):
    # 型と記号数を先に確かめる
    if not isinstance(word_a, str) or not isinstance(word_b, str):
        raise TypeError("記号列は str である必要があります")
    _check_alphabet(alphabet_size)
    _check_int(series_length, "series_length")
    if len(word_a) == 0 or len(word_a) != len(word_b):
        raise ValueError("記号列は空でなく、同じ長さである必要があります")
    if series_length < len(word_a):
        raise ValueError("series_length は記号列の長さ以上である必要があります")

    # 記号を添字に変える。範囲外の文字は ValueError
    valid = _SYMBOLS[:alphabet_size]
    indices_a = [_index_of(ch, valid) for ch in word_a]
    indices_b = [_index_of(ch, valid) for ch in word_b]

    cuts = _breakpoints(alphabet_size)
    # 各位置の距離の二乗を合計する
    total = 0.0
    for r, c in zip(indices_a, indices_b):
        total += _cell(r, c, cuts) ** 2
    # 区分あたりの長さの比で補正し、平方根を取る
    return math.sqrt(series_length / len(word_a)) * math.sqrt(total)


# {
#   "責務": {"_index_of": "記号の文字を添字に変え、許されない文字なら ValueError を送出する"},
#   "処理": [
#     "valid の中に文字があるか確かめる",
#     "あればその添字を返す。なければ ValueError を送出する"
#   ],
#   "引数": {
#     "ch": "記号の 1 文字",
#     "valid": "使える記号の文字列（例: 'abc'）"
#   },
#   "戻り値": {"index": "記号の添字"},
#   "エラー": {"ValueError": "記号が valid に無い"}
# }
def _index_of(ch, valid):
    position = valid.find(ch)
    if position < 0 or len(ch) != 1:
        raise ValueError(f"記号 {ch!r} は使える範囲にありません")
    return position


# {
#   "責務": {"_cell": "2 つの記号の添字の間の距離の下限の項を求める"},
#   "処理": [
#     "添字の差が 1 以下なら 0 を返す",
#     "そうでなければ、大きい方の境界から小さい方の境界を引いた値を返す"
#   ],
#   "引数": {
#     "r": "記号 1 の添字",
#     "c": "記号 2 の添字",
#     "cuts": "境界値の list"
#   },
#   "戻り値": {"value": "距離の項（0 以上の float）"},
#   "エラー": {},
#   "補足": ["隣接する記号は区間が接しているため、下限の項は 0 にする"]
# }
def _cell(r, c, cuts):
    low, high = min(r, c), max(r, c)
    if high - low <= 1:
        return 0.0
    # 区間 low と区間 high の間の境界は cuts[low] から cuts[high - 1] まで
    return cuts[high - 1] - cuts[low]
