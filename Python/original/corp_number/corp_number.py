"""法人番号（13 桁）の検査数字を計算・検証する関数（標準ライブラリのみ）。

法人番号の実在（国税庁の名簿との照合）は確かめない。検査数字の規則だけを見る。
"""

# 半角数字の並び。数字の判定に使う
_DIGITS = "0123456789"

# 全角数字（０〜９）と全角の T・t を半角にする対応表
_FULLWIDTH_TABLE = {
    **{0xFF10 + i: str(i) for i in range(10)},
    0xFF34: "T",  # Ｔ
    0xFF54: "t",  # ｔ
}

# 取り除くハイフン類（半角のハイフン・全角のハイフン・各種のダッシュ・長音記号）
_HYPHEN_CHARS = frozenset("-\uFF0D\u2010\u2011\u2012\u2013\u2014\u2015\u2212\u30FC")


# {
#   "責務": {"_require_str": "引数が str であることを確かめる"},
#   "処理": ["値が str か判定する", "str でなければ TypeError を送出する"],
#   "引数": {"value": "確かめる値"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "value が str でない"},
#   "補足": ["公開関数の先頭で呼び、不正な型を早く知らせる"]
# }
def _require_str(value) -> None:
    # str 以外は計算の対象にできないため、ここで止める
    if not isinstance(value, str):
        raise TypeError("text は str である必要があります")


# {
#   "責務": {"_clean": "空白・ハイフン類を取り除き、全角数字と全角の T を半角にする"},
#   "処理": ["空白とハイフン類を除く", "全角数字と全角の T・t を半角にする"],
#   "引数": {"text": "整理する文字列"},
#   "戻り値": {"result": "空白・ハイフン類を除き、半角にした文字列"},
#   "補足": ["「T」の接頭辞はここでは取り除かない（normalize で行う）"]
# }
def _clean(text: str) -> str:
    # 1 文字ずつ見て、残す文字だけを集める
    out = []
    for ch in text:
        # 空白（全角の空白を含む）とハイフン類は捨てる
        if ch.isspace() or ch in _HYPHEN_CHARS:
            continue
        # 全角数字・全角の T は半角にして残す
        out.append(ch.translate(_FULLWIDTH_TABLE))
    return "".join(out)


# {
#   "責務": {"_checksum": "先頭 12 桁から検査数字を計算する"},
#   "処理": ["右端を 1 番目として位置を数える", "奇数番目は 2、偶数番目は 1 を掛けて合計する", "合計を 9 で割った余りを 9 から引く"],
#   "引数": {"digits12": "半角数字だけの 12 桁の文字列"},
#   "戻り値": {"check": "検査数字（1〜9 の整数）"},
#   "補足": ["呼び出し側で桁数と数字だけの確認を済ませておく", "余りが 0 のときは 9 になるため、結果は 0 にならない"]
# }
def _checksum(digits12: str) -> int:
    # 右端から数えた位置ごとに重みを掛けて合計する
    total = 0
    for position, ch in enumerate(reversed(digits12), start=1):
        # 奇数番目は 2、偶数番目は 1 を掛ける（国税庁の規則）
        weight = 2 if position % 2 == 1 else 1
        total += int(ch) * weight
    # 合計を 9 で割った余りを 9 から引いた値が検査数字
    return 9 - total % 9


# {
#   "責務": {"normalize": "全角数字・空白・ハイフン類・先頭の「T」を取り除き、数字の文字列にする"},
#   "処理": ["文字列以外なら TypeError を送出する", "空白とハイフン類を取り除き、全角数字を半角にする", "先頭の「T」（大文字・小文字）を取り除く", "数字以外が残れば ValueError を送出する", "数字の文字列を返す"],
#   "引数": {"text": "法人番号の入力文字列"},
#   "戻り値": {"result": "数字だけの文字列（桁数は確かめない）"},
#   "エラー": {"TypeError": "text が str でない", "ValueError": "数字以外の文字が残る"},
#   "補足": ["桁数は確かめない。13 桁かどうかは is_valid で確かめる"]
# }
def normalize(text: str) -> str:
    _require_str(text)
    # 空白・ハイフン類の除去と全角の半角化を先に行う
    cleaned = _clean(text)
    # 先頭の「T」（インボイスの接頭辞）を 1 文字だけ取り除く
    if cleaned[:1] in ("T", "t"):
        cleaned = cleaned[1:]
    # 数字以外が残っていれば入力が誤っているため止める
    for ch in cleaned:
        if ch not in _DIGITS:
            raise ValueError("法人番号には数字以外の文字を使えません")
    return cleaned


# {
#   "責務": {"check_digit": "検査数字を除いた 12 桁から検査数字（1 桁）を計算する"},
#   "処理": ["normalize で数字の文字列にする", "12 桁であることを確かめる", "検査数字を計算して返す"],
#   "引数": {"digits12": "法人番号のうち検査数字を除いた 12 桁（接頭辞・全角・ハイフン・空白は使えるが取り除かれる）"},
#   "戻り値": {"check": "検査数字（1〜9 の整数）"},
#   "エラー": {"TypeError": "digits12 が str でない", "ValueError": "数字以外が残る、または桁数が 12 でない"},
#   "補足": ["検査数字は 1〜9 の整数で、0 にはならない", "日本語の別名は 検査数字"]
# }
def check_digit(digits12: str) -> int:
    # 数字の文字列にしてから桁数を確かめる
    digits = normalize(digits12)
    if len(digits) != 12:
        raise ValueError("検査数字の計算には先頭 12 桁が必要です")
    return _checksum(digits)


# {
#   "責務": {"is_valid": "13 桁の法人番号で、検査数字が合っているかを返す"},
#   "処理": ["文字列以外なら TypeError を送出する", "normalize で数字の文字列にする", "数字以外が残る、または 13 桁でなければ False を返す", "先頭の 1 桁を検査数字、続く 12 桁を本体として計算し、先頭の桁と比べる"],
#   "引数": {"text": "法人番号の入力文字列"},
#   "戻り値": {"result": "検査数字が合っていれば True、そうでなければ False"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["先頭の 1 桁が検査数字（法人番号の仕様どおり）", "実在の照合はしない。規則に合うかだけを確かめる", "日本語の別名は 妥当か"]
# }
def is_valid(text: str) -> bool:
    _require_str(text)
    # 数字以外が残る入力は妥当でないとして False にする
    try:
        digits = normalize(text)
    except ValueError:
        return False
    # 13 桁でなければ法人番号ではない
    if len(digits) != 13:
        return False
    # 先頭の 1 桁を検査数字、続く 12 桁を本体として計算し、先頭の桁と比べる
    return _checksum(digits[1:]) == int(digits[0])
