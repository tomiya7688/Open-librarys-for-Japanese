"""jp_kmeans の日本語別名モジュール。

関数の本体は jp_kmeans.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

try:
    # パッケージとして読み込まれた場合
    from .jp_kmeans import inertia, kmeans
except ImportError:
    # このフォルダを直接 sys.path に置いた場合（unittest の discover など）
    from jp_kmeans import inertia, kmeans

# 文書をクラスタに分けたときの、クラスタ番号の list（kmeans と同じ関数）
クラスタ分け = kmeans

# クラスタ内の距離の二乗の和（inertia と同じ関数）
クラスタ内二乗和 = inertia
