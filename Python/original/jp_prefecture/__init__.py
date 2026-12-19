"""jp_prefecture パッケージ。公開する関数と Prefecture を再輸出する。"""

from .jp_prefecture import Prefecture, all_prefectures, from_code, from_name, region_of

__all__ = ["Prefecture", "from_code", "from_name", "all_prefectures", "region_of"]
