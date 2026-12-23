"""jp_lof の日本語別名モジュール。

関数の本体は jp_lof.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

try:
    # パッケージとして読み込まれた場合
    from .jp_lof import local_outlier_factor, outlier_indices
except ImportError:
    # このフォルダを直接 sys.path に置いた場合（unittest の discover など）
    from jp_lof import local_outlier_factor, outlier_indices

# 各点の局所外れ値因子を返す（local_outlier_factor と同じ関数）
局所外れ値因子 = local_outlier_factor

# LOF が閾値を超える点の番号を返す（outlier_indices と同じ関数）
外れ値の番号 = outlier_indices
