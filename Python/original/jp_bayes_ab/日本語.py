"""jp_bayes_ab の日本語の別名を定義するモジュールです。"""

try:
    from .jp_bayes_ab import prob_b_better
except ImportError:
    # 単独のファイルとして読み込まれた場合の取り込み
    from jp_bayes_ab import prob_b_better


# {
#   "責務": "日本語の別名 ベイズA_B比較 を prob_b_better に結び付ける",
#   "処理": "prob_b_better を同じ関数オブジェクトとして別名に代入する",
#   "引数": "なし（モジュール変数）",
#   "戻り値": "なし（モジュール変数 ベイズA_B比較 を提供する）",
#   "エラー": "なし",
#   "補足": "設計書の別名「ベイズA/B比較」は斜線を含み Python の識別子にできないため、ベイズA_B比較 とする"
# }
ベイズA_B比較 = prob_b_better

__all__ = ["ベイズA_B比較"]
