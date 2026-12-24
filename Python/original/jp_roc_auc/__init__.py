# {
#   "責務": { "パッケージ jp_roc_auc": "英語名の roc_auc を利用者に再公開する" },
#   "処理": ["jp_roc_auc.roc_auc を読み込み、パッケージの公開名に含める"],
#   "補足": ["日本語名は 日本語 モジュールから ROC曲線下面積 として使える"]
# }
from .jp_roc_auc import roc_auc

__all__ = ["roc_auc"]
