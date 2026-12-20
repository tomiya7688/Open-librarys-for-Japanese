"""jp_moon_phase パッケージ。公開する関数を再輸出する。"""

from .jp_moon_phase import moon_age, moon_phase_name

__all__ = ["moon_age", "moon_phase_name"]
