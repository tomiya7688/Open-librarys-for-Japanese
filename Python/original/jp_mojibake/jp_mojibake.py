"""UTF-8 の日本語が cp932 として読まれたときの文字化けを検出し、可能なら直す（標準ライブラリのみ）。

判定は経験的な規則であり、確実な判定ではない。疑わしい文字の一覧は設計書
docs/libraries/jp-mojibake.md の規則に書かれたものだけを使う。
"""

# UTF-8 の日本語を cp932 で読んだときによく出る漢字と、Latin-1 として読んだ誤読の文字
# 縺・繧・繝・蜷・窶・蜈 と、Ã・â・€（「â€」は右引用符の誤読）
_SUSPICIOUS_CHARS = frozenset("縺繧繝蜷窶蜈Ãâ€")

# 閾値の下限と上限（両端を含む）
_THRESHOLD_MIN = 0.0
_THRESHOLD_MAX = 1.0

# 既定の閾値。looks_mojibake の threshold を省略したときに使う
_DEFAULT_THRESHOLD = 0.2


# {
#   "責務": {"_require_text": "引数が str であることを確かめる"},
#   "処理": ["str でなければ TypeError を送出する"],
#   "引数": {"text": "確かめる値"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "例外": {"TypeError": "str でない（bytes を含む）"},
#   "補足": ["公開関数の先頭で呼び、不正な入力を早く知らせる"]
# }
def _require_text(text) -> None:
    # str 以外（bytes を含む）は受け付けない
    if not isinstance(text, str):
        raise TypeError("text は文字列（str）である必要があります")


# {
#   "責務": {"_require_threshold": "閾値が数値で、0.0 以上 1.0 以下であることを確かめる"},
#   "処理": ["bool と数値以外は TypeError を送出する", "範囲外（NaN を含む）は ValueError を送出する"],
#   "引数": {"threshold": "確かめる閾値"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "例外": {"TypeError": "数値でない（bool を含む）", "ValueError": "0.0 から 1.0 の範囲外、または NaN"},
#   "補足": ["NaN は比較が偽になるため、範囲の条件を否定形で書いて弾く"]
# }
def _require_threshold(threshold) -> None:
    # bool は int の一種だが、閾値としては受け付けない
    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)):
        raise TypeError("threshold は数値（int または float）である必要があります")
    # NaN もこの条件で弾く
    if not (_THRESHOLD_MIN <= threshold <= _THRESHOLD_MAX):
        raise ValueError("threshold は 0.0 以上 1.0 以下である必要があります")


# {
#   "責務": {"mojibake_score": "疑わしい文字の割合を 0.0 以上 1.0 以下で返す"},
#   "処理": [
#     "str でなければ TypeError を送出する",
#     "空白を除いた文字数を数える",
#     "疑わしい文字の数を数える",
#     "空白を除いた文字数が 0 なら 0.0 を返す",
#     "疑わしい文字の数を空白を除いた文字数で割って返す"
#   ],
#   "引数": {"text": "調べる文字列（str）"},
#   "戻り値": {"result": "文字化け度（float、0.0 以上 1.0 以下）"},
#   "例外": {"TypeError": "text が str でない"},
#   "補足": ["判定は経験的な規則であり、確実ではない", "空文字は 0.0"]
# }
def mojibake_score(text: str) -> float:
    # 型を確かめる
    _require_text(text)
    # 空白を除いた文字だけを数える
    chars = [ch for ch in text if not ch.isspace()]
    total = len(chars)
    # 空白だけ、または空文字なら文字化けなしとする
    if total == 0:
        return 0.0
    # 疑わしい文字の数を数える
    suspicious = sum(1 for ch in chars if ch in _SUSPICIOUS_CHARS)
    return suspicious / total


# {
#   "責務": {"looks_mojibake": "文字化け度が閾値以上かを bool で返す"},
#   "処理": [
#     "text が str でなければ TypeError を送出する",
#     "threshold が数値でなければ TypeError を送出する",
#     "threshold が 0.0 から 1.0 の範囲外なら ValueError を送出する",
#     "mojibake_score(text) が threshold 以上なら True を返す"
#   ],
#   "引数": {
#     "text": "調べる文字列（str）",
#     "threshold": "判定の閾値（0.0 以上 1.0 以下、既定 0.2）"
#   },
#   "戻り値": {"result": "文字化け度が閾値以上なら True、それ以外は False"},
#   "例外": {
#     "TypeError": "text が str でない、または threshold が数値でない",
#     "ValueError": "threshold が 0.0 から 1.0 の範囲外"
#   },
#   "補足": ["判定は経験的な規則であり、確実ではない", "threshold を 0.0 にすると空文字も True になる"]
# }
def looks_mojibake(text: str, threshold: float = _DEFAULT_THRESHOLD) -> bool:
    # 引数を先に確かめる（text の型、閾値の型と範囲）
    _require_text(text)
    _require_threshold(threshold)
    return mojibake_score(text) >= threshold


# {
#   "責務": {"repair_mojibake": "cp932 として読まれた文字列を UTF-8 として読み直す"},
#   "処理": [
#     "str でなければ TypeError を送出する",
#     "text を cp932 で符号化し、utf-8 で復号を試す",
#     "UnicodeError（符号化・復号の失敗）が出たら元の文字列を返す",
#     "成功したら復号した文字列を返す"
#   ],
#   "引数": {"text": "修復する文字列（str）"},
#   "戻り値": {"result": "修復できたら修復後の文字列、できなければ元の文字列"},
#   "例外": {"TypeError": "text が str でない"},
#   "補足": ["修復できない文字列は例外にせず元のまま返す", "判定は行わないので、正しい文字列でも変換を試みる場合がある"]
# }
def repair_mojibake(text: str) -> str:
    # 型を確かめる
    _require_text(text)
    try:
        return text.encode("cp932").decode("utf-8")
    except UnicodeError:
        # cp932 で表せない、または UTF-8 として読めない場合は元のまま返す
        return text
