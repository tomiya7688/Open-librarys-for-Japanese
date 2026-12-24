"""jp_viterbi の日本語別名モジュール。

関数の本体は jp_viterbi.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

try:
    # パッケージとして読み込まれた場合
    from .jp_viterbi import log_viterbi, viterbi
except ImportError:
    # このフォルダを直接 sys.path に置いた場合（unittest の discover など）
    from jp_viterbi import log_viterbi, viterbi

# 最尤の状態系列を通常の確率で求める（viterbi と同じ関数）
最尤系列 = viterbi

# 最尤の状態系列を対数領域で求める（log_viterbi と同じ関数）
対数の最尤系列 = log_viterbi
