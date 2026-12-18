"""金額の整数を「1,234円」の形の表記にする関数と、その表記を整数に戻す関数（標準ライブラリのみ）。

負数は半角の「-」を先頭に付けて「-1,234円」とする。小数と漢数字の読みは扱わない。
"""

import re

# 全角数字・全角の¥・全角のマイナスとハイフン類を、解析用の半角記号へ揃える対応表
_NORMALIZE_TABLE = str.maketrans({
    "０": "0", "１": "1", "２": "2", "３": "3", "４": "4",
    "５": "5", "６": "6", "７": "7", "８": "8", "９": "9",
    "￥": "¥",
    # 全角マイナス・各種ダッシュ・小さいハイフンを半角の「-」にする
    "－": "-", "−": "-", "‐": "-", "‑": "-", "‒": "-",
    "–": "-", "—": "-", "―": "-", "﹣": "-",
})

# 空白（全角の空白を含む）とカンマ（半角・全角）を取り除くための文字の集合
_DROP_PATTERN = re.compile(r"[\s,，]")

# 整形済みの表記の本体：任意の符号、任意の¥、数字、任意の「円」
_BODY_PATTERN = re.compile(r"(-?)¥?([0-9]+)円?")


# {
#   "責務": {"_require_str": "引数が str であることを確かめる"},
#   "処理": ["値が str か判定する", "str でなければ TypeError を送出する"],
#   "引数": {"value": "確かめる値"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "value が str でない"},
#   "補足": ["parse_yen の先頭で呼び、不正な型を早く知らせる"]
# }
def _require_str(value) -> None:
    # str 以外は解析の対象にできないため、ここで止める
    if not isinstance(value, str):
        raise TypeError("text は str である必要があります")


# {
#   "責務": {"format_yen": "整数の金額を「1,234円」の形の文字列にする"},
#   "処理": ["amount が bool・小数・その他の型でないか確かめる", "3 桁区切りの整数表記を作る", "末尾に「円」を付ける"],
#   "引数": {"amount": "表記にする整数の金額（負数も可）"},
#   "戻り値": {"result": "3 桁区切りの円表記の文字列（例: 1234567 → 1,234,567円、-1234 → -1,234円、0 → 0円）"},
#   "エラー": {"TypeError": "amount が int でない（bool・float・str を含む）"},
#   "補足": ["bool は int の一種だが金額ではないため TypeError にする", "桁数の上限は持たない", "負数の符号は半角の「-」"]
# }
def format_yen(amount: int) -> str:
    # bool は int の一種だが金額として扱わないため、先に止める
    if isinstance(amount, bool) or not isinstance(amount, int):
        raise TypeError("amount は int である必要があります（小数・浮動小数点数は扱えません）")
    # Python の書式指定で 3 桁区切りの整数表記を作り、末尾に「円」を付ける
    return f"{amount:,}円"


# {
#   "責務": {"parse_yen": "「1,234円」「￥1,234」「-¥1,234」などの円表記を整数にする"},
#   "処理": ["text が str か確かめる", "全角数字・全角の¥・全角のマイナス類を半角に揃える", "空白とカンマを取り除く", "¥（半角・全角を揃えた後）が全体で 1 個以下か確かめ、2 個以上なら ValueError にする", "先頭の¥を取り除き、残りを符号・任意の¥・数字・任意の「円」の並びとして読む（¥は符号の前か後の 1 か所だけ）", "数字を整数にする"],
#   "引数": {"text": "解析する円表記の文字列"},
#   "戻り値": {"result": "解析した整数（例: 「-1,234円」→ -1234）"},
#   "エラー": {"TypeError": "text が str でない", "ValueError": "整数として読めない（数字がない、小数を含む、¥が 2 個以上など）"},
#   "補足": ["円記号（¥）は符号の前か後のどちらか 1 か所だけ、または省略できる", "「¥¥1234」「¥-¥1234」は ValueError にする", "全角のマイナス類は負数の符号として扱う", "format_yen の結果を入力すると元の整数に戻る"]
# }
def parse_yen(text: str) -> int:
    # str 以外は解析できないため、ここで TypeError にする
    _require_str(text)

    # 全角数字・全角の¥・マイナス類を半角に揃える
    normalized = text.translate(_NORMALIZE_TABLE)
    # 空白とカンマは金額の本体に関係しないため取り除く
    normalized = _DROP_PATTERN.sub("", normalized)

    # 円記号は全体で 1 個までしか認めない（「¥¥1234」「¥-¥1234」を拒否する）
    if normalized.count("¥") > 1:
        raise ValueError(f"円記号は 1 個までです: {text!r}")

    # 先頭の¥は符号の前に付くことがあるため、先に取り除いて表記を簡単にする
    if normalized.startswith("¥"):
        normalized = normalized[1:]

    # 符号・¥・数字・末尾の「円」の並びとして全体が一致するか確かめる
    match = _BODY_PATTERN.fullmatch(normalized)
    if match is None:
        raise ValueError(f"円表記として読めません: {text!r}")

    # 符号の有無と数字の部分を取り出す
    sign, digits = match.group(1), match.group(2)
    # 数字部分を整数にする
    value = int(digits)
    # 符号が付いていれば負数にして返す
    return -value if sign else value
