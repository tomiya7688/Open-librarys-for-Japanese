"""圧縮率と正規化圧縮距離（NCD）を計算するモジュールです。

標準ライブラリの zlib で圧縮し、Kolmogorov 複雑性の近似として使います。
外部の辞書や形態素解析は使いません。
"""

import zlib

# 空文字の圧縮率。0除算を避けるための規則値です。
_EMPTY_TEXT_RATIO = 1.0

# 圧縮レベルの許容範囲の下限と上限です。
_MIN_LEVEL = 0
_MAX_LEVEL = 9


# {
#   "責務": {"_check_text": "引数が文字列（str）であることを検証する"},
#   "処理": ["値が str か判定する", "str でなければ TypeError を送出する"],
#   "引数": {"value": "検証する値", "name": "エラー文に出す引数名"},
#   "戻り値": [],
#   "エラー": {"TypeError": "値が str でない"}
# }
def _check_text(value, name):
    # str 以外（bytes やNoneを含む）は受け付けない
    if not isinstance(value, str):
        raise TypeError(f"{name} は str である必要があります: {type(value).__name__}")


# {
#   "責務": {"_check_level": "圧縮レベルが int で 0〜9 の範囲か検証する"},
#   "処理": ["bool を含む int 以外なら TypeError を送出する", "0〜9 の外なら ValueError を送出する"],
#   "引数": {"level": "検証する圧縮レベル"},
#   "戻り値": [],
#   "エラー": {
#     "TypeError": "level が int でない（bool も含む）",
#     "ValueError": "level が 0〜9 の範囲外"
#   }
# }
def _check_level(level):
    # bool は int の派生だが、圧縮レベルとしては意味がないので拒否する
    if isinstance(level, bool) or not isinstance(level, int):
        raise TypeError(f"level は int である必要があります: {type(level).__name__}")
    if not _MIN_LEVEL <= level <= _MAX_LEVEL:
        raise ValueError(f"level は 0〜9 の範囲で指定してください: {level}")


# {
#   "責務": {"_compressed_size": "バイト列を zlib で圧縮したときのバイト数を返す"},
#   "処理": ["zlib.compress で圧縮する", "圧縮後の長さを返す"],
#   "引数": {
#     "data": "圧縮するバイト列",
#     "level": "圧縮レベル（0〜9）"
#   },
#   "戻り値": {"size": "圧縮後のバイト数（zlib のヘッダ分を含む）"},
#   "補足": ["空のバイト列でも zlib のヘッダ分のバイト数になる"]
# }
def _compressed_size(data, level):
    # zlib の圧縮結果の長さだけを使う
    return len(zlib.compress(data, level))


# {
#   "責務": {"compression_ratio": "文字列の圧縮後サイズと元サイズの比（圧縮率）を返す"},
#   "処理": [
#     "text と level を検証する",
#     "text を UTF-8 のバイト列に変換する",
#     "空なら規則値 1.0 を返す",
#     "圧縮後のバイト数を元のバイト数で割って返す"
#   ],
#   "引数": {
#     "text": "圧縮率を求める文字列",
#     "level": "zlib の圧縮レベル（0〜9、既定値 9）"
#   },
#   "戻り値": {"ratio": "圧縮後のバイト数 ÷ 元の UTF-8 バイト数（float）"},
#   "エラー": {
#     "TypeError": "text が str でない、または level が int でない",
#     "ValueError": "level が 0〜9 の範囲外、またはサロゲート文字を含み UTF-8 にできない"
#   },
#   "補足": [
#     "同じ内容を繰り返す文字列ほど値が小さくなる",
#     "空文字の場合は 1.0 を返す"
#   ]
# }
def compression_ratio(text, level=9):
    # 引数の型と範囲を先に確かめる
    _check_text(text, "text")
    _check_level(level)
    # 圧縮の対象は UTF-8 のバイト列
    data = text.encode("utf-8")
    # 空文字は 0除算を避けるため規則値を返す
    if not data:
        return _EMPTY_TEXT_RATIO
    return _compressed_size(data, level) / len(data)


# {
#   "責務": {"normalized_compression_distance": "2つの文字列の正規化圧縮距離（NCD）を返す"},
#   "処理": [
#     "a, b, level を検証する",
#     "a, b を UTF-8 のバイト列に変換する",
#     "両方が空なら 0.0 を返す",
#     "C(a)、C(b)、C(ab) を zlib で求める",
#     "(C(ab) - min(C(a), C(b))) ÷ max(C(a), C(b)) を返す"
#   ],
#   "引数": {
#     "a": "比較する1つ目の文字列",
#     "b": "比較する2つ目の文字列",
#     "level": "zlib の圧縮レベル（0〜9、既定値 9）"
#   },
#   "戻り値": {"distance": "NCD（float）。0.0 付近なら似ている"},
#   "エラー": {
#     "TypeError": "a または b が str でない、または level が int でない",
#     "ValueError": "level が 0〜9 の範囲外、またはサロゲート文字を含み UTF-8 にできない"
#   },
#   "補足": [
#     "a と b が両方空なら 0.0 を返す",
#     "max(C(a), C(b)) は zlib のヘッダ分があるため 0 にならない"
#   ]
# }
def normalized_compression_distance(a, b, level=9):
    # 引数の型と範囲を先に確かめる
    _check_text(a, "a")
    _check_text(b, "b")
    _check_level(level)
    # 圧縮の対象は UTF-8 のバイト列
    data_a = a.encode("utf-8")
    data_b = b.encode("utf-8")
    # 両方が空なら同じ内容とみなして 0.0 を返す
    if not data_a and not data_b:
        return 0.0
    # 単独と連結の圧縮後サイズを求める
    size_a = _compressed_size(data_a, level)
    size_b = _compressed_size(data_b, level)
    size_ab = _compressed_size(data_a + data_b, level)
    # 式は (C(ab) - min(C(a), C(b))) / max(C(a), C(b))
    return (size_ab - min(size_a, size_b)) / max(size_a, size_b)
