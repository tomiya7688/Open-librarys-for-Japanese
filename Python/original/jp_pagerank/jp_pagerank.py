"""リンクグラフに PageRank を適用して重要度を計算する（標準ライブラリの math のみ）。

式は Brin と Page（1998）の PageRank を自前で書く。べき乗法で繰り返し、差が tol 以下になったら止める。
"""

import math

# 既定の減衰係数（リンクをたどる確率）
_DEFAULT_DAMPING = 0.85


# {
#   "責務": {"_check_graph": "graph が dict[str, list[str]] の形であることを確かめる"},
#   "処理": [
#     "graph が dict でなければ TypeError を送出する",
#     "キーが str でない、または値が list でない場合は TypeError を送出する",
#     "値の list に str でない要素があれば TypeError を送出する"
#   ],
#   "引数": {"graph": "検査する隣接リスト"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "dict[str, list[str]] の形でない"},
#   "補足": ["空の dict は有効な入力として扱う"]
# }
def _check_graph(graph) -> None:
    # dict 以外（list や None など）は受け付けない
    if not isinstance(graph, dict):
        raise TypeError("graph は dict である必要があります")
    for source, targets in graph.items():
        if not isinstance(source, str):
            raise TypeError("graph のキーは str である必要があります")
        if not isinstance(targets, list):
            raise TypeError("graph の値は list である必要があります")
        for target in targets:
            if not isinstance(target, str):
                raise TypeError("リンク先は str である必要があります")


# {
#   "責務": {"_check_number": "数値パラメータの型を確かめる"},
#   "処理": [
#     "int か float（bool を除く）でなければ TypeError を送出する",
#     "NaN と無限大は ValueError を送出する"
#   ],
#   "引数": {
#     "name": "エラーメッセージに使う引数名",
#     "value": "検査する値"
#   },
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "int か float でない、または bool である",
#     "ValueError": "NaN または無限大である"
#   },
#   "補足": ["範囲の検査は呼び出し元で行う"]
# }
def _check_number(name, value) -> None:
    # bool は int の一種だが、数値として扱うと誤りやすいので拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} は int または float である必要があります")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限な数である必要があります")


# {
#   "責務": {"_check_parameters": "damping・tol・max_iter の型と範囲を確かめる"},
#   "処理": [
#     "damping を数値として検査し、0 より大きく 1 未満でなければ ValueError を送出する",
#     "tol を数値として検査し、0 以上でなければ ValueError を送出する",
#     "max_iter が int（bool を除く）で 1 以上でなければ検査で弾く"
#   ],
#   "引数": {
#     "damping": "リンクをたどる確率（0 より大きく 1 未満）",
#     "tol": "収束とみなす差の最大値（0 以上）",
#     "max_iter": "繰り返しの上限回数（1 以上）"
#   },
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "型が仕様と違う（bool を含む）",
#     "ValueError": "範囲外、または NaN と無限大"
#   },
#   "補足": ["max_iter の型違いは TypeError、範囲外は ValueError とする"]
# }
def _check_parameters(damping, tol, max_iter) -> None:
    _check_number("damping", damping)
    if not 0 < damping < 1:
        raise ValueError("damping は 0 より大きく 1 未満である必要があります")
    _check_number("tol", tol)
    if tol < 0:
        raise ValueError("tol は 0 以上である必要があります")
    if isinstance(max_iter, bool) or not isinstance(max_iter, int):
        raise TypeError("max_iter は int である必要があります")
    if max_iter < 1:
        raise ValueError("max_iter は 1 以上である必要があります")


# {
#   "責務": {"_collect_nodes": "グラフに現れる全ノードを登録順の list にする"},
#   "処理": [
#     "キー（リンク元）を graph の順に登録する",
#     "リンク先のうち未登録のものを、出現順に追加する"
#   ],
#   "引数": {"graph": "検査済みの隣接リスト"},
#   "戻り値": {"nodes": "全ノード名の list（重複なし）"},
#   "補足": ["リンク先だけに現れるノードも自動で追加する"]
# }
def _collect_nodes(graph):
    # 同じ名前を 2 回登録しないように、既に見たノードを集合で管理する
    seen = set()
    nodes = []
    for source, targets in graph.items():
        if source not in seen:
            seen.add(source)
            nodes.append(source)
        for target in targets:
            if target not in seen:
                seen.add(target)
                nodes.append(target)
    return nodes


# {
#   "責務": {"pagerank": "各ノードの PageRank 値をべき乗法で求める"},
#   "処理": [
#     "型と範囲を検査し、空のグラフなら空の dict を返す",
#     "全ノードを一様な値 1/N で初期化する",
#     "ダングリングノードの質量を全ノードに均等配分し、リンクに従って値を配る",
#     "前回との差の最大値が tol 以下になるか、max_iter 回に達したら止める",
#     "ノード名から値への dict にする（合計は 1）"
#   ],
#   "引数": {
#     "graph": "dict[str, list[str]]。リンク元から、リンク先の list への隣接リスト",
#     "damping": "リンクをたどる確率（0 より大きく 1 未満、既定 0.85）",
#     "tol": "収束とみなす差の最大値（0 以上、既定 1e-10）",
#     "max_iter": "繰り返しの上限回数（1 以上、既定 100）"
#   },
#   "戻り値": {
#     "ranking": "dict[str, float]。ノード名から PageRank 値（合計は 1）"
#   },
#   "エラー": {
#     "TypeError": "graph や引数の型が仕様と違う",
#     "ValueError": "damping・tol・max_iter が範囲外"
#   },
#   "補足": [
#     "リンクの重複は別々の辺として数える（出リンク数にも含める）",
#     "上限回数に達した場合は、そのときの値を返す（エラーにはしない）"
#   ]
# }
def pagerank(graph, damping=_DEFAULT_DAMPING, tol=1e-10, max_iter=100):
    # 引数の型と範囲をまず検査する
    _check_graph(graph)
    _check_parameters(damping, tol, max_iter)

    nodes = _collect_nodes(graph)
    n_nodes = len(nodes)
    # 空のグラフには計算するノードが無いので空の dict を返す
    if n_nodes == 0:
        return {}

    # ノード名から添字（0 始まり）を引けるようにする
    index = {name: i for i, name in enumerate(nodes)}
    # 各ノードのリンク先の添字の list（リンクが無いノードは空の list）
    out_links = [[] for _ in range(n_nodes)]
    for source, targets in graph.items():
        out_links[index[source]] = [index[target] for target in targets]

    # 初期値は全ノード一様に 1/N
    rank = [1.0 / n_nodes] * n_nodes
    for _ in range(max_iter):
        # 出リンクが無いノード（ダングリング）の現在の質量の合計
        dangling_mass = sum(rank[i] for i in range(n_nodes) if not out_links[i])
        # 瞬間移動の質量: (1 - d) / N と、ダングリングの質量を d 倍して N 等分した量の和
        base = (1.0 - damping) / n_nodes + damping * dangling_mass / n_nodes
        new_rank = [base] * n_nodes
        for i, targets in enumerate(out_links):
            if not targets:
                continue
            # 現在の値を出リンク数で割り、d 倍してリンク先へ配る
            share = damping * rank[i] / len(targets)
            for j in targets:
                new_rank[j] += share

        # 前回との差の最大値で収束を判定する
        diff = max(abs(new_rank[i] - rank[i]) for i in range(n_nodes))
        rank = new_rank
        if diff <= tol:
            break

    return {name: rank[i] for i, name in enumerate(nodes)}


# {
#   "責務": {"rank_nodes": "PageRank の値の高い順に (ノード, 値) を並べる"},
#   "処理": [
#     "pagerank で各ノードの値を求める",
#     "値の降順に並べる（同点は pagerank の結果の順、つまり登録順を保つ）",
#     "(ノード名, 値) の list にする"
#   ],
#   "引数": {
#     "graph": "dict[str, list[str]]。隣接リスト",
#     "damping": "リンクをたどる確率（0 より大きく 1 未満、既定 0.85）",
#     "tol": "収束とみなす差の最大値（0 以上、既定 1e-10）",
#     "max_iter": "繰り返しの上限回数（1 以上、既定 100）"
#   },
#   "戻り値": {
#     "ranking": "(ノード名, 値) の list。重要度の高い順"
#   },
#   "エラー": {
#     "TypeError": "graph や引数の型が仕様と違う",
#     "ValueError": "damping・tol・max_iter が範囲外"
#   },
#   "補足": ["空のグラフには空の list を返す"]
# }
def rank_nodes(graph, damping=_DEFAULT_DAMPING, tol=1e-10, max_iter=100):
    scores = pagerank(graph, damping=damping, tol=tol, max_iter=max_iter)
    # 辞書の登録順を保ったまま、値の降順に並べる（sorted は安定なので同点は登録順のまま）
    return sorted(scores.items(), key=lambda item: -item[1])
