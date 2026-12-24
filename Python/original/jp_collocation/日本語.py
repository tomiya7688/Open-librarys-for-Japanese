"""jp_collocation の日本語の別名を定義するモジュールです。

各別名は英語名の関数オブジェクトと同じものを指します。
別名は識別子として使えるように、名前に空白を含めていません。
"""

# パッケージとして読み込まれた時は相対 import を使い、
# 単独のモジュールとして読み込まれた時は絶対 import に戻る。
try:
    from .jp_collocation import chi_square, collocations, log_likelihood, pmi
except ImportError:
    from jp_collocation import chi_square, collocations, log_likelihood, pmi

# 相互情報量（pmi）の日本語名です。
相互情報量 = pmi
# カイ二乗値（chi_square）の日本語名です。
カイ二乗値 = chi_square
# 対数尤度比（log_likelihood）の日本語名です。
対数尤度比 = log_likelihood
# 連語の一覧（collocations）の日本語名です。
連語 = collocations

# 外部に公開する日本語名の一覧です。
__all__ = ["相互情報量", "カイ二乗値", "対数尤度比", "連語"]
