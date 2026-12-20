"""日本語を含む文字列を URL 用のスラッグ（英小文字・数字・ハイフン）にする（標準ライブラリの unicodedata と re のみ）。

漢字・かな・記号は読みに変換せず、スラッグからは取り除く。
"""

import re
import unicodedata

# ASCII の英小文字・数字・ハイフンからなるスラッグの形（検査用）
_SLUG_PATTERN = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")

# ASCII の英小文字・数字以外が連続する並び（区切りとしてハイフン 1 つにまとめる）
_NON_ALNUM_RUN = re.compile(r"[^a-z0-9]+")

# スラッグとして許す最大の文字数
_MAX_LENGTH = 80


# {
#   "責務": {"_require_str": "引数が str であることを確かめる"},
#   "処理": ["str でなければ TypeError を送出する"],
#   "引数": {"text": "確かめる値"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "str でない"},
#   "補足": ["公開関数の先頭で呼び、不正な型を早く知らせる"]
# }
def _require_str(text) -> None:
    # str 以外（bytes や None を含む）は受け付けない
    if not isinstance(text, str):
        raise TypeError("text は str である必要があります")


# {
#   "責務": {"to_slug": "タイトルを英小文字・数字・ハイフンのスラッグにする"},
#   "処理": [
#     "str であることを確かめる",
#     "NFKC で正規化し、全角の英数字を半角にする",
#     "英字を小文字にする",
#     "ASCII の英数字以外の並びを 1 つのハイフンにまとめる",
#     "先頭と末尾のハイフンを取り除く",
#     "結果が空なら ValueError を送出する"
#   ],
#   "引数": {"text": "変換するタイトル文字列"},
#   "戻り値": {"slug": "英小文字・数字・ハイフンだけからなるスラッグ"},
#   "エラー": {
#     "TypeError": "text が str でない",
#     "ValueError": "英数字が 1 文字も残らない（漢字だけ・記号だけなど）"
#   },
#   "補足": [
#     "漢字・かなは読みに変換せず取り除く",
#     "長さの上限による切り詰めは行わない（80 文字を超えうる）"
#   ]
# }
def to_slug(text: str) -> str:
    # 型を先に確かめる
    _require_str(text)
    # 全角の英数字などを半角にする
    normalized = unicodedata.normalize("NFKC", text)
    # 英字を小文字にする
    lowered = normalized.lower()
    # ASCII の英数字以外の並びを 1 つのハイフンにする
    hyphenated = _NON_ALNUM_RUN.sub("-", lowered)
    # 先頭と末尾のハイフンを取り除く
    slug = hyphenated.strip("-")
    # 英数字が残らなければスラッグにできない
    if not slug:
        raise ValueError("text からスラッグになる英数字が取り出せません")
    return slug


# {
#   "責務": {"is_slug": "文字列がスラッグの形（英小文字・数字・ハイフン、80 文字以下）かを判定する"},
#   "処理": [
#     "str であることを確かめる",
#     "^[a-z0-9]+(-[a-z0-9]+)*$ の形に全体が合うかを調べる",
#     "80 文字以下かを調べる",
#     "両方を満たす場合だけ True を返す"
#   ],
#   "引数": {"text": "判定する文字列"},
#   "戻り値": {"result": "スラッグの形なら True、そうでなければ False"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": [
#     "空文字列は False",
#     "正規表現は fullmatch で全体を照合し、末尾の改行を許さない"
#   ]
# }
def is_slug(text: str) -> bool:
    # 型を先に確かめる
    _require_str(text)
    # 形と長さの両方を満たすときだけ True にする
    return len(text) <= _MAX_LENGTH and _SLUG_PATTERN.fullmatch(text) is not None
