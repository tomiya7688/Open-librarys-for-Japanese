# Jaro 類似度と Jaro-Winkler 類似度を文字単位で計算するモジュールです。
# 出典は Jaro (1989) と Winkler (1990) の定義で、式と手順は自前で実装しています。

# 接頭辞として比べる最大文字数（Winkler の定義）。
_MAX_PREFIX_LENGTH = 4

# prefix_scale の許容下限。
_PREFIX_SCALE_MIN = 0.0

# prefix_scale の許容上限。これを超えると結果が 1.0 を超えうるため 0.25 に制限する。
_PREFIX_SCALE_MAX = 0.25


# JSON
# {
#   "責務": { "_validate_text": "引数が文字列であることを確認する" },
#   "処理": ["型が str かを判定する", "str でなければ TypeError を送出する"],
#   "引数": { "name": "検査対象の引数名", "value": "検査する値" },
#   "戻り値": [],
#   "エラー": { "TypeError": "value が str でない" }
# }
def _validate_text(name, value):
    # 文字列以外は比較の意味が定まらないため、型違いとして拒否する
    if not isinstance(value, str):
        raise TypeError(f"{name} は str である必要があります: {type(value).__name__}")


# JSON
# {
#   "責務": { "_validate_prefix_scale": "prefix_scale の型と範囲を確認する" },
#   "処理": [
#     "bool を含む数値以外なら TypeError を送出する",
#     "0.0 以上 0.25 以下でなければ ValueError を送出する（NaN も不正）"
#   ],
#   "引数": { "prefix_scale": "接頭辞の加点係数" },
#   "戻り値": [],
#   "エラー": {
#     "TypeError": "prefix_scale が数値（int または float）でない、または bool",
#     "ValueError": "prefix_scale が 0.0 から 0.25 の範囲外、または NaN"
#   }
# }
def _validate_prefix_scale(prefix_scale):
    # bool は int の部分型だが、係数として意味がないため拒否する
    if isinstance(prefix_scale, bool) or not isinstance(prefix_scale, (int, float)):
        raise TypeError(
            f"prefix_scale は数値である必要があります: {type(prefix_scale).__name__}"
        )
    # NaN は比較が常に偽になるため、範囲の否定で判定して拒否する
    if not (_PREFIX_SCALE_MIN <= prefix_scale <= _PREFIX_SCALE_MAX):
        raise ValueError(
            f"prefix_scale は 0.0 以上 0.25 以下である必要があります: {prefix_scale}"
        )


# JSON
# {
#   "責務": { "jaro": "2 つの文字列の Jaro 類似度を 0.0 から 1.0 の値で返す" },
#   "処理": [
#     "両方が空なら 1.0、片方だけ空なら 0.0 を返す",
#     "探索窓の幅 max(長さ) // 2 - 1（0 未満は 0）を求める",
#     "窓の中で同じ文字を先頭から順に対応づけ、一致数 m を数える",
#     "一致した文字の並びを両側で比べ、順序の違う組の数の半分を転置数 t とする",
#     "m が 0 なら 0.0 を返す",
#     "(m/|a| + m/|b| + (m - t)/m) / 3 を返す"
#   ],
#   "引数": {
#     "a": "比較する1つ目の文字列",
#     "b": "比較する2つ目の文字列"
#   },
#   "戻り値": { "similarity": "Jaro 類似度（0.0 から 1.0）" },
#   "副作用": {},
#   "エラー": { "TypeError": "a または b が str でない" },
#   "補足": [
#     "比較は Unicode コードポイント単位で行い、正規化はしない",
#     "転置数は不一致数の整数除算の半分とする"
#   ]
# }
def jaro(a, b):
    _validate_text("a", a)
    _validate_text("b", b)

    # 両方空は同一とみなし、片方だけ空は類似なしとする
    if len(a) == 0 and len(b) == 0:
        return 1.0
    if len(a) == 0 or len(b) == 0:
        return 0.0

    len_a = len(a)
    len_b = len(b)

    # 対応を探す窓の半径（Jaro の定義: 最長長の半分から 1 を引いた値）
    window = max(max(len_a, len_b) // 2 - 1, 0)

    # 各文字が b のどの位置と対応づいたかを示す（未対応は False）
    b_used = [False] * len_b
    # a 側で対応づいた文字を、a の順に集める
    a_matched = []
    # 一致数
    matches = 0

    # a の各文字について、窓内で未使用の同じ文字を探す
    for i, ch in enumerate(a):
        start = max(0, i - window)
        end = min(len_b, i + window + 1)
        for j in range(start, end):
            if not b_used[j] and b[j] == ch:
                b_used[j] = True
                a_matched.append(ch)
                matches += 1
                break

    # 一致が 1 つも無ければ類似なし
    if matches == 0:
        return 0.0

    # b 側で対応づいた文字を、b の順に集める
    b_matched = [b[j] for j in range(len_b) if b_used[j]]

    # 順序が違う位置の数を数える
    mismatches = 0
    for x, y in zip(a_matched, b_matched):
        if x != y:
            mismatches += 1
    # 転置数は不一致数の半分（整数除算）
    transpositions = mismatches // 2

    return (
        matches / len_a
        + matches / len_b
        + (matches - transpositions) / matches
    ) / 3.0


# JSON
# {
#   "責務": { "jaro_winkler": "共通の接頭辞で加点した Jaro-Winkler 類似度を返す" },
#   "処理": [
#     "prefix_scale の型と範囲を検証する",
#     "jaro(a, b) を求める",
#     "先頭から一致する文字数を最大 4 まで数える",
#     "jaro + l * prefix_scale * (1 - jaro) を返す"
#   ],
#   "引数": {
#     "a": "比較する1つ目の文字列",
#     "b": "比較する2つ目の文字列",
#     "prefix_scale": "接頭辞の加点係数（0.0 から 0.25）。既定値は 0.1"
#   },
#   "戻り値": { "similarity": "Jaro-Winkler 類似度（0.0 から 1.0）" },
#   "副作用": {},
#   "エラー": {
#     "TypeError": "a または b が str でない、または prefix_scale が数値でない",
#     "ValueError": "prefix_scale が 0.0 から 0.25 の範囲外"
#   },
#   "補足": [
#     "接頭辞の加点に下限のしきい値は設けない",
#     "両方空の場合は jaro と同じく 1.0 になる"
#   ]
# }
def jaro_winkler(a, b, prefix_scale=0.1):
    _validate_text("a", a)
    _validate_text("b", b)
    _validate_prefix_scale(prefix_scale)

    # まず Jaro 類似度を求める
    score = jaro(a, b)

    # 先頭から一致する文字数を最大 4 まで数える
    prefix_len = 0
    limit = min(_MAX_PREFIX_LENGTH, len(a), len(b))
    while prefix_len < limit and a[prefix_len] == b[prefix_len]:
        prefix_len += 1

    # 接頭辞の分だけ 1.0 へ近づける
    return score + prefix_len * prefix_scale * (1.0 - score)
