"""jp_isolation_forest の日本語別名モジュール。

クラスと関数の本体は jp_isolation_forest.py にあり、ここでは同じオブジェクトに日本語名を付けるだけです。
"""

try:
    # パッケージとして読み込まれた場合
    from .jp_isolation_forest import IsolationForest, anomaly_scores
except ImportError:
    # このフォルダを直接 sys.path に置いた場合（unittest の discover など）
    from jp_isolation_forest import IsolationForest, anomaly_scores

# 孤立化森（IsolationForest と同じクラス）
孤立化森 = IsolationForest

# 点ごとの外れ値スコアを返す（anomaly_scores と同じ関数）
異常スコア = anomaly_scores
