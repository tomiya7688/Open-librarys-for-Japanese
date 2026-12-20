"""メールアドレスの形式の簡易検査と整形（標準ライブラリの re のみ）。

配送の確認や実在の確認はしない。形式が妥当かだけを見る。
対象は ASCII の文字だけで、全角の文字や空白を含むものは不正とする。
"""

import re

# ローカル部（@ より前）。英数字と _ + - の並びを . で区切る。先頭・末尾の . と連続する .. は含まない
_LOCAL_PART = r"[A-Za-z0-9_+\-]+(?:\.[A-Za-z0-9_+\-]+)*"

# ドメインのラベル。英数字で始まり英数字で終わり、途中に - を使える
_LABEL = r"[A-Za-z0-9](?:[A-Za-z0-9\-]*[A-Za-z0-9])?"

# ドメイン部。ラベルを . で区切り、最後のラベルは 2 文字以上の英字
_DOMAIN_PART = rf"(?:{_LABEL}\.)+[A-Za-z]{{2,}}"

# メールアドレス全体。@ は 1 つだけで、fullmatch で全体を照合する
_EMAIL_PATTERN = re.compile(rf"{_LOCAL_PART}@{_DOMAIN_PART}")


# {
#   "責務": {"is_valid_email": "文字列が妥当なメールアドレスの形式かを判定する"},
#   "処理": ["text が str でなければ TypeError を送出する", "全体を形式の規則と照合する", "一致すれば True、しなければ False を返す"],
#   "引数": {"text": "検査する文字列"},
#   "戻り値": {"result": "形式が妥当なら True、不正なら False"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": [
#     "前後の空白は除かない。空白を含むものは不正になる",
#     "全角の文字や記号（＠ など）は不正になる",
#     "実在の確認はしない。配送できるかは分からない"
#   ]
# }
def is_valid_email(text) -> bool:
    # 文字列以外は形式の検査ができないため、先に型を確かめる
    if not isinstance(text, str):
        raise TypeError("text は文字列（str）である必要があります")
    # 全体を照合する。全角や空白は ASCII の文字クラスに入らないので不正になる
    return _EMAIL_PATTERN.fullmatch(text) is not None


# {
#   "責務": {"normalize_email": "メールアドレスの前後の空白を除き、ドメイン部を小文字にして返す"},
#   "処理": [
#     "text が str でなければ TypeError を送出する",
#     "前後の空白を除く",
#     "形式が不正なら ValueError を送出する",
#     "@ で ローカル部とドメイン部に分け、ドメイン部だけを小文字にする",
#     "ローカル部とドメイン部を @ でつないで返す"
#   ],
#   "引数": {"text": "整形する文字列"},
#   "戻り値": {"result": "前後の空白を除き、ドメイン部を小文字にしたメールアドレス（str）"},
#   "エラー": {
#     "TypeError": "text が str でない",
#     "ValueError": "前後の空白を除いても形式が不正（整形できない）"
#   },
#   "補足": [
#     "ローカル部は大文字小文字を区別しうるため変えない",
#     "前後の空白は str.strip() で除く。全角空白も前後にあれば除かれる",
#     "例: normalize_email(' User.Name@Example.COM ') は 'User.Name@example.com'"
#   ]
# }
def normalize_email(text) -> str:
    # 文字列以外は整形できないため、先に型を確かめる
    if not isinstance(text, str):
        raise TypeError("text は文字列（str）である必要があります")
    # 前後の空白を除く
    stripped = text.strip()
    # 形式が不正なら整形しても意味がないため ValueError にする
    if not is_valid_email(stripped):
        raise ValueError("text はメールアドレスの形式として不正です")
    # 形式の検査で @ が 1 つだけと確かめ済みなので、@ で 2 つに分けられる
    local_part, domain_part = stripped.split("@", 1)
    # ドメイン部だけを小文字にする（ドメインは ASCII の英数字だけなので小文字化しても安全）
    return f"{local_part}@{domain_part.lower()}"
