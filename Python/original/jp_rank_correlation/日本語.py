# 日本語の別名を提供するモジュールです。
# 英語名の関数を、日本語の名前でも呼べるように再公開します。

from jp_rank_correlation import spearman, kendall_tau_b

# スピアマンの順位相関係数（spearman の別名）
スピアマン = spearman

# ケンドールの τ-b（kendall_tau_b の別名）
ケンドール_タウ_B = kendall_tau_b
