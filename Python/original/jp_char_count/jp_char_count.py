"""文字数と、全角・半角の幅別文字数を数える（標準ライブラリのみ）。

文字数はコードポイント単位で数える。改行は常に数えず、空白・タブ・全角の空白は
count_characters の count_spaces で切り替える。全角の判定は jp_truncate の簡易表と同じ範囲を使う。
"""

# 改行（\r と \n）。count_characters と count_width のどちらでも数えない
_NEWLINES = frozenset("\r\n")

# 半角の空白とタブ。count_characters は count_spaces が True のときだけ数える
_HALF_SPACES = frozenset(" \t")

# 全角の空白（U+3000）。全角として扱い、count_characters は count_spaces で切り替える
_FULL_SPACE = "\u3000"

# 全角の判定に使う範囲の表（開始, 終了）。両端を含む。jp_truncate の簡易表と同じ
_FULL_WIDTH_RANGES = (
    (0x1100, 0x115F),
    (0x2E80, 0xA4CF),
    (0xAC00, 0xD7A3),
    (0xF900, 0xFAFF),
    (0xFE30, 0xFE4F),
    (0xFF00, 0xFF60),
    (0xFFE0, 0xFFE6),
    (0x20000, 0x3FFFD),
)

# 範囲に入るが全角にしない文字（U+303F は半角として扱う）
_HALF_EXCEPTION = 0x303F


# {
#   "責務": {"_require_text": "引数が str であることを確かめる"},
#   "処理": ["str でなければ TypeError を送出する"],
#   "引数": {"text": "確かめる値"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "str でない"},
#   "補足": ["公開関数の先頭で呼び、不正な入力を早く知らせる"]
# }
def _require_text(text) -> None:
    # str 以外（bytes を含む）は受け付けない
    if not isinstance(text, str):
        raise TypeError("text は文字列（str）である必要があります")


# {
#   "責務": {"_is_full_width": "1 文字が全角なら True を返す"},
#   "処理": ["U+3000 なら全角とする", "U+303F なら半角とする", "簡易表の範囲に入れば全角とする", "それ以外は半角とする"],
#   "引数": {"ch": "判定する 1 文字（1 コードポイントの str）"},
#   "戻り値": {"result": "全角なら True、半角なら False"},
#   "補足": ["改行・空白の除外は呼び出し元で行う", "範囲は jp_truncate の簡易表と同じ"]
# }
def _is_full_width(ch: str) -> bool:
    # コードポイントの数値で判定する
    cp = ord(ch)
    # 全角の空白は全角として扱う
    if cp == 0x3000:
        return True
    # U+303F は範囲に入るが半角にする
    if cp == _HALF_EXCEPTION:
        return False
    # 簡易表の範囲のどれかに入れば全角
    for start, end in _FULL_WIDTH_RANGES:
        if start <= cp <= end:
            return True
    return False


# {
#   "責務": {"count_characters": "改行を除いた文字数（コードポイント単位）を返す"},
#   "処理": ["text が str か検査する", "1 文字ずつ見て、改行は数えない", "空白・タブ・全角の空白は count_spaces が True のときだけ数える", "残りを数えて返す"],
#   "引数": {
#     "text": "数える文字列",
#     "count_spaces": "True なら半角の空白・タブと全角の空白（U+3000）を数える。省略時は False"
#   },
#   "戻り値": {"result": "文字数（int）"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["改行（\\r と \\n）は count_spaces に関係なく常に数えない", "例: count_characters(\"あいう abc\") は 6"]
# }
def count_characters(text, count_spaces=False) -> int:
    # 入力を検査してから数える
    _require_text(text)
    # 数えた文字数
    count = 0
    for ch in text:
        # 改行は常に数えない
        if ch in _NEWLINES:
            continue
        # 空白・タブ・全角の空白は、count_spaces が False なら数えない
        if ch in _HALF_SPACES or ch == _FULL_SPACE:
            if not count_spaces:
                continue
        count += 1
    return count


# {
#   "責務": {"count_width": "全角と半角の文字数を (全角, 半角) のタプルで返す"},
#   "処理": ["text が str か検査する", "改行と半角の空白・タブは数えない", "全角の判定に従って全角と半角に振り分ける", "(全角の数, 半角の数) を返す"],
#   "引数": {"text": "数える文字列"},
#   "戻り値": {"result": "(全角の数, 半角の数) のタプル。どちらも int"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["U+3000 は全角として数える", "count_spaces が無いため、半角の空白とタブは数えない", "例: count_width(\"あいう abc\") は (3, 3)"]
# }
def count_width(text) -> tuple:
    # 入力を検査してから数える
    _require_text(text)
    # 全角と半角の数
    full = 0
    half = 0
    for ch in text:
        # 改行・半角の空白・タブは、全角にも半角にも数えない
        if ch in _NEWLINES or ch in _HALF_SPACES:
            continue
        # 全角の判定に従って振り分ける
        if _is_full_width(ch):
            full += 1
        else:
            half += 1
    return (full, half)
