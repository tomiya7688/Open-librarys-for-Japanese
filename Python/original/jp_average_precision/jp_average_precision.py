"""順位付きの正解フラグ列から平均適合率（AP）を求める。"""


# {
#   "責務": { "average_precision": "順位順の正解フラグ列から平均適合率を求める" },
#   "処理": [
#     "引数を list に変換する",
#     "空なら ValueError を送出する",
#     "要素が bool 以外なら TypeError を送出する",
#     "順位 k を 1 から数え、正解のときだけ正解数 / k を加算する",
#     "正解が 1 つも無ければ 0.0 を返す",
#     "加算値を正解の数で割って返す"
#   ],
#   "引数": { "relevant_flags": "順位順の bool の列。True は正解、False は不正解" },
#   "戻り値": { "ap": "平均適合率。0.0 以上 1.0 以下の float" },
#   "エラー": {
#     "ValueError": "relevant_flags が空",
#     "TypeError": "relevant_flags に bool 以外の要素が含まれる、または反復できない"
#   },
#   "補足": [
#     "分母は結果列に現れた正解の数であり、列外の正解は数えない",
#     "標準ライブラリのみを使う",
#     "入力は変更しない"
#   ]
# }
def average_precision(relevant_flags):
    # 反復を一度だけ行うため list に変換する（反復できない場合は TypeError になる）
    flags = list(relevant_flags)
    # 空の列は AP が定義できないため拒否する
    if not flags:
        raise ValueError("relevant_flags は空であってはいけません")

    # 正解の累積数と、正解位置の適合率の合計
    hits = 0
    precision_sum = 0.0
    for k, flag in enumerate(flags, start=1):
        # bool 以外（int の 0/1 を含む）は受け付けない
        if not isinstance(flag, bool):
            raise TypeError("relevant_flags の要素は bool でなければいけません")
        if flag:
            hits += 1
            # 順位 k までの適合率は 正解数 / k
            precision_sum += hits / k

    # 正解が無い場合は 0.0 を返す（0 除算を避ける）
    if hits == 0:
        return 0.0
    return precision_sum / hits
