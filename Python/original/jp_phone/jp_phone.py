"""日本の電話番号の正規化・妥当性確認・整形を行う関数群（標準ライブラリのみ）。

桁数と先頭の規則だけで判定し、市外局番の実在は確かめない。
"""

# 全角数字・全角のプラス記号を半角にし、ハイフン類と空白を削除する str.translate 用の表
# 対応: ０〜９（U+FF10〜U+FF19）、＋（U+FF0B）
# 削除: － ー ‐ ― - と半角・全角の空白
_CLEAN_TABLE = str.maketrans(
    "０１２３４５６７８９＋",
    "0123456789+",
    "－ー‐―- \u3000",
)

# 数字として認める半角の文字（str.isdigit は他の文字も通すため使わない）
_DIGITS = "0123456789"

# 携帯・PHS の先頭 3 桁（これらは 11 桁、それ以外の国内番号は 10 桁）
_MOBILE_PREFIXES = ("070", "080", "090")

# 国番号（日本）
_COUNTRY_CODE = "81"


# {
#   "責務": {"_require_str": "引数が str であることを確かめる"},
#   "処理": ["値が str か判定する", "str でなければ TypeError を送出する"],
#   "引数": {"value": "確かめる値"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "value が str でない"},
#   "補足": ["公開関数の先頭で呼び、不正な型を早く知らせる"]
# }
def _require_str(value) -> None:
    # str 以外は処理の対象にできないため、ここで止める
    if not isinstance(value, str):
        raise TypeError("text は str である必要があります")


# {
#   "責務": {"_is_digits_only": "文字列が半角数字だけで、空でないかを判定する"},
#   "処理": ["空文字でないか確かめる", "すべての文字が半角数字か確かめる"],
#   "引数": {"digits": "判定する文字列"},
#   "戻り値": {"result": "半角数字だけの空でない文字列なら True、それ以外は False"},
#   "補足": ["全角数字や記号が残っていれば False になる"]
# }
def _is_digits_only(digits: str) -> bool:
    # 空文字は電話番号にならないため除外する
    if digits == "":
        return False
    # 1 文字ずつ半角数字の集合に含まれるか確かめる
    return all(char in _DIGITS for char in digits)


# {
#   "責務": {"_is_valid_digits": "半角数字だけの文字列が国内の電話番号の桁数と先頭の規則に合うかを判定する"},
#   "処理": ["数字だけか確かめる", "先頭が 0 か確かめる", "携帯・PHS は 11 桁、それ以外は 10 桁か確かめる"],
#   "引数": {"digits": "正規化済みの文字列"},
#   "戻り値": {"result": "国内の電話番号として妥当なら True、それ以外は False"},
#   "補足": ["0120 などのフリーダイヤルは、桁数だけで妥当とする（市外局番の実在は確かめない）", "0800 は先頭 3 桁が 080 のため、携帯・PHS と同じく 11 桁で判定する"]
# }
def _is_valid_digits(digits: str) -> bool:
    # 数字以外が残っていれば妥当でない
    if not _is_digits_only(digits):
        return False
    # 国内表記は必ず 0 で始まる
    if not digits.startswith("0"):
        return False
    # 携帯・PHS は 11 桁、それ以外は 10 桁
    if digits[:3] in _MOBILE_PREFIXES:
        return len(digits) == 11
    return len(digits) == 10


# {
#   "責務": {"_digits_or_error": "整形の前に、正規化した国内表記が妥当かを確かめて数字列を返す"},
#   "処理": ["normalize で正規化する", "妥当でなければ ValueError を送出する", "妥当な数字列を返す"],
#   "引数": {"text": "確かめる電話番号の文字列"},
#   "戻り値": {"result": "妥当な国内表記の数字列（先頭 0）"},
#   "エラー": {"ValueError": "数字以外の文字が残る、または桁数や先頭の規則に合わない"},
#   "補足": ["整形関数が共通して使う。str 以外は normalize が TypeError を送出する"]
# }
def _digits_or_error(text: str) -> str:
    # 全角・ハイフン・空白・+81 を取り除き、国内表記の形に戻す
    digits = normalize(text)
    # 妥当でなければ整形できないため止める
    if not _is_valid_digits(digits):
        raise ValueError("電話番号として妥当な形式ではありません")
    return digits


# {
#   "責務": {"_group_domestic": "妥当な国内表記の数字列を、ハイフンで区切った文字列にする"},
#   "処理": ["11 桁なら 3-4-4 で区切る", "10 桁なら 2-4-4 で区切る"],
#   "引数": {"digits": "妥当な国内表記の数字列（先頭 0、10 桁または 11 桁）"},
#   "戻り値": {"result": "ハイフンで区切った国内表記"},
#   "補足": ["区切りは桁の位置による固定の規則で、市外局番ごとの実際の区切りとは異なる場合がある"]
# }
def _group_domestic(digits: str) -> str:
    # 携帯・PHS の 11 桁は 3-4-4 で区切る（例: 090-1234-5678）
    if len(digits) == 11:
        return f"{digits[:3]}-{digits[3:7]}-{digits[7:]}"
    # 固定電話などの 10 桁は 2-4-4 で区切る（例: 03-1234-5678）
    return f"{digits[:2]}-{digits[2:6]}-{digits[6:]}"


# {
#   "責務": {"normalize": "電話番号の表記ゆれを取り除き、国内表記の数字列にする"},
#   "処理": ["text が str か確かめる", "全角数字を半角にし、＋を + にする", "ハイフン類と空白を削除する", "先頭が +81 または 81 なら 0 に置き換えて国内表記に戻す"],
#   "引数": {"text": "正規化する電話番号の文字列"},
#   "戻り値": {"result": "正規化した文字列。数字以外の文字が残る場合はそのまま残す"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["数字以外の文字は削除も検査もしない。妥当かは is_valid で確かめる", "+81 の後に続く 0（例: +81 (0)3）は扱わず、そのまま 00 になる"]
# }
def normalize(text: str) -> str:
    # 型を確かめてから、全角数字・ハイフン・空白を変換・削除する
    _require_str(text)
    cleaned = text.translate(_CLEAN_TABLE)
    # 国際表記（+81 または 81）は、先頭の国番号を 0 に置き換えて国内表記に戻す
    if cleaned.startswith("+" + _COUNTRY_CODE):
        return "0" + cleaned[len("+" + _COUNTRY_CODE):]
    if cleaned.startswith(_COUNTRY_CODE):
        return "0" + cleaned[len(_COUNTRY_CODE):]
    return cleaned


# {
#   "責務": {"is_valid": "電話番号が国内の電話番号として桁数と先頭の規則に合うかを判定する"},
#   "処理": ["normalize で正規化する", "数字だけで先頭が 0 か確かめる", "携帯・PHS は 11 桁、それ以外は 10 桁か確かめる"],
#   "引数": {"text": "判定する電話番号の文字列"},
#   "戻り値": {"result": "妥当なら True、数字以外や桁数・先頭の規則に合わない場合や空文字は False"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["市外局番の実在は確かめない", "0120 などのフリーダイヤルは桁数だけで妥当とする", "0800 は 080 の規則により 11 桁で判定する"]
# }
def is_valid(text: str) -> bool:
    # 正規化してから、数字・先頭・桁数の規則で判定する
    return _is_valid_digits(normalize(text))


# {
#   "責務": {"format_domestic": "電話番号をハイフンで区切った国内表記にする"},
#   "処理": ["_digits_or_error で正規化と妥当性の確認をする", "桁数に応じてハイフンで区切る"],
#   "引数": {"text": "整形する電話番号の文字列（全角・ハイフン・+81 表記も可）"},
#   "戻り値": {"result": "例: 「03-1234-5678」「090-1234-5678」"},
#   "エラー": {"ValueError": "数字以外の文字が残る、または妥当な電話番号でない", "TypeError": "text が str でない"},
#   "補足": ["区切りは桁の位置による固定の規則（市外局番ごとの実際の区切りとは異なる場合がある）"]
# }
def format_domestic(text: str) -> str:
    # 妥当な国内表記の数字列を取り出し、ハイフンで区切る
    return _group_domestic(_digits_or_error(text))


# {
#   "責務": {"format_international": "電話番号を国番号付きの国際表記にする"},
#   "処理": ["format_domestic で国内表記にする", "先頭の 0 を外して +81- を付ける"],
#   "引数": {"text": "整形する電話番号の文字列（全角・ハイフン・+81 表記も可）"},
#   "戻り値": {"result": "例: 「+81-3-1234-5678」「+81-90-1234-5678」"},
#   "エラー": {"ValueError": "数字以外の文字が残る、または妥当な電話番号でない", "TypeError": "text が str でない"},
#   "補足": ["国内表記の先頭の 0 だけを +81 に置き換える"]
# }
def format_international(text: str) -> str:
    # 国内表記の先頭 0 を除き、国番号を付けて返す
    domestic = format_domestic(text)
    return "+81-" + domestic[1:]
