"""jp_slug の日本語別名モジュール。

関数の本体は jp_slug.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

from jp_slug import is_slug, to_slug

# タイトルをスラッグにする（to_slug と同じ関数）
スラッグ化 = to_slug

# 文字列がスラッグの形かを判定する（is_slug と同じ関数）
スラッグ検査 = is_slug
