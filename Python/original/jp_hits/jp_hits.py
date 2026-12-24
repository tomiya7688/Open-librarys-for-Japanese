# 標準ライブラリの math のみを使う（他ライブラリには依存しない）
import math


# {
#   "責務": { "_normalize": "辞書の値を L2 ノルムで割って正規化する" },
#   "処理": [
#     "値の二乗和の平方根（L2 ノルム）を求める",
#     "ノルムが 0 なら値を変えずに同じ内容の辞書を返す",
#     "ノルムが正なら各値をノルムで割った新しい辞書を返す"
#   ],
#   "引数": { "scores": "ノード名から得点へ写す辞書" },
#   "戻り値": { "normalized": "L2 正規化された新しい辞書" },
#   "補足": [
#     "入力の辞書は変更しない",
#     "辺が 1 本でもあれば通常はノルムが正になる。0 の場合は防御的な処理"
#   ]
# }
def _normalize(scores):
    # 二乗和の平方根を求める
    norm = math.sqrt(math.fsum(value * value for value in scores.values()))
    # ノルムが 0 の場合は 0 除算を避け、そのままの値を返す
    if norm == 0:
        return dict(scores)
    # 各値をノルムで割った新しい辞書を返す
    return {node: value / norm for node, value in scores.items()}


# {
#   "責務": { "hits": "有向辺の列から HITS の hub と authority の得点を反復で求める" },
#   "処理": [
#     "iterations が bool でなく 1 以上の int であることを検証する",
#     "辺の列を一度だけリストに固定し、ノードを出現順に集める",
#     "辺が無ければ空の辞書の組を返す",
#     "全ノードの hub と authority を 1 で初期化する",
#     "反復ごとに authority(v) を u→v の辺の hub(u) の総和で求める",
#     "同じ反復で hub(u) を u→v の辺の新しい authority(v) の総和で求める",
#     "反復の後に hub と authority をそれぞれ L2 正規化する",
#     "反復回数だけ繰り返した後に (hub, authority) を返す"
#   ],
#   "引数": {
#     "edges": "(from, to) の列。ノードはハッシュ可能で比較可能な値",
#     "iterations": "反復回数。1 以上の int"
#   },
#   "戻り値": {
#     "hub": "ノード名から hub 得点への辞書（L2 正規化済み）",
#     "authority": "ノード名から authority 得点への辞書（L2 正規化済み）"
#   },
#   "エラー": {
#     "TypeError": "iterations が int でない、または bool である",
#     "ValueError": "iterations が 0 以下である"
#   },
#   "補足": [
#     "同じ辺が複数あれば、その分だけ重みとして加算する",
#     "辞書の並びはノードの最初の出現順に従う",
#     "辺が無い場合は ({}, {}) を返す",
#     "得点は float で返す"
#   ]
# }
def hits(edges, iterations):
    # bool は int の部分型なので、先に明示的に除外する
    if isinstance(iterations, bool) or not isinstance(iterations, int):
        raise TypeError("iterations は int で指定してください")
    # 反復回数は 1 以上が必要
    if iterations < 1:
        raise ValueError("iterations は 1 以上で指定してください")

    # 辺の列を一度だけ固定する（ジェネレータを複数回読まないため）
    edge_list = [(u, v) for u, v in edges]
    # 辺が無ければ得点は定義しないので空の辞書の組を返す
    if not edge_list:
        return {}, {}

    # 出現順にノードを集める（dict をキーの順序付き集合として使う）
    node_order = {}
    for u, v in edge_list:
        node_order.setdefault(u, None)
        node_order.setdefault(v, None)

    # 初期値は全ノード 1 とする
    hub = {node: 1.0 for node in node_order}
    authority = {node: 1.0 for node in node_order}

    for _ in range(iterations):
        # authority(v) を、v へ入る辺の起点の hub の総和で求める
        new_authority = {node: 0.0 for node in node_order}
        for u, v in edge_list:
            new_authority[v] += hub[u]
        authority = new_authority

        # hub(u) を、u から出る辺の終点の新しい authority の総和で求める
        new_hub = {node: 0.0 for node in node_order}
        for u, v in edge_list:
            new_hub[u] += authority[v]
        hub = new_hub

        # 反復ごとに hub と authority をそれぞれ L2 正規化する
        hub = _normalize(hub)
        authority = _normalize(authority)

    return hub, authority
