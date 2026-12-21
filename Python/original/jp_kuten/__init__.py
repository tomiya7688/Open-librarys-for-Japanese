"""jp_kuten パッケージ: JIS X 0208 の区点と文字の相互変換を英語名で再公開する。

実体は jp_kuten.py にある。日本語の別名は 日本語.py を参照。
"""

from .jp_kuten import char_to_kuten, is_jis_x0208, kuten_to_char

__all__ = ["kuten_to_char", "char_to_kuten", "is_jis_x0208"]
