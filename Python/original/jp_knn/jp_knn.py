"""k 近傍法（k-NN）で点を分類する（標準ライブラリの math と collections のみ）。

距離はユークリッド距離を自前で計算する。得票は最も近い k 点のラベルの多数決で決める。
出典は Cover と Hart（1967）の k-NN。
"""

import math
from collections import Counter

# 既定の近傍数
_DEFAULT_K = 3


# {
#   "責務": {"_check_point": "1 点を数値の tuple に変換し、成分を検査する"},
#   "処理": [
#     "point が list か tuple でなければ TypeError を送出する",
#     "空の点は ValueError を送出する",
#     "各成分が int か float（bool を除く）でなければ TypeError を送出する",
#     "各成分が有限な数（NaN と無限大を除く）でなければ ValueError を送出する",
#     "成分を float にした tuple を返す"
#   ],
#   "引数": {"point": "検査する 1 点（数値の list または tuple）"},
#   "戻り値": {"coords": "成分を float にした tuple"},
#   "エラー": {
#     "TypeError": "point が list か tuple でない、または成分が数値でない（bool を含む）",
#     "ValueError": "点が空、成分が NaN・無限大、または float に変換できない"
#   },
#   "補足": ["次元が学習データと一致するかは呼び出し元で確かめる"]
# }
def _check_point(point):
    # list と tuple 以外は受け付けない
    if not isinstance(point, (list, tuple)):
        raise TypeError("point は list または tuple である必要があります")
    # 次元 0 の点は距離を定義できないため拒否する
    if len(point) == 0:
        raise ValueError("point は 1 次元以上である必要があります")
    coords = []
    for value in point:
        # bool は数値として扱わず拒否する
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("point の成分は int または float である必要があります")
        try:
            number = float(value)
        except OverflowError:
            # 非常に大きい int は float にできないので、有限な数として扱わない
            raise ValueError("point の成分は有限な数である必要があります")
        # NaN と無限大は距離の比較を壊すため拒否する
        if not math.isfinite(number):
            raise ValueError("point の成分は有限な数である必要があります")
        coords.append(number)
    return tuple(coords)


# {
#   "責務": {"_check_points": "点の list を検査し、各点を tuple にする"},
#   "処理": [
#     "points が list か tuple でなければ TypeError を送出する",
#     "各要素を _check_point で検査して tuple にする",
#     "全ての点の次元が同じでなければ ValueError を送出する"
#   ],
#   "引数": {"points": "検査する点の list（各要素は数値の list か tuple）"},
#   "戻り値": {"coords_list": "tuple の list。空の入力には空の list を返す"},
#   "エラー": {
#     "TypeError": "points が list か tuple でない、または点の型が仕様と違う",
#     "ValueError": "点の成分が範囲外、または点どうしの次元が違う"
#   },
#   "補足": ["空の points は有効な入力として空の list を返す"]
# }
def _check_points(points):
    # 外側は list か tuple だけを受け付ける
    if not isinstance(points, (list, tuple)):
        raise TypeError("points は list または tuple である必要があります")
    coords_list = [_check_point(point) for point in points]
    # 点どうしの次元が揃っているか確かめる（距離を計算できるようにするため）
    if coords_list:
        dim = len(coords_list[0])
        for coords in coords_list:
            if len(coords) != dim:
                raise ValueError("すべての点の次元は同じである必要があります")
    return coords_list


# {
#   "責務": {"_distance": "2 点のユークリッド距離を計算する"},
#   "処理": [
#     "成分ごとの差の二乗を足し合わせる",
#     "合計の平方根を返す"
#   ],
#   "引数": {
#     "a": "1 点目の成分の tuple",
#     "b": "2 点目の成分の tuple（a と同じ次元）"
#   },
#   "戻り値": {"distance": "ユークリッド距離（0 以上の float）"},
#   "補足": ["次元の一致は呼び出し元で確かめる"]
# }
def _distance(a, b):
    # 成分ごとの差の二乗を合計する
    total = 0.0
    for x, y in zip(a, b):
        total += (x - y) * (x - y)
    return math.sqrt(total)


# {
#   "責務": {"KNNClassifier": "k 近傍法の分類器を作り、学習と予測を行う"},
#   "処理": [
#     "__init__ で近傍数 k を検査して保持する",
#     "fit で点とラベルを検査し、学習データとして保存する",
#     "predict で各点のラベルを多数決で求める"
#   ],
#   "フィールド": {
#     "k": "近傍数（1 以上の int）",
#     "_points": "学習点の tuple の list。fit 前は None",
#     "_labels": "学習点に対応するラベルの list。fit 前は None",
#     "_dim": "学習点の次元。fit 前は None"
#   },
#   "副作用": "fit は学習データ（_points・_labels・_dim）を置き換える",
#   "エラー": {
#     "TypeError": "k が int でない（bool を含む）",
#     "ValueError": "k が 1 未満。fit で k が学習点数を超えるか、長さが一致しない場合も含む",
#     "RuntimeError": "fit の前に predict を呼んだ場合"
#   },
#   "補足": [
#     "得票が同数のときは、同数のラベルのうち最も近い点のラベルを採用する",
#     "それでも決まらないときは、学習データの先頭に近い点のラベルを採用する"
#   ]
# }
class KNNClassifier:
    # {
    #   "責務": {"__init__": "近傍数 k を検査して、分類器を未学習の状態で作る"},
    #   "処理": [
    #     "k が int（bool を除く）でなければ TypeError を送出する",
    #     "k が 1 未満なら ValueError を送出する",
    #     "学習データを None にして未学習の状態にする"
    #   ],
    #   "引数": {"k": "近傍数（1 以上の int、既定 3）"},
    #   "戻り値": {"result": "なし（コンストラクタ）"},
    #   "エラー": {
    #     "TypeError": "k が int でない",
    #     "ValueError": "k が 1 未満"
    #   },
    #   "補足": ["k が学習点数以下かは fit で確かめる"]
    # }
    def __init__(self, k=_DEFAULT_K):
        # bool は int の部分類だが、フラグを近傍数として渡した誤りを防ぐため拒否する
        if isinstance(k, bool) or not isinstance(k, int):
            raise TypeError("k は int である必要があります")
        if k < 1:
            raise ValueError("k は 1 以上である必要があります")
        self.k = k
        # 学習前は None のままにし、predict で未学習を検出する
        self._points = None
        self._labels = None
        self._dim = None

    # {
    #   "責務": {"fit": "点とラベルを検査して学習データとして保存する"},
    #   "処理": [
    #     "points と labels の型と点の値を検査する",
    #     "points と labels の長さが一致しなければ ValueError を送出する",
    #     "k が学習点数を超えるなら ValueError を送出する",
    #     "検査が通ってから学習データを置き換える（失敗時は以前の状態のまま）"
    #   ],
    #   "引数": {
    #     "points": "学習点の list（各要素は数値の list か tuple）",
    #     "labels": "学習点と同じ長さのラベルの list（ハッシュ可能な値）"
    #   },
    #   "戻り値": {"result": "自分自身（self）"},
    #   "エラー": {
    #     "TypeError": "points か labels の型が仕様と違う、またはラベルがハッシュ不可",
    #     "ValueError": "長さが一致しない、k が学習点数を超える、または点の値が範囲外"
    #   },
    #   "副作用": "学習データ（_points・_labels・_dim）を置き換える",
    #   "補足": ["fit を繰り返し呼ぶと、そのたびに学習データが置き換わる"]
    # }
    def fit(self, points, labels):
        coords_list = _check_points(points)
        if not isinstance(labels, (list, tuple)):
            raise TypeError("labels は list または tuple である必要があります")
        if len(coords_list) != len(labels):
            raise ValueError("points と labels の長さは一致する必要があります")
        # k は 1 以上なので、学習点が 0 個の場合もここで弾かれる
        if self.k > len(coords_list):
            raise ValueError("k は学習点の数以下である必要があります")
        # ラベルは得票の集計に使うため、ハッシュ可能である必要がある
        for label in labels:
            hash(label)
        # 検査がすべて通ってから状態を置き換える
        self._points = coords_list
        self._labels = list(labels)
        self._dim = len(coords_list[0])
        return self

    # {
    #   "責務": {"predict": "各点のラベルを予測する"},
    #   "処理": [
    #     "fit 済みかを確かめる",
    #     "points を検査し、次元が学習データと一致するか確かめる",
    #     "各点について _predict_coords でラベルを求める"
    #   ],
    #   "引数": {"points": "予測する点の list（各要素は数値の list か tuple）"},
    #   "戻り値": {"labels": "points の順番どおりのラベルの list。空の入力には空の list"},
    #   "エラー": {
    #     "TypeError": "points の型が仕様と違う",
    #     "ValueError": "点の値が範囲外、または次元が学習データと違う",
    #     "RuntimeError": "fit の前に呼んだ場合"
    #   },
    #   "補足": ["同じ入力に対して、結果は常に同じになる"]
    # }
    def predict(self, points):
        self._require_fitted()
        coords_list = _check_points(points)
        labels = []
        for coords in coords_list:
            self._check_dim(coords)
            labels.append(self._predict_coords(coords))
        return labels

    # {
    #   "責務": {"_require_fitted": "学習済みかを確かめる"},
    #   "処理": ["学習データがまだ無ければ RuntimeError を送出する"],
    #   "引数": {"self": "分類器自身"},
    #   "戻り値": {"result": "なし（検査のみ）"},
    #   "エラー": {"RuntimeError": "fit の前に呼ばれた場合"},
    #   "補足": ["学習点は 1 個以上なので、None かどうかだけで判定できる"]
    # }
    def _require_fitted(self):
        if self._points is None:
            raise RuntimeError("fit を呼んでから予測してください")

    # {
    #   "責務": {"_check_dim": "点の次元が学習データと一致するか確かめる"},
    #   "処理": ["次元が学習データと違えば ValueError を送出する"],
    #   "引数": {"coords": "検査する 1 点の成分の tuple"},
    #   "戻り値": {"result": "なし（検査のみ）"},
    #   "エラー": {"ValueError": "次元が学習データと違う"},
    #   "補足": ["呼び出し前に _require_fitted で学習済みを確かめておく"]
    # }
    def _check_dim(self, coords):
        if len(coords) != self._dim:
            raise ValueError("点の次元が学習データと一致しません")

    # {
    #   "責務": {"_predict_coords": "1 点のラベルを k 近傍の多数決で求める"},
    #   "処理": [
    #     "学習点を (距離, 学習データの番号) の順に並べ、先頭 k 点を近傍にする",
    #     "近傍のラベルを数え、最多得票のラベルの集合を求める",
    #     "得票が 1 つに決まればそのラベルを返す",
    #     "同数なら、各ラベルで最も近い近傍（順位が一番早いもの）を比べ、近い方を返す"
    #   ],
    #   "引数": {"coords": "予測する 1 点の成分の tuple（学習データと同じ次元）"},
    #   "戻り値": {"label": "予測したラベル"},
    #   "補足": [
    #     "距離が同じ点は学習データの番号が小さい方を先にする",
    #     "同数のラベルどうしは、最も近い点の順位が早い方を採用する（学習データの先頭に近い方）"
    #   ]
    # }
    def _predict_coords(self, coords):
        # (距離, 学習データの番号) の順に並べ、先頭 k 点を近傍とする
        order = sorted(
            range(len(self._points)),
            key=lambda i: (_distance(coords, self._points[i]), i),
        )
        neighbors = order[: self.k]

        # 近傍のラベルごとの得票数を数える
        votes = Counter(self._labels[i] for i in neighbors)
        top = max(votes.values())
        tied = {label for label, count in votes.items() if count == top}
        if len(tied) == 1:
            return next(iter(tied))

        # 同数のとき、各ラベルの最も近い近傍の順位（neighbors 内の位置）を求める
        # neighbors は近い順に並んでいるので、最初に現れた位置が最も近い点になる
        first_rank = {}
        for rank, i in enumerate(neighbors):
            label = self._labels[i]
            if label in tied and label not in first_rank:
                first_rank[label] = rank
        return min(tied, key=lambda label: first_rank[label])


# {
#   "責務": {"predict_one": "1 点のラベルを予測する"},
#   "処理": [
#     "model が KNNClassifier でなければ TypeError を送出する",
#     "fit 済みかを確かめる",
#     "point を検査し、次元が学習データと一致するか確かめる",
#     "model の多数決でラベルを求める"
#   ],
#   "引数": {
#     "model": "fit 済みの KNNClassifier",
#     "point": "予測する 1 点（数値の list か tuple）"
#   },
#   "戻り値": {"label": "予測したラベル"},
#   "エラー": {
#     "TypeError": "model が KNNClassifier でない、または point の型が仕様と違う",
#     "ValueError": "点の値が範囲外、または次元が学習データと違う",
#     "RuntimeError": "model が未学習の場合"
#   },
#   "補足": ["複数点をまとめて予測するときは KNNClassifier.predict を使う"]
# }
def predict_one(model, point):
    if not isinstance(model, KNNClassifier):
        raise TypeError("model は KNNClassifier である必要があります")
    model._require_fitted()
    coords = _check_point(point)
    model._check_dim(coords)
    return model._predict_coords(coords)
