"""jp_heaps_fit の日本語別名モジュール。

関数の本体は jp_heaps_fit.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

try:
    # パッケージとして読み込まれた場合
    from .jp_heaps_fit import heaps_fit, vocabulary_growth
except ImportError:
    # このフォルダを直接 sys.path に置いた場合（unittest の discover など）
    from jp_heaps_fit import heaps_fit, vocabulary_growth

# 語彙の増え方に Heaps の法則を当てはめ、K・β・r2 を返す（heaps_fit と同じ関数）
ヒープス当てはめ = heaps_fit

# 文字数ごとの異なり文字数の列を返す（vocabulary_growth と同じ関数）
語彙の増え方 = vocabulary_growth
