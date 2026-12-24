# jp_perplexity パッケージの公開窓口。英語名の PerplexityModel を再公開する。
# 日本語の別名は 日本語.py で定義している。
try:
    # パッケージとして読み込まれたときは相対 import を使う
    from .jp_perplexity import PerplexityModel
except ImportError:
    # 同じフォルダをモジュールの置き場所として直接読み込むときの予備
    from jp_perplexity import PerplexityModel

__all__ = ["PerplexityModel"]
