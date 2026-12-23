# jp_jaro_winkler の日本語の別名をまとめるモジュールです。
# 別名は英語名と同じ関数オブジェクトを指すため、動作は変わりません。
# 別名は識別子にできるよう、空白の代わりに _ を使います。

# 同じパッケージ内から読み込まれた場合は相対 import を使い、
# このディレクトリを直接読み込んだ場合（テストなど）は絶対 import にフォールバックします。
try:
    from .jp_jaro_winkler import jaro, jaro_winkler
except ImportError:
    from jp_jaro_winkler import jaro, jaro_winkler

# ジャロ類似度（jaro の日本語名）
ジャロ = jaro

# ジャロ・ウィンクラー類似度（jaro_winkler の日本語名）
ジャロ_ウィンクラー = jaro_winkler
