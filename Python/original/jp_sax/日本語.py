"""jp_sax の日本語別名モジュール。

関数の本体は jp_sax.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

try:
    # パッケージとして読み込まれた場合
    from .jp_sax import sax_mindist, sax_transform
except ImportError:
    # このフォルダを直接 sys.path に置いた場合（unittest の discover など）
    from jp_sax import sax_mindist, sax_transform

# 時系列を記号列に変換する（sax_transform と同じ関数）
記号化時系列 = sax_transform

# 2 つの記号列の距離の下限を求める（sax_mindist と同じ関数）。中黒を含まない別名
記号化時系列_距離下限 = sax_mindist
