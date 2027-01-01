"""jp_sanitize_text の日本語の別名を定義するモジュールです。

完全な安全性は保証しません。
"""

# パッケージとして読み込まれた場合と、ディレクトリ直下から直接読み込まれた場合の両方に対応する
try:
    from .jp_sanitize_text import strip_dangerous
except ImportError:
    from jp_sanitize_text import strip_dangerous

# 日本語の別名。関数そのものを指すため、動作は strip_dangerous と同じです。
危険要素除去 = strip_dangerous
