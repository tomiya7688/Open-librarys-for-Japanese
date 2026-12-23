"""日本語名の別名モジュール: 区点・文字・JIS X 0208 判定の関数を日本語の名前で公開する。

中身は jp_kuten.py の関数そのものを束ねるだけで、関数オブジェクトは英語名と同一である。
"""

# パッケージ経由（jp_kuten.日本語）でも、同じフォルダを直接 path に入れた場合でも読めるようにする
try:
    from .jp_kuten import char_to_kuten, is_jis_x0208, kuten_to_char
except ImportError:
    from jp_kuten import char_to_kuten, is_jis_x0208, kuten_to_char

# {
#   "責務": {"区点から文字": "kuten_to_char の日本語の別名"},
#   "補足": ["英語名と同じ関数オブジェクトを指す（複製しない）"]
# }
区点から文字 = kuten_to_char

# {
#   "責務": {"文字から区点": "char_to_kuten の日本語の別名"},
#   "補足": ["英語名と同じ関数オブジェクトを指す（複製しない）"]
# }
文字から区点 = char_to_kuten

# {
#   "責務": {"JIS X 0208 判定": "is_jis_x0208 の日本語の別名"},
#   "補足": ["英語名と同じ関数オブジェクトを指す（複製しない）"]
# }
JIS_X_0208_判定 = is_jis_x0208

# 日本語の別名を公開する名前の一覧（JIS X 0208 判定は識別子として使えるよう下線で繋いだ名前も用意する）
__all__ = ["区点から文字", "文字から区点", "JIS_X_0208_判定"]
