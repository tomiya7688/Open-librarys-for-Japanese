"""jp_ruby の日本語別名モジュール。

関数の本体は jp_ruby.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

from jp_ruby import escape, ruby, ruby_text

# 振り仮名の HTML を作る（ruby と同じ関数）
ルビ = ruby

# (本文, 読み) の組の列から HTML を作る（ruby_text と同じ関数）
ルビ文 = ruby_text

# HTML の特殊文字をエスケープする（escape と同じ関数）
エスケープ = escape
