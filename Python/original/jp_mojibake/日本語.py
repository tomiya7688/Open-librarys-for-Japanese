"""jp_mojibake の日本語別名モジュール。

関数の本体は jp_mojibake.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

from jp_mojibake import looks_mojibake, mojibake_score, repair_mojibake

# 文字化け度（mojibake_score と同じ関数）
文字化け度 = mojibake_score

# 文字化け判定（looks_mojibake と同じ関数）
文字化け判定 = looks_mojibake

# 文字化け修復（repair_mojibake と同じ関数）
文字化け修復 = repair_mojibake
