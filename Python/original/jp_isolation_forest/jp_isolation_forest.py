"""孤立化森（Isolation Forest）で、数値の点群から外れ値のスコアを計算する（標準ライブラリの math・random・functools のみ）。

分布を仮定せず、ランダムな分割で少ない回数に孤立する点ほど外れ値とみなす。式と手順は Liu, Ting, Zhou（2008）の Isolation Forest を自前で書く。
"""

import functools
import math
import random

# 木 1 本あたりの既定の部分標本数（論文の既定値）
_DEFAULT_SAMPLE_SIZE = 256


# {
#   "責務": {"_harmonic": "調和数 H(i) = 1 + 1/2 + ... + 1/i を正確に計算する"},
#   "処理": [
#     "1 から i までの逆数を足し合わせる",
#     "同じ i の結果は functools.lru_cache で再利用する"
#   ],
#   "引数": {"i": "調和数の上限（0 以上の int を前提とする）"},
#   "戻り値": {"value": "H(i) の値（float）。i が 0 のときは 0.0"},
#   "補足": [
#     "論文は ln(i) + オイラーの定数で近似するが、小さい n で誤差が大きいため正確な和を使う",
#     "i は部分標本数までの値しか使われないため、計算量は小さい"
#   ]
# }
@functools.lru_cache(maxsize=None)
def _harmonic(i):
    # 1 から i までの逆数の和（i が 0 なら空の和で 0.0）
    return float(sum(1.0 / k for k in range(1, i + 1)))


# {
#   "責務": {"_c": "平均経路長の正規化に使う c(n) を計算する"},
#   "処理": [
#     "n が 1 以下なら 0.0 を返す",
#     "n が 2 以上なら 2 * H(n - 1) - 2 * (n - 1) / n を返す"
#   ],
#   "引数": {"n": "部分標本に含まれる点数（0 以上の int を前提とする）"},
#   "戻り値": {"value": "c(n) の値（float）"},
#   "補足": [
#     "c(2) は 1.0 になる",
#     "木の高さの上限の一般化された経路長として、外れ値のスコアの正規化に使う"
#   ]
# }
def _c(n):
    # 1 点以下には平均経路長の補正が要らないので 0 とする
    if n <= 1:
        return 0.0
    return 2.0 * _harmonic(n - 1) - 2.0 * (n - 1) / n


# {
#   "責務": {"_check_points": "点群が数値の list か tuple の列であることを確かめ、float の tuple にする"},
#   "処理": [
#     "points が list か tuple でなければ TypeError を送出する",
#     "各点が list か tuple でなければ TypeError を送出する",
#     "各座標が int か float（bool を除く）でなければ TypeError を送出する",
#     "座標が有限でなければ（NaN・無限大・float にできない巨大な int）ValueError を送出する",
#     "次元が 0 の点や、次元の違う点があれば ValueError を送出する",
#     "座標を float にして tuple の list にする"
#   ],
#   "引数": {"points": "検査する点群（数値の list か tuple の列）"},
#   "戻り値": {
#     "rows": "座標を float にした tuple の list（空の点群なら空の list）",
#     "dim": "点の次元（点が無いときは 0）"
#   },
#   "エラー": {
#     "TypeError": "型が仕様と違う（bool を含む）",
#     "ValueError": "次元の不一致、次元 0、NaN・無限大、または float にできない値"
#   },
#   "補足": ["空の点群は有効な入力として扱う（呼び出し元で扱いを決める）"]
# }
def _check_points(points):
    # list と tuple 以外（str や dict など）は受け付けない
    if not isinstance(points, (list, tuple)):
        raise TypeError("points は list か tuple である必要があります")
    rows = []
    dim = None
    for point in points:
        if not isinstance(point, (list, tuple)):
            raise TypeError("points の要素は list か tuple である必要があります")
        row = []
        for value in point:
            # bool は int の部分類だが、フラグを座標として渡した誤りを防ぐため拒否する
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError("座標は int か float である必要があります")
            try:
                value = float(value)
            except OverflowError as error:
                raise ValueError("座標は float で表せる値である必要があります") from error
            # NaN と無限大は分割の計算が壊れるため拒否する
            if not math.isfinite(value):
                raise ValueError("座標は有限な数である必要があります")
            row.append(value)
        if dim is None:
            dim = len(row)
            if dim == 0:
                raise ValueError("点の次元は 1 以上である必要があります")
        elif len(row) != dim:
            raise ValueError("点の次元がそろっていません")
        rows.append(tuple(row))
    return rows, (dim or 0)


# {
#   "責務": {"_check_int_option": "木の本数・部分標本数・seed の型と範囲を確かめる"},
#   "処理": [
#     "値が int（bool を除く）でなければ TypeError を送出する",
#     "minimum を指定したときは、値が minimum 以上か確かめ、違えば ValueError を送出する"
#   ],
#   "引数": {
#     "name": "エラー文に使う引数名",
#     "value": "検査する値",
#     "minimum": "許す最小値（None なら範囲を見ない）"
#   },
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "int でない、または bool である",
#     "ValueError": "minimum より小さい"
#   },
#   "補足": ["float で 2.0 のように整数に見える値も、型が違うため拒否する"]
# }
def _check_int_option(name, value, minimum=None) -> None:
    # bool は int の部分類なので、先に弾く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は int である必要があります")
    if minimum is not None and value < minimum:
        raise ValueError(f"{name} は {minimum} 以上である必要があります")


# {
#   "責務": {"_build_tree": "部分標本から 1 本の孤立化木を作る"},
#   "処理": [
#     "深さが高さの上限に達するか、点数が 1 以下なら葉にする",
#     "値の範囲（最小 < 最大）がある次元の中から、乱数で次元を 1 つ選ぶ",
#     "選んだ次元の最小値より大きく最大値以下の一様乱数を分割値にする",
#     "分割値より小さい点を左、それ以上の点を右として再帰的に作る",
#     "どの次元も範囲が無い（全点が同じ）なら葉にする"
#   ],
#   "引数": {
#     "rows": "全点の座標（tuple の list）",
#     "dim": "点の次元",
#     "indices": "この木の部分標本に含まれる点の番号（list）",
#     "height_limit": "木の高さの上限（ceil(log2(部分標本数))）",
#     "rng": "乱数生成器（random.Random）"
#   },
#   "戻り値": {
#     "node": "葉は (\"leaf\", 点数)、内部節点は (\"split\", 次元, 分割値, 左, 右) の tuple"
#   },
#   "副作用": "rng の内部状態を進める",
#   "補足": [
#     "分割値は (最小, 最大] から選ぶため、左右の両方に必ず点が入る",
#     "再帰の深さは高さの上限で抑えられる"
#   ]
# }
def _build_tree(rows, dim, indices, height_limit, rng):
    # 再帰の中で使う内部関数。深さを引数で渡す
    def build(node_indices, depth):
        size = len(node_indices)
        # 高さの上限に達した、または 1 点だけなら葉にする
        if depth >= height_limit or size <= 1:
            return ("leaf", size)
        # 最小と最大が異なる次元だけを分割の候補にする
        candidates = []
        for feature in range(dim):
            values = [rows[i][feature] for i in node_indices]
            low, high = min(values), max(values)
            if low < high:
                candidates.append((feature, low, high))
        # 全次元で同じ値なら分割できないので葉にする
        if not candidates:
            return ("leaf", size)
        feature, low, high = rng.choice(candidates)
        # (最小, 最大] の一様乱数にして、左右が空にならないようにする
        value = low + (high - low) * (1.0 - rng.random())
        if not low < value:
            value = high
        left = [i for i in node_indices if rows[i][feature] < value]
        right = [i for i in node_indices if rows[i][feature] >= value]
        return ("split", feature, value, build(left, depth + 1), build(right, depth + 1))

    return build(list(indices), 0)


# {
#   "責務": {"_path_length": "1 点が木の葉に届くまでの経路長を求める"},
#   "処理": [
#     "根から、点の座標に従って分割をたどる",
#     "たどった分割の回数を深さとして数える",
#     "葉に着いたら、深さに葉の点数の c(n) を足して返す"
#   ],
#   "引数": {
#     "node": "木の根（_build_tree の戻り値）",
#     "x": "経路長を求める点（float の tuple）"
#   },
#   "戻り値": {"length": "経路長（float）"},
#   "補足": ["分割で x[次元] < 分割値 なら左、それ以外は右へ進む"]
# }
def _path_length(node, x):
    depth = 0
    while node[0] == "split":
        _, feature, value, left, right = node
        node = left if x[feature] < value else right
        depth += 1
    return depth + _c(node[1])


# {
#   "責務": {"IsolationForest": "孤立化森を作り、点群で学習して点ごとのスコアを返す"},
#   "処理": [
#     "木の本数・部分標本数・seed を検査して保存する",
#     "fit で、seed で固定した乱数により木を作る",
#     "score で、各点の平均経路長から 2 の -E(h)/c(psi) 乗のスコアを計算する"
#   ],
#   "フィールド": {
#     "n_trees": "木の本数（1 以上の int）",
#     "sample_size": "木 1 本あたりの部分標本数（2 以上の int）",
#     "seed": "乱数の seed（int）",
#     "_trees": "fit で作った木の list（fit 前は None）",
#     "_dim": "fit に使った点の次元",
#     "_psi": "実際に使った部分標本数（点数で切り詰めた値）"
#   },
#   "副作用": "fit は内部の木を作り直す",
#   "エラー": {
#     "TypeError": "引数の型が仕様と違う（bool を含む）",
#     "ValueError": "n_trees が 1 未満、sample_size が 2 未満、点群が不正、または空の点群で fit した"
#   },
#   "補足": [
#     "同じ seed と同じ点群なら、結果は同じになる",
#     "sample_size が点数より大きいときは、点数を部分標本数にする"
#   ]
# }
class IsolationForest:
    def __init__(self, n_trees=100, sample_size=_DEFAULT_SAMPLE_SIZE, seed=0):
        # 引数の型と範囲を先に確かめてから保存する
        _check_int_option("n_trees", n_trees, minimum=1)
        _check_int_option("sample_size", sample_size, minimum=2)
        _check_int_option("seed", seed)
        self.n_trees = n_trees
        self.sample_size = sample_size
        self.seed = seed
        self._trees = None
        self._dim = 0
        self._psi = 0

    # {
    #   "責務": {"fit": "点群から孤立化木を作る"},
    #   "処理": [
    #     "点群を検査し、空なら ValueError を送出する",
    #     "部分標本数を sample_size と点数の小さい方にする",
    #     "高さの上限を ceil(log2(部分標本数)) にする（部分標本数が 1 なら 0）",
    #     "seed の乱数で、部分標本の番号を重複なしに選んで木を作る"
    #   ],
    #   "引数": {"points": "学習に使う点群（数値の list か tuple の列）"},
    #   "戻り値": {"self": "自分自身（呼び出しを続けやすくするため）"},
    #   "副作用": "_trees・_dim・_psi を書き換える",
    #   "エラー": {
    #     "TypeError": "点群や座標の型が仕様と違う",
    #     "ValueError": "点群が空、次元の不一致、次元 0、または座標が有限でない"
    #   }
    # }
    def fit(self, points):
        rows, dim = _check_points(points)
        if not rows:
            raise ValueError("points は 1 点以上である必要があります")
        psi = min(self.sample_size, len(rows))
        height_limit = math.ceil(math.log2(psi)) if psi > 1 else 0
        rng = random.Random(self.seed)
        trees = []
        for _ in range(self.n_trees):
            indices = rng.sample(range(len(rows)), psi)
            trees.append(_build_tree(rows, dim, indices, height_limit, rng))
        self._trees = trees
        self._dim = dim
        self._psi = psi
        return self

    # {
    #   "責務": {"score": "点ごとに外れ値のスコアを計算する"},
    #   "処理": [
    #     "fit 済みか確かめ、未学習なら RuntimeError を送出する",
    #     "点群を検査し、次元が fit の点と違えば ValueError を送出する",
    #     "各点について、全ての木の経路長の平均 E(h) を求める",
    #     "c(部分標本数) が 0 なら全点を 0.5 にする（点が 1 つだけの場合）",
    #     "それ以外は 2 の -E(h) / c(部分標本数) 乗をスコアにする"
    #   ],
    #   "引数": {"points": "スコアを求める点群（数値の list か tuple の列）"},
    #   "戻り値": {
    #     "scores": "点の順番どおりに並んだスコアの list[float]（0 より大きく 1 以下）"
    #   },
    #   "エラー": {
    #     "RuntimeError": "fit を呼んでいない",
    #     "TypeError": "点群や座標の型が仕様と違う",
    #     "ValueError": "次元の不一致、次元 0、または座標が有限でない"
    #   },
    #   "補足": [
    #     "空の点群を渡したときは空の list を返す",
    #     "大きいほど外れ値（1 に近いほど孤立しやすい）"
    #   ]
    # }
    def score(self, points):
        if self._trees is None:
            raise RuntimeError("score の前に fit を呼んでください")
        rows, dim = _check_points(points)
        if not rows:
            return []
        if dim != self._dim:
            raise ValueError("点の次元が fit の点と一致しません")
        normalizer = _c(self._psi)
        scores = []
        for x in rows:
            # 全ての木の経路長の平均を求める
            total = sum(_path_length(tree, x) for tree in self._trees)
            average = total / len(self._trees)
            # 点が 1 つだけの学習では正規化の値が 0 になるため、中立の 0.5 にする
            if normalizer == 0.0:
                scores.append(0.5)
            else:
                scores.append(2.0 ** (-average / normalizer))
        return scores


# {
#   "責務": {"anomaly_scores": "点群から孤立化森を作り、同じ点群の外れ値スコアを返す"},
#   "処理": [
#     "引数を検査し、点群が空なら空の list を返す",
#     "IsolationForest を作り、点群で fit する",
#     "同じ点群を score して結果を返す"
#   ],
#   "引数": {
#     "points": "スコアを求める点群（数値の list か tuple の列）",
#     "n_trees": "木の本数（1 以上の int、既定 100）",
#     "sample_size": "木 1 本あたりの部分標本数（2 以上の int、既定 256）",
#     "seed": "乱数の seed（int、既定 0）"
#   },
#   "戻り値": {"scores": "点の順番どおりのスコアの list[float]"},
#   "エラー": {
#     "TypeError": "型が仕様と違う（bool を含む）",
#     "ValueError": "n_trees または sample_size が範囲外、次元の不一致、または座標が有限でない"
#   },
#   "補足": ["同じ引数なら、同じ結果になる"]
# }
def anomaly_scores(points, n_trees=100, sample_size=_DEFAULT_SAMPLE_SIZE, seed=0):
    # 引数の型と範囲は IsolationForest の作成時に確かめる（空の点群より先に確かめる）
    forest = IsolationForest(n_trees=n_trees, sample_size=sample_size, seed=seed)
    rows, _ = _check_points(points)
    if not rows:
        return []
    return forest.fit(points).score(points)
