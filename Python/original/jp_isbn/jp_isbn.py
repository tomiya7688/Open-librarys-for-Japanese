"""ISBN（国際標準図書番号）の検査と ISBN-10・ISBN-13 の相互変換（標準ライブラリのみ）。

入力は str で受け取る。ハイフン（-）と空白を取り除き、英字の x は大文字の X に直してから検査する。
日本の出版物は ISBN-13 の接頭辞 978-4 で判定する。
"""

# 数字として認める文字（str.isdigit は全角数字なども通すため使わない）
_DIGITS = "0123456789"

# ISBN-10 の先頭 9 桁に掛ける重み（10 から 2）
_ISBN10_WEIGHTS = (10, 9, 8, 7, 6, 5, 4, 3, 2)

# ISBN-13 の接頭辞（978 と 979）
_PREFIX_978 = "978"

# 日本の出版物の接頭辞（978-4）
_PREFIX_JAPAN = "9784"


# {
#   "責務": {"_normalize": "入力文字列からハイフンと空白を取り除き、英字 x を X に直す"},
#   "処理": ["str でなければ TypeError を送出する", "ハイフンと空白を除く", "小文字の x を大文字の X に直す"],
#   "引数": {"text": "正規化する入力文字列"},
#   "戻り値": {"result": "正規化した文字列"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["他の文字は変えない。桁数や数字かどうかは呼び出し元で検査する"]
# }
def _normalize(text) -> str:
    # 入力は必ず str である必要がある
    if not isinstance(text, str):
        raise TypeError("入力は str である必要があります")
    # ハイフンと空白を除き、x だけ大文字の X に直す
    chars = []
    for ch in text:
        if ch == "-" or ch.isspace():
            continue
        chars.append("X" if ch == "x" else ch)
    return "".join(chars)


# {
#   "責務": {"_is_digits": "文字列がすべて ASCII の数字 0 から 9 であるかを調べる"},
#   "処理": ["文字列の各文字が 0 から 9 のどれかを確かめる"],
#   "引数": {"s": "調べる文字列"},
#   "戻り値": {"result": "すべて数字なら True、それ以外は False（空文字列も False）"},
#   "補足": ["全角数字や他の Unicode の数字は数字として扱わない"]
# }
def _is_digits(s: str) -> bool:
    # 空文字列は数字の列とみなさない
    if s == "":
        return False
    # 1 文字でも数字でない文字があれば False
    for ch in s:
        if ch not in _DIGITS:
            return False
    return True


# {
#   "責務": {"_isbn10_check_char": "ISBN-10 の先頭 9 桁から検査数字の文字（0 から 9、または X）を求める"},
#   "処理": ["重み 10 から 2 を掛けた和を求める", "和を 11 で割った余りを出す", "(11 - 余り) % 11 を求める", "10 なら X、それ以外は数字にする"],
#   "引数": {"nine_digits": "先頭 9 桁の数字（検査済みであること）"},
#   "戻り値": {"result": "検査数字の 1 文字（0 から 9、または X）"},
#   "補足": ["余り 0 の検査数字は 0、余り 1 の検査数字は X になる"]
# }
def _isbn10_check_char(nine_digits: str) -> str:
    # 重み付きの和を求める
    total = 0
    for ch, weight in zip(nine_digits, _ISBN10_WEIGHTS):
        total += int(ch) * weight
    # 検査数字を求める（11 で割った余りから補数を取る）
    value = (11 - total % 11) % 11
    # 10 は X で表す
    if value == 10:
        return "X"
    return str(value)


# {
#   "責務": {"_isbn13_check_value": "ISBN-13 の先頭 12 桁から検査数字（0 から 9）を求める"},
#   "処理": ["奇数位置に 1、偶数位置に 3 を掛けた和を求める", "和を 10 で割った余りから検査数字を求める"],
#   "引数": {"twelve_digits": "先頭 12 桁の数字（検査済みであること）"},
#   "戻り値": {"result": "検査数字（0 から 9 の int）"},
#   "補足": ["先頭の桁は重み 1、次の桁は重み 3 と交互に掛ける"]
# }
def _isbn13_check_value(twelve_digits: str) -> int:
    # 1 と 3 を交互に掛けた和を求める
    total = 0
    for index, ch in enumerate(twelve_digits):
        weight = 1 if index % 2 == 0 else 3
        total += int(ch) * weight
    # 10 の補数を 10 で割った余りにして検査数字にする
    return (10 - total % 10) % 10


# {
#   "責務": {"_is_valid_isbn10": "正規化済みの文字列が正しい ISBN-10 かを調べる"},
#   "処理": ["長さが 10 で先頭 9 桁が数字かを確かめる", "最後の 1 文字が数字または X かを確かめる", "計算した検査数字と一致するかを比べる"],
#   "引数": {"s": "正規化済みの文字列"},
#   "戻り値": {"result": "正しい ISBN-10 なら True、それ以外は False"},
#   "補足": ["例外は送出せず、不正な形式は False になる"]
# }
def _is_valid_isbn10(s: str) -> bool:
    # 桁数が違えば不正
    if len(s) != 10:
        return False
    # 先頭 9 桁は数字である必要がある
    if not _is_digits(s[:9]):
        return False
    # 検査数字は数字か X
    if s[9] != "X" and s[9] not in _DIGITS:
        return False
    # 計算した検査数字と比べる
    return _isbn10_check_char(s[:9]) == s[9]


# {
#   "責務": {"_is_valid_isbn13": "正規化済みの文字列が正しい ISBN-13 かを調べる"},
#   "処理": ["長さが 13 で全体が数字かを確かめる", "先頭 12 桁から検査数字を求める", "13 桁目と一致するかを比べる"],
#   "引数": {"s": "正規化済みの文字列"},
#   "戻り値": {"result": "正しい ISBN-13 なら True、それ以外は False"},
#   "補足": ["例外は送出せず、不正な形式は False になる"]
# }
def _is_valid_isbn13(s: str) -> bool:
    # 桁数が違う、または数字でなければ不正
    if len(s) != 13 or not _is_digits(s):
        return False
    # 先頭 12 桁から求めた検査数字と 13 桁目を比べる
    return _isbn13_check_value(s[:12]) == int(s[12])


# {
#   "責務": {"is_valid_isbn": "文字列が ISBN-10 または ISBN-13 として正しいかを調べる"},
#   "処理": ["ハイフンと空白を取り除き、x を X に直す", "長さが 10 なら ISBN-10 として検査する", "長さが 13 なら ISBN-13 として検査する", "それ以外は不正とする"],
#   "引数": {"text": "検査する ISBN の文字列（ハイフン・空白を含んでもよい）"},
#   "戻り値": {"result": "正しければ True、それ以外は False"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["形式の誤りでは例外を送出せず False を返す"]
# }
def is_valid_isbn(text) -> bool:
    # 正規化してから桁数で ISBN-10 か ISBN-13 かを分ける
    s = _normalize(text)
    if len(s) == 10:
        return _is_valid_isbn10(s)
    if len(s) == 13:
        return _is_valid_isbn13(s)
    return False


# {
#   "責務": {"isbn13_check_digit": "ISBN-13 の先頭 12 桁から検査数字を求める"},
#   "処理": ["str であることを確かめ、ハイフンと空白を取り除く", "12 桁の数字であることを確かめる", "重み 1 と 3 の和から検査数字を求める"],
#   "引数": {"first12": "ISBN-13 の先頭 12 桁（数字 12 桁の文字列）"},
#   "戻り値": {"result": "検査数字（0 から 9 の int）"},
#   "エラー": {
#     "TypeError": "first12 が str でない",
#     "ValueError": "桁数が 12 でない、または数字以外を含む"
#   },
#   "補足": ["ハイフンや空白は取り除いてから検査するため、978-0-306-40615 も受け付ける"]
# }
def isbn13_check_digit(first12) -> int:
    # 入力を正規化して桁と数字を確かめる
    s = _normalize(first12)
    if len(s) != 12 or not _is_digits(s):
        raise ValueError("first12 は数字 12 桁である必要があります")
    # 検査数字を求める
    return _isbn13_check_value(s)


# {
#   "責務": {"to_isbn13": "正しい ISBN-10 を 978 で始まるハイフンなしの ISBN-13 に変換する"},
#   "処理": ["str であることを確かめ、正規化する", "正しい ISBN-10 かを確かめる", "978 と先頭 9 桁を並べる", "新しい検査数字を付けて返す"],
#   "引数": {"isbn10": "変換する ISBN-10（ハイフン・空白を含んでもよい）"},
#   "戻り値": {"result": "ISBN-13 の文字列（13 桁、ハイフンなし）"},
#   "エラー": {
#     "TypeError": "isbn10 が str でない",
#     "ValueError": "正しい ISBN-10 でない"
#   },
#   "補足": ["出力の検査数字は 978 を付けた後の規則で求め直す", "例: 0306406152 は 9780306406157 になる"]
# }
def to_isbn13(isbn10) -> str:
    # 正規化して正しい ISBN-10 かを確かめる
    s = _normalize(isbn10)
    if not _is_valid_isbn10(s):
        raise ValueError("isbn10 は正しい ISBN-10 である必要があります")
    # 978 と先頭 9 桁を並べ、新しい検査数字を付ける
    body = _PREFIX_978 + s[:9]
    return body + str(_isbn13_check_value(body))


# {
#   "責務": {"to_isbn10": "978 で始まる正しい ISBN-13 を ISBN-10 に変換する"},
#   "処理": ["str であることを確かめ、正規化する", "正しい ISBN-13 かを確かめる", "978 で始まるかを確かめる", "978 を除いた先頭 9 桁から ISBN-10 の検査数字を求める"],
#   "引数": {"isbn13": "変換する ISBN-13（ハイフン・空白を含んでもよい）"},
#   "戻り値": {"result": "ISBN-10 の文字列（10 桁、ハイフンなし。検査数字が X の場合あり）"},
#   "エラー": {
#     "TypeError": "isbn13 が str でない",
#     "ValueError": "正しい ISBN-13 でない、または 979 で始まる"
#   },
#   "補足": ["979 で始まる ISBN-13 は ISBN-10 に対応しないため変換しない", "例: 9780306406157 は 0306406152 になる"]
# }
def to_isbn10(isbn13) -> str:
    # 正規化して正しい ISBN-13 かを確かめる
    s = _normalize(isbn13)
    if not _is_valid_isbn13(s):
        raise ValueError("isbn13 は正しい ISBN-13 である必要があります")
    # 978 で始まるものだけ変換する
    if not s.startswith(_PREFIX_978):
        raise ValueError("isbn13 は 978 で始まる必要があります")
    # 978 を除いた先頭 9 桁に ISBN-10 の検査数字を付ける
    body = s[3:12]
    return body + _isbn10_check_char(body)


# {
#   "責務": {"is_japanese_isbn": "文字列が日本の出版物（978-4 で始まる正しい ISBN-13）かを調べる"},
#   "処理": ["ハイフンと空白を取り除き、x を X に直す", "正しい ISBN-13 かを確かめる", "978-4 で始まるかを確かめる"],
#   "引数": {"text": "検査する ISBN の文字列（ハイフン・空白を含んでもよい）"},
#   "戻り値": {"result": "正しい ISBN-13 で 978-4 で始まれば True、それ以外は False"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["ISBN-10 は対象外のため False になる（変換してから判定はしない）", "形式の誤りでは例外を送出せず False を返す"]
# }
def is_japanese_isbn(text) -> bool:
    # 正規化して ISBN-13 として正しいかを確かめる
    s = _normalize(text)
    if not _is_valid_isbn13(s):
        return False
    # 978-4 で始まるものだけ日本の出版物とみなす
    return s.startswith(_PREFIX_JAPAN)
