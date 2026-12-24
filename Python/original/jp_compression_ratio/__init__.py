# jp_compression_ratio パッケージの公開窓口です。
# 英語名の関数を再公開します。日本語の別名は 日本語.py にあります。
#
# 公開する名前:
#   compression_ratio: 文字列の圧縮率を返す
#   normalized_compression_distance: 2つの文字列の正規化圧縮距離を返す

from .jp_compression_ratio import compression_ratio, normalized_compression_distance

__all__ = ["compression_ratio", "normalized_compression_distance"]
