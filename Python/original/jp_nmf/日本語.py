"""jp_nmf の日本語別名モジュール。

関数の本体は jp_nmf.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

try:
    # パッケージとして読み込まれた場合
    from .jp_nmf import nmf_error, nmf_factorize
except ImportError:
    # このフォルダを直接 sys.path に置いた場合（unittest の discover など）
    from jp_nmf import nmf_error, nmf_factorize

# 行列を基底と係数に分解する（nmf_factorize と同じ関数）
非負値行列因子分解 = nmf_factorize

# 再構成の Frobenius 誤差を返す（nmf_error と同じ関数）
非負値行列因子分解_誤差 = nmf_error
