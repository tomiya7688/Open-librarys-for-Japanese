# {
#   "責務": { "jp_ppmi パッケージ": "英語名の ppmi と pmi を外部へ再公開する" },
#   "処理": ["jp_ppmi モジュールから ppmi と pmi を読み込み、__all__ に登録する"],
#   "補足": ["日本語の別名は 日本語 モジュールで提供する"]
# }
from .jp_ppmi import ppmi, pmi

__all__ = ["ppmi", "pmi"]
