# {
#   "責務": { "jp_mcnemar": "パッケージの公開名（英語名）を再公開する" },
#   "処理": ["jp_mcnemar.py の mcnemar_test を読み込み、__all__ に載せる"],
#   "引数": {},
#   "戻り値": {},
#   "補足": ["日本語の別名は 日本語.py の マクネマー検定 で提供する"]
# }
from .jp_mcnemar import mcnemar_test

__all__ = ["mcnemar_test"]
