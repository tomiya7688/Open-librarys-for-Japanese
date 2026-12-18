"""日本の郵便番号（7 桁）の検査と整形をする関数群（標準ライブラリのみ）。"""

import re

# 先頭に付くことがある記号「〒」（U+3012）
_POSTAL_MARK = "\u3012"

# 取り除くハイフン類（ASCII のハイフン、全角のハイフン－、長音記号ー、ハイフン‐、ダッシュ―）
_HYPHENS = "-\uFF0D\u30FC\u2010\u2015"

# 全角数字（U+FF10〜U+FF19）と半角数字（U+0030〜U+0039）の差
_FULLWIDTH_DIGIT_OFFSET = 0xFEE0

# 全角数字を半角にする str.translate 用の表
_DIGIT_TABLE = {code: code - _FULLWIDTH_DIGIT_OFFSET for code in range(0xFF10, 0xFF1A)}

# 郵便番号の桁数
_POSTAL_LENGTH = 7

# 全て 0 の番号（妥当としない）
_ALL_ZERO = "0" * _POSTAL_LENGTH

# 7 桁の半角数字だけからなる文字列
_DIGITS_ONLY = re.compile(r"[0-9]{7}")


# {
#   "責務": {"_require_str": "引数が str であることを確かめる"},
#   "処理": ["値が str か判定する", "str でなければ TypeError を送出する"],
#   "引数": {"value": "確かめる値"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "value が str でない"},
#   "補足": ["公開関数の先頭で呼び、不正な型を早く知らせる"]
# }
def _require_str(value) -> None:
    # str 以外は整形の対象にできないため、ここで止める
    if not isinstance(value, str):
        raise TypeError("text は str である必要があります")


# {
#   "責務": {"_clean": "空白・〒・ハイフン類を取り除き、全角数字を半角にする"},
#   "処理": ["空白（半角・全角）を取り除く", "先頭の〒を取り除く", "ハイフン類を取り除く", "全角数字を半角数字にする"],
#   "引数": {"text": "整形前の文字列"},
#   "戻り値": {"result": "記号と空白を除き、数字の並びだけにそろえた文字列（桁数の検査はしない）"},
#   "補足": ["〒は先頭の1文字だけを対象にする", "英字などはそのまま残すため、後の検査で弾かれる"]
# }
def _clean(text: str) -> str:
    # 空白（半角・全角の両方）を取り除く
    s = "".join(ch for ch in text if not ch.isspace())
    # 先頭の〒だけを取り除く（途中の〒は残し、後の検査で弾く）
    if s.startswith(_POSTAL_MARK):
        s = s[1:]
    # ハイフン類を取り除く
    s = "".join(ch for ch in s if ch not in _HYPHENS)
    # 全角数字を半角数字にする
    return s.translate(_DIGIT_TABLE)


# {
#   "責務": {"normalize": "郵便番号の表記を揃え、7 桁の半角数字にする"},
#   "処理": ["text が str か確かめる", "_clean で記号と空白を取り除く", "7 桁の半角数字か確かめる", "数字の文字列を返す"],
#   "引数": {"text": "郵便番号の入力（〒・全角数字・ハイフン・空白を含んでよい）"},
#   "戻り値": {"result": "7 桁の半角数字だけからなる文字列（例: 1234567）"},
#   "エラー": {
#     "TypeError": "text が str でない",
#     "ValueError": "取り除いた後に 7 桁の半角数字にならない（桁数違い・英字を含む等）"
#   },
#   "補足": ["000-0000 のような全て 0 の番号もここでは通す（妥当かどうかは is_valid で判定する）", "住所との対応は確かめない"]
# }
def normalize(text: str) -> str:
    # 公開関数の先頭で型を確かめる
    _require_str(text)
    # 記号と空白を取り除き、全角数字を半角にする
    cleaned = _clean(text)
    # 7 桁の半角数字でなければ整形できないため ValueError にする
    if _DIGITS_ONLY.fullmatch(cleaned) is None:
        raise ValueError("郵便番号は 7 桁の数字である必要があります")
    return cleaned


# {
#   "責務": {"is_valid": "郵便番号として妥当かを判定する"},
#   "処理": ["text が str か確かめる", "normalize で 7 桁の数字にできるか調べる", "全て 0 の番号でないか調べる", "判定結果を返す"],
#   "引数": {"text": "郵便番号の入力"},
#   "戻り値": {"result": "妥当なら True、整形できない・全て 0 の番号なら False"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["住所との対応（実在）は確かめない", "整形の失敗は ValueError を捕まえて False にする"]
# }
def is_valid(text: str) -> bool:
    # 公開関数の先頭で型を確かめる
    _require_str(text)
    try:
        # 7 桁の数字にできなければ妥当でない
        digits = normalize(text)
    except ValueError:
        return False
    # 全て 0 の番号は妥当としない
    return digits != _ALL_ZERO


# {
#   "責務": {"format_postal": "郵便番号を「123-4567」の形にする"},
#   "処理": ["text が str か確かめる", "normalize で 7 桁の数字にする", "全て 0 の番号を弾く", "3 桁目の後に「-」を入れて返す"],
#   "引数": {"text": "郵便番号の入力（〒・全角数字・ハイフン・空白を含んでよい）"},
#   "戻り値": {"result": "「123-4567」の形の文字列"},
#   "エラー": {
#     "TypeError": "text が str でない",
#     "ValueError": "整形できない、または全て 0 の番号"
#   },
#   "補足": ["入力の表記に関わらず、出力は常に「3 桁-4 桁」の形になる"]
# }
def format_postal(text: str) -> str:
    # 公開関数の先頭で型を確かめる
    _require_str(text)
    # 7 桁の数字にする（整形できなければ ValueError がそのまま伝わる）
    digits = normalize(text)
    # 全て 0 の番号は妥当でないため表記も作らない
    if digits == _ALL_ZERO:
        raise ValueError("全て 0 の郵便番号は妥当ではありません")
    # 上の3桁と下の4桁の間に「-」を入れる
    return digits[:3] + "-" + digits[3:]
