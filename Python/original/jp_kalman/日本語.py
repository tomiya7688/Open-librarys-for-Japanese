"""jp_kalman の日本語別名モジュール。

関数の本体は jp_kalman.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

try:
    # パッケージとして読み込まれた場合
    from .jp_kalman import kalman_filter
except ImportError:
    # このフォルダを直接 sys.path に置いた場合（unittest の discover など）
    from jp_kalman import kalman_filter

# 1 次元のカルマンフィルタ（kalman_filter と同じ関数）
カルマンフィルタ = kalman_filter
