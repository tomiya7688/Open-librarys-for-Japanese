"""jp_constellation の日本語別名モジュール。

関数の本体は jp_constellation.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

from jp_constellation import all_constellations, constellation, constellation_of

# 月と日から星座（constellation と同じ関数）
星座 = constellation

# 生年月日から星座（constellation_of と同じ関数）
生年月日の星座 = constellation_of

# 12 星座の一覧（all_constellations と同じ関数）
全星座 = all_constellations
