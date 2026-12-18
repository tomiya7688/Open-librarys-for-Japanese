"""kanji_eto の日本語別名モジュール。

関数の本体は kanji_eto.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

from kanji_eto import eto, eto_name, zodiac_animal

# 西暦から十干と十二支の組を返す（eto と同じ関数）
干支 = eto

# 西暦から「丙午」のような干支の文字列を返す（eto_name と同じ関数）
干支名 = eto_name

# 西暦から十二支の動物名を返す（zodiac_animal と同じ関数）
十二支の動物 = zodiac_animal
