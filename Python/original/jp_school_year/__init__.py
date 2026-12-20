"""jp_school_year パッケージ。公開する関数を再輸出する。"""

from .jp_school_year import school_age, school_grade, school_stage

__all__ = ["school_grade", "school_stage", "school_age"]
