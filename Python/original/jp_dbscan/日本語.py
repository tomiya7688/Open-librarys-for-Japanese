# jp_dbscan の日本語の別名を定義するモジュール。
# 別名は英語名と同じ関数オブジェクトを指す。識別子にできるよう、名前に空白は使わない。

try:
    # パッケージとして読み込まれた場合
    from .jp_dbscan import dbscan, jaccard_distance
except ImportError:
    # このフォルダを直接 sys.path に入れて読み込まれた場合
    from jp_dbscan import dbscan, jaccard_distance

# dbscan の日本語名（密度に基づくクラスタリング）
密度クラスタリング = dbscan

# jaccard_distance の日本語名（ジャッカード距離）
ジャッカード距離 = jaccard_distance
