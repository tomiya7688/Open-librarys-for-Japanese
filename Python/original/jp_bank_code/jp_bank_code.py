"""全国銀行協会の金融機関コード（4 桁）と支店コード（3 桁）の形式を検査し、表記を整える（標準ライブラリのみ）。

金融機関の一覧（マスタ）は持たず、形式の判定だけを行う。
前後の空白を取り除き、全角の数字（０〜９）を半角に直してから判定する。
"""

# 全角の数字（U+FF10〜U+FF19）から半角の数字への変換表
_FULLWIDTH_TO_HALF = {ord(chr(0xFF10 + i)): str(i) for i in range(10)}

# 数字として認める半角の文字（'0'〜'9' だけ。str.isdecimal() は他言語の数字も通すため使わない）
_HALF_DIGITS = "0123456789"

# 金融機関コードの桁数
_BANK_CODE_LENGTH = 4

# 支店コードの桁数
_BRANCH_CODE_LENGTH = 3


# {
#   "責務": {"_prepare_code": "入力を検査用の文字列に直す（前後の空白を除き、全角数字を半角にする）"},
#   "処理": ["str でなければ TypeError を送出する", "前後の空白を strip で取り除く", "全角数字を半角数字に変換する"],
#   "引数": {"code": "整形する入力値"},
#   "戻り値": {"result": "空白を除き全角数字を半角にした文字列"},
#   "エラー": {"TypeError": "入力が str でない"},
#   "補足": ["途中の空白やハイフンは取り除かない。桁数の 0 埋めもしない"]
# }
def _prepare_code(code) -> str:
    # str 以外は受け付けない
    if not isinstance(code, str):
        raise TypeError("code は文字列（str）である必要があります")
    # 前後の空白を取り除き、全角数字を半角に直す
    return code.strip().translate(_FULLWIDTH_TO_HALF)


# {
#   "責務": {"_is_digits_of_length": "文字列が指定の桁数の半角数字（'0'〜'9'）だけからなるかを確かめる"},
#   "処理": ["桁数が一致するかを確かめる", "すべての文字が '0'〜'9' の範囲かを確かめる"],
#   "引数": {
#     "text": "確かめる文字列（前処理済み）",
#     "length": "期待する桁数"
#   },
#   "戻り値": {"result": "桁数が一致し、すべてが半角数字なら True、それ以外は False"},
#   "補足": ["空文字列は length が 0 の場合を除き False になる"]
# }
def _is_digits_of_length(text: str, length: int) -> bool:
    # 桁数が違えば数字の中身を見るまでもなく不正
    if len(text) != length:
        return False
    # 1 文字ずつ '0'〜'9' の範囲にあるかを確かめる
    for ch in text:
        if ch not in _HALF_DIGITS:
            return False
    return True


# {
#   "責務": {"normalize_bank_code": "金融機関コードを数字 4 桁の半角文字列に整える"},
#   "処理": ["前処理で空白除去と全角数字の半角化をする", "数字 4 桁か確かめる", "問題がなければ整えた文字列を返す"],
#   "引数": {"code": "金融機関コードの入力（str）"},
#   "戻り値": {"result": "数字 4 桁の半角文字列"},
#   "エラー": {
#     "TypeError": "code が str でない",
#     "ValueError": "数字 4 桁でない（桁数違い・英字・途中の空白やハイフンを含む）"
#   },
#   "補足": ["桁数の自動 0 埋めはしない。例: '12' は ValueError になる"]
# }
def normalize_bank_code(code) -> str:
    # 前処理で空白と全角数字を整える
    text = _prepare_code(code)
    # 数字 4 桁でなければ不正
    if not _is_digits_of_length(text, _BANK_CODE_LENGTH):
        raise ValueError("金融機関コードは数字 4 桁である必要があります")
    return text


# {
#   "責務": {"normalize_branch_code": "支店コードを数字 3 桁の半角文字列に整える"},
#   "処理": ["前処理で空白除去と全角数字の半角化をする", "数字 3 桁か確かめる", "問題がなければ整えた文字列を返す"],
#   "引数": {"code": "支店コードの入力（str）"},
#   "戻り値": {"result": "数字 3 桁の半角文字列"},
#   "エラー": {
#     "TypeError": "code が str でない",
#     "ValueError": "数字 3 桁でない（桁数違い・英字・途中の空白やハイフンを含む）"
#   },
#   "補足": ["桁数の自動 0 埋めはしない。例: '12' は ValueError になる"]
# }
def normalize_branch_code(code) -> str:
    # 前処理で空白と全角数字を整える
    text = _prepare_code(code)
    # 数字 3 桁でなければ不正
    if not _is_digits_of_length(text, _BRANCH_CODE_LENGTH):
        raise ValueError("支店コードは数字 3 桁である必要があります")
    return text


# {
#   "責務": {"is_valid_bank_code": "金融機関コードが数字 4 桁の形式かを判定する"},
#   "処理": ["normalize_bank_code を試す", "ValueError なら False を返す", "成功なら True を返す"],
#   "引数": {"code": "判定する金融機関コードの入力（str）"},
#   "戻り値": {"result": "数字 4 桁なら True、それ以外は False"},
#   "エラー": {"TypeError": "code が str でない（型違いは判定ではなく呼び出しの誤りとして送出する）"},
#   "補足": ["形式の判定だけで、金融機関の存在は確かめない"]
# }
def is_valid_bank_code(code) -> bool:
    # 型違いは TypeError のまま送出し、形式の不正だけを False にする
    try:
        normalize_bank_code(code)
    except ValueError:
        return False
    return True


# {
#   "責務": {"is_valid_branch_code": "支店コードが数字 3 桁の形式かを判定する"},
#   "処理": ["normalize_branch_code を試す", "ValueError なら False を返す", "成功なら True を返す"],
#   "引数": {"code": "判定する支店コードの入力（str）"},
#   "戻り値": {"result": "数字 3 桁なら True、それ以外は False"},
#   "エラー": {"TypeError": "code が str でない（型違いは判定ではなく呼び出しの誤りとして送出する）"},
#   "補足": ["形式の判定だけで、支店の存在は確かめない"]
# }
def is_valid_branch_code(code) -> bool:
    # 型違いは TypeError のまま送出し、形式の不正だけを False にする
    try:
        normalize_branch_code(code)
    except ValueError:
        return False
    return True
