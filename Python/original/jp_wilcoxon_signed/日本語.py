"""jp_wilcoxon_signed の日本語の別名を定義するモジュールです。"""

try:
    from .jp_wilcoxon_signed import wilcoxon_signed_rank
except ImportError:
    # パッケージとして読み込まれていない場合（テストなどでモジュール単体を読む場合）
    from jp_wilcoxon_signed import wilcoxon_signed_rank


# {
#   "責務": {"ウィルコクソン符号順位検定": "wilcoxon_signed_rank の日本語の別名を提供する"},
#   "処理": ["英語名の関数を同じ対象に束ねる"],
#   "補足": ["別名は同一の関数オブジェクトを指す"]
# }
ウィルコクソン符号順位検定 = wilcoxon_signed_rank
