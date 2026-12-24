# {
#   "責務": { "jp_mrr": "パッケージの公開名を英語名の mean_reciprocal_rank に集約する" },
#   "処理": ["jp_mrr モジュールの mean_reciprocal_rank を再公開する"],
#   "補足": ["日本語の別名は 日本語 モジュールで提供する"]
# }
from .jp_mrr import mean_reciprocal_rank

__all__ = ["mean_reciprocal_rank"]
