"""jp_simhash の日本語別名モジュール。

関数の本体は jp_simhash.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

try:
    # パッケージとして読み込まれた場合
    from .jp_simhash import simhash, hamming_distance, is_near_duplicate
except ImportError:
    # このフォルダを直接 sys.path に置いた場合（unittest の discover など）
    from jp_simhash import simhash, hamming_distance, is_near_duplicate

# 文字 n-gram の SimHash 指紋を返す（simhash と同じ関数）
指紋 = simhash

# 2 つの指紋のビットの違いの数を返す（hamming_distance と同じ関数）
ハミング距離 = hamming_distance

# ハミング距離が閾値以下なら True を返す（is_near_duplicate と同じ関数）
近い重複か = is_near_duplicate
