"""jp_bayes_ab の英語名を再公開するパッケージ初期化ファイルです。"""

try:
    from .jp_bayes_ab import prob_b_better
except ImportError:
    # 単独のファイルとして読み込まれた場合の取り込み
    from jp_bayes_ab import prob_b_better


# {
#   "責務": "英語名 prob_b_better を公開する",
#   "処理": "jp_bayes_ab.prob_b_better を再公開し、__all__ に登録する",
#   "引数": "なし（モジュール変数）",
#   "戻り値": "なし（モジュール変数 prob_b_better を提供する）",
#   "エラー": "なし",
#   "補足": "公開名は設計書の公開関数表に従う"
# }
__all__ = ["prob_b_better"]
