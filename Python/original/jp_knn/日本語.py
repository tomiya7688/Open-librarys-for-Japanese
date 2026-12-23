"""jp_knn の日本語別名モジュール。

クラスと関数の本体は jp_knn.py にあり、ここでは同じオブジェクトに日本語名を付けるだけです。
"""

try:
    # パッケージとして読み込まれた場合
    from .jp_knn import KNNClassifier, predict_one
except ImportError:
    # このフォルダを直接 sys.path に置いた場合（unittest の discover など）
    from jp_knn import KNNClassifier, predict_one

# k 近傍分類器（KNNClassifier と同じクラス）
k_近傍分類器 = KNNClassifier

# 1 点の予測（predict_one と同じ関数）
# 先頭が数字の名前は識別子として書けないため、globals() に登録する
globals()["1_点の予測"] = predict_one
