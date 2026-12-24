# 日本語の別名を提供するモジュール（英語名の hits を HITS として再公開する）
from .jp_hits import hits

# 日本語の別名（HITS は hits と同じ関数を指す）
HITS = hits

# 公開する名前の一覧（日本語の別名のみ）
__all__ = ["HITS"]
