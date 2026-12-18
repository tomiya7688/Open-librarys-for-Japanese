# 日本語の別名を定義するモジュールです。
# 関数を別名に代入するだけで、変換の処理は kanji_numeral.py にあります。

try:
    from .kanji_numeral import to_arabic, to_daiji, to_kanji
except ImportError:
    # このフォルダを直接実行・インポートした時の読み込み
    from kanji_numeral import to_arabic, to_daiji, to_kanji

# 整数を漢数字に変換する（to_kanji の別名）
漢数字に変換 = to_kanji
# 漢数字を算用数字（整数）に変換する（to_arabic の別名）
算用数字に変換 = to_arabic
# 整数を大字に変換する（to_daiji の別名）
大字に変換 = to_daiji
