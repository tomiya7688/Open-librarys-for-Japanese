"""jp_collocation パッケージの公開窓口です。

英語名の関数を再公開します。日本語名は 日本語 モジュールから使えます。
"""

from .jp_collocation import chi_square, collocations, log_likelihood, pmi

# 外部に公開する英語名の一覧です。
__all__ = ["pmi", "chi_square", "log_likelihood", "collocations"]
