"""jp_kneser_ney の日本語別名モジュール。

クラスと関数の本体は jp_kneser_ney.py にあり、ここでは同じオブジェクトに日本語名を付けるだけです。
"""

try:
    # パッケージとして読み込まれた場合
    from .jp_kneser_ney import KneserNeyModel, perplexity
except ImportError:
    # このフォルダを直接 sys.path に置いた場合（unittest の discover など）
    from jp_kneser_ney import KneserNeyModel, perplexity

# 平滑化つきの確率モデル（KneserNeyModel と同じクラス）
平滑化モデル = KneserNeyModel

# テキストに対する平均の複雑さ（perplexity と同じ関数）
複雑さ = perplexity
