"""jp_age パッケージ。公開する関数を再輸出する。"""

from .jp_age import age_group, full_age, kazoe_age

__all__ = ["full_age", "kazoe_age", "age_group"]
