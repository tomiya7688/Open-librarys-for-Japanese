"""jp_readability の日本語別名モジュール。

関数の本体は jp_readability.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

try:
    # パッケージとして読み込まれた場合
    from .jp_readability import text_features
except ImportError:
    # ディレクトリを直接の対象にして読み込まれた場合
    from jp_readability import text_features

# 文章特徴（text_features と同じ関数）
文章特徴 = text_features
