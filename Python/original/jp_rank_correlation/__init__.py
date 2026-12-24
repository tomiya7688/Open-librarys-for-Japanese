# jp_rank_correlation パッケージの入口です。
# 英語名の関数（spearman・kendall_tau_b）を再公開します。

from .jp_rank_correlation import spearman, kendall_tau_b

__all__ = ["spearman", "kendall_tau_b"]
