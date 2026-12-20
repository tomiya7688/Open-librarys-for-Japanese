"""jp_ruby_strip の日本語別名モジュール。

関数の本体は jp_ruby_strip.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

from jp_ruby_strip import extract_ruby, strip_ruby

# ruby 要素からルビを除き、本文だけを残す（strip_ruby と同じ関数）
ルビ除去 = strip_ruby

# ruby 要素ごとに (本文, ルビ) の組のリストを返す（extract_ruby と同じ関数）
ルビ抽出 = extract_ruby
