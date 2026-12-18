"""japanese_text の日本語別名モジュール。

関数の本体は japanese_text.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

from japanese_text import (
    normalize_japanese,
    to_fullwidth_ascii,
    to_halfwidth_ascii,
    to_hiragana,
    to_katakana,
)

# 半角英数に変換（to_halfwidth_ascii と同じ関数）
半角英数に変換 = to_halfwidth_ascii

# 全角英数に変換（to_fullwidth_ascii と同じ関数）
全角英数に変換 = to_fullwidth_ascii

# カタカナに変換（to_katakana と同じ関数）
カタカナに変換 = to_katakana

# ひらがなに変換（to_hiragana と同じ関数）
ひらがなに変換 = to_hiragana

# 日本語を正規化（normalize_japanese と同じ関数）
日本語を正規化 = normalize_japanese
