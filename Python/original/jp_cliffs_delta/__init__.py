# {
#   "責務": "パッケージの英語名を利用者へ再公開する",
#   "処理": "jp_cliffs_delta モジュールから cliffs_delta を取り込み、__all__ に載せる",
#   "引数": "なし",
#   "戻り値": "なし（パッケージの名前空間に cliffs_delta を置く）",
#   "エラー": "なし",
#   "補足": "日本語の別名は日本語モジュールで提供する"
# }
from .jp_cliffs_delta import cliffs_delta

__all__ = ["cliffs_delta"]
