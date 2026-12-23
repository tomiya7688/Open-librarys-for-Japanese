"""jp_knn パッケージ。公開する関数とクラスを再輸出する。"""

from .jp_knn import KNNClassifier, predict_one

__all__ = ["KNNClassifier", "predict_one"]
