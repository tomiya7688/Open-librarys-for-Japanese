# {
#   "責務": { "mean_reciprocal_rank": "各問い合わせで最初に正解が現れた順位の逆数の平均（MRR）を求める" },
#   "処理": [
#     "外側の列が空なら ValueError を送出する",
#     "各問い合わせの要素をすべて検証し、bool・int 以外なら TypeError を送出する",
#     "最初の正解（真の値）の 1 始まりの順位 r を見つけ、逆数 1/r を求める",
#     "正解が無い問い合わせは逆順位 0 とする",
#     "全問い合わせの逆順位の合計を問い合わせ数で割る"
#   ],
#   "引数": { "ranked_lists": "各問い合わせの正解フラグ列（True が正解）の列" },
#   "戻り値": { "mrr": "平均逆順位（0.0 以上 1.0 以下の float）" },
#   "エラー": {
#     "ValueError": "外側の列が空",
#     "TypeError": "要素が bool・int 以外、または列として反復できない"
#   },
#   "補足": [
#     "標準ライブラリのみを使う",
#     "int の要素は真偽値として扱い、0 は不正解、0 以外は正解とする",
#     "内側の列が空の問い合わせは正解無しとして 0 を加える"
#   ]
# }
def mean_reciprocal_rank(ranked_lists):
    # 外側を一度だけ反復できる list にする（ジェネレータでも二重反復しないため）
    queries = list(ranked_lists)
    # 空の外側の列は平均を定義できないため ValueError にする
    if not queries:
        raise ValueError("ranked_lists は空にできません")

    # 全問い合わせの逆順位の合計
    total = 0.0
    for flags in queries:
        # この問い合わせの逆順位（正解が無ければ 0.0 のまま）
        reciprocal_rank = 0.0
        # 最初の正解の 1 始まりの順位（未発見なら None）
        first_rank = None
        for rank, flag in enumerate(flags, start=1):
            # bool は int の部分型のため、bool と int をまとめて検証する
            if not isinstance(flag, (bool, int)):
                raise TypeError("要素は bool または int である必要があります")
            # 最初の正解だけを記録し、以降の要素の検証は続ける
            if first_rank is None and flag:
                first_rank = rank
        if first_rank is not None:
            reciprocal_rank = 1.0 / first_rank
        total += reciprocal_rank

    # 問い合わせ数で割って平均を返す
    return total / len(queries)
