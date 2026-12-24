"""jp_isolation_forest パッケージ。公開する関数とクラスを再輸出する。"""

from .jp_isolation_forest import IsolationForest, anomaly_scores

__all__ = ["IsolationForest", "anomaly_scores"]
