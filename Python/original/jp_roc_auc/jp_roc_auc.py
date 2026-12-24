# {
#   "責務": { "roc_auc": "ラベル（0/1）とスコアから ROC 曲線下面積（AUC）を求める" },
#   "処理": [
#     "labels と scores の長さ、空であること、ラベルが 0/1 であることを検証する",
#     "陽性（1）と陰性（0）の両方があることを検証する",
#     "スコアを昇順に並べ、同点には平均順位を与える",
#     "陽性の順位の和から Mann-Whitney の U を求め、陽性数×陰性数で割る"
#   ],
#   "引数": {
#     "labels": "正解ラベルの列。各要素は 0（陰性）または 1（陽性）",
#     "scores": "各例のスコアの列。大きいほど陽性らしいことを表す実数"
#   },
#   "戻り値": { "auc": "0.0 以上 1.0 以下の float。同点の組は 0.5 として数えた割合" },
#   "エラー": {
#     "ValueError": "labels と scores の長さが違う、空である、ラベルが 0/1 以外、陽性または陰性が無い"
#   },
#   "補足": [
#     "AUC は、陽性のスコアが陰性のスコアより大きい組の割合に、同点の組の 0.5 を加えたもの",
#     "順位の和による計算なので、組の総当たりをせず O(n log n) で求まる",
#     "標準ライブラリのみを使う"
#   ]
# }
def roc_auc(labels, scores):
    # 引数を一度リストに変換し、長さを確かめる
    label_list = list(labels)
    score_list = list(scores)
    if len(label_list) != len(score_list):
        raise ValueError("labels と scores の長さが一致しません")
    if len(label_list) == 0:
        raise ValueError("空の入力は評価できません")

    # ラベルが 0 か 1 かを確かめ、陽性数を数える
    for label in label_list:
        if label not in (0, 1):
            raise ValueError("ラベルは 0 か 1 のみ指定できます")
    positive_count = sum(1 for label in label_list if label == 1)
    negative_count = len(label_list) - positive_count
    if positive_count == 0 or negative_count == 0:
        raise ValueError("陽性と陰性の両方が必要です")

    # スコアを昇順に並べた添字の列を作る
    order = sorted(range(len(score_list)), key=lambda i: score_list[i])

    # 同点のまとまりごとに平均順位（1 始まり）を与える
    ranks = [0.0] * len(score_list)
    start = 0
    while start < len(order):
        # 同じスコアが続く区間の終端を探す
        end = start
        while end + 1 < len(order) and score_list[order[end + 1]] == score_list[order[start]]:
            end += 1
        # 区間 [start, end] の順位は start+1 から end+1 の平均
        average_rank = (start + 1 + end + 1) / 2
        for position in range(start, end + 1):
            ranks[order[position]] = average_rank
        start = end + 1

    # 陽性の順位の和から U を求め、P×N で割る
    positive_rank_sum = sum(ranks[i] for i in range(len(label_list)) if label_list[i] == 1)
    u_statistic = positive_rank_sum - positive_count * (positive_count + 1) / 2
    return u_statistic / (positive_count * negative_count)
