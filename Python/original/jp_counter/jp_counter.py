"""名詞に合う助数詞を返し、数と組み合わせる（標準ライブラリのみ）。

名詞と助数詞は同じ字の表で対応づける。数は int（bool を除く）の 0 以上の整数だけを受け付ける。
特別な読み（一人・二人など）は扱わず、数は半角の数字のまま助数詞を続ける。
"""

# 名詞から助数詞への対応表（名詞と助数詞が同じ字の表）
_COUNTERS = {
    "人": "人",
    "本": "本",
    "枚": "枚",
    "匹": "匹",
    "台": "台",
    "冊": "冊",
    "個": "個",
    "杯": "杯",
    "足": "足",
    "軒": "軒",
}


# {
#   "責務": {"counter_for": "名詞に対応する助数詞を返す"},
#   "処理": ["noun が str でなければ TypeError を送出する", "表にない名詞なら ValueError を送出する", "表から対応する助数詞を取り出して返す"],
#   "引数": {"noun": "助数詞を調べる名詞（str）"},
#   "戻り値": {"counter": "名詞に対応する助数詞（str）"},
#   "エラー": {"TypeError": "noun が str でない", "ValueError": "表にない名詞"},
#   "補足": ["表は 人・本・枚・匹・台・冊・個・杯・足・軒 の10種類", "特別な読み（一人・二人など）は扱わない"]
# }
def counter_for(noun: str) -> str:
    # str 以外は名詞として扱えないので、先に型を確かめる
    if not isinstance(noun, str):
        raise TypeError("noun は str である必要があります")
    # 表にない名詞は対応する助数詞がないので ValueError にする
    if noun not in _COUNTERS:
        raise ValueError("表にない名詞です: " + noun)
    # 表から助数詞を取り出す
    return _COUNTERS[noun]


# {
#   "責務": {"format_count": "数（半角）と名詞に合う助数詞を続けた文字列を返す"},
#   "処理": ["number が bool または int 以外なら TypeError を送出する", "number が負なら ValueError を送出する", "counter_for で noun の助数詞を求める", "数を半角の文字列にして助数詞を続ける"],
#   "引数": {
#     "number": "数える個数（0 以上の int）",
#     "noun": "数える名詞（str）。検査は counter_for に任せる"
#   },
#   "戻り値": {"text": "数と助数詞を続けた文字列（例: 3冊）"},
#   "エラー": {
#     "TypeError": "number が bool または int でない。noun が str でない",
#     "ValueError": "number が負の値。noun が表にない名詞"
#   },
#   "補足": ["数は半角の数字のまま書く（例: 3冊）", "特別な読み（一人・二人など）は扱わない"]
# }
def format_count(number: int, noun: str) -> str:
    # bool は int の一種だが、個数としては受け付けない
    if isinstance(number, bool) or not isinstance(number, int):
        raise TypeError("number は int である必要があります")
    # 個数は負にならない
    if number < 0:
        raise ValueError("number は 0 以上である必要があります")
    # 助数詞の求め方と名詞の検査は counter_for に任せる
    counter = counter_for(noun)
    # 数を半角の数字のまま、助数詞を続ける
    return str(number) + counter
