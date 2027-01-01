"""jp_hmm の日本語別名モジュール。

関数の本体は jp_hmm.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

try:
    # パッケージとして読み込まれた場合
    from .jp_hmm import hmm_backward, hmm_forward, hmm_posterior
except ImportError:
    # このフォルダを直接 sys.path に置いた場合（unittest の discover など）
    from jp_hmm import hmm_backward, hmm_forward, hmm_posterior

# 観測列の対数尤度を前向きのアルゴリズムで求める（hmm_forward と同じ関数）
隠れマルコフ_前向き = hmm_forward

# 後ろ向き変数を求める（hmm_backward と同じ関数）
隠れマルコフ_後ろ向き = hmm_backward

# 各時刻の事後確率を求める（hmm_posterior と同じ関数）
隠れマルコフ_事後確率 = hmm_posterior
