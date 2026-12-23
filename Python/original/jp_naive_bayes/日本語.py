"""jp_naive_bayes の日本語別名モジュール。

クラスの本体は jp_naive_bayes.py にあり、ここでは同じクラスオブジェクトに日本語名を付けるだけです。
"""

try:
    # パッケージとして読み込まれた場合
    from .jp_naive_bayes import NaiveBayes
except ImportError:
    # このフォルダを直接 sys.path に置いた場合（unittest の discover など）
    from jp_naive_bayes import NaiveBayes

# 文字 n-gram のナイーブベイズ（NaiveBayes と同じクラス）
ナイーブベイズ = NaiveBayes
