"""jp_otsu の日本語別名モジュール。

関数の本体は jp_otsu.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

try:
    # パッケージとして読み込まれた場合
    from .jp_otsu import otsu_threshold, split_by_otsu
except ImportError:
    # このフォルダを直接 sys.path に置いた場合（unittest の discover など）
    from jp_otsu import otsu_threshold, split_by_otsu

# 群間分散が最大になる閾値を返す（otsu_threshold と同じ関数）
大津の閾値 = otsu_threshold

# 閾値以下と超える値の 2 つの list を返す（split_by_otsu と同じ関数）
大津の分割 = split_by_otsu
