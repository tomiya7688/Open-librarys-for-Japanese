# jp_fisher_exact パッケージの公開名。英語名の関数と日本語の別名を再公開する。
from .jp_fisher_exact import fisher_exact
from .日本語 import フィッシャーの正確検定

__all__ = ["fisher_exact", "フィッシャーの正確検定"]
