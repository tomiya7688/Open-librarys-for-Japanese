"""jp_kuten: JIS X 0208 の区点コード（区・点）と Unicode 文字を相互変換する関数（標準ライブラリ codecs の iso2022_jp のみ）。

設計は docs/libraries/jp-kuten.md を参照。変換表は持たず、Python 標準の ISO-2022-JP 符号化の JIS X 0208 表に任せる。
"""

# 区・点の下限と上限（JIS X 0208 の区点表記）
_MIN_KUTEN = 1
_MAX_KUTEN = 94

# ISO-2022-JP で JIS X 0208 漢字モードへ入るエスケープ列
_ESC_JIS0208 = b"\x1b$B"

# ISO-2022-JP で ASCII（ラテン文字）モードへ戻るエスケープ列
_ESC_ASCII = b"\x1b(B"

# 区点の 1 バイト目・2 バイト目に足す値（JIS の 7 ビット表現）
_OFFSET = 0x20


# {
#   "責務": {"_require_kuten_part": "区または点が int で、1 以上 94 以下であることを確かめる"},
#   "処理": ["bool なら TypeError を送出する", "int でなければ TypeError を送出する", "範囲外なら ValueError を送出する"],
#   "引数": {"value": "確かめる区または点の値", "name": "エラー文に出す引数名（ku または ten）"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "value が int でない、または bool である",
#     "ValueError": "value が 1 以上 94 以下でない"
#   },
#   "補足": ["bool は int の下位型のため、先に判定して弾く"]
# }
def _require_kuten_part(value, name: str) -> None:
    # bool は int として扱わず、型違いとして弾く
    if isinstance(value, bool):
        raise TypeError(f"{name} は int である必要があります（bool は不可）")
    # int 以外（文字列・浮動小数点など）は型違い
    if not isinstance(value, int):
        raise TypeError(f"{name} は int である必要があります")
    # 区・点は 1 以上 94 以下の範囲に限る
    if not (_MIN_KUTEN <= value <= _MAX_KUTEN):
        raise ValueError(f"{name} は 1 以上 94 以下である必要があります: {value}")


# {
#   "責務": {"_require_single_char": "引数が 1 文字の str であることを確かめる"},
#   "処理": ["str でなければ TypeError を送出する", "長さが 1 でなければ ValueError を送出する"],
#   "引数": {"ch": "確かめる文字列"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "ch が str でない",
#     "ValueError": "ch の長さが 1 ではない（空文字や 2 文字以上）"
#   },
#   "補足": ["空文字と 2 文字以上の文字列は同じ ValueError として扱う"]
# }
def _require_single_char(ch) -> None:
    # str 以外は型違い
    if not isinstance(ch, str):
        raise TypeError("ch は str である必要があります")
    # 1 文字以外（空文字・2 文字以上）は値の誤り
    if len(ch) != 1:
        raise ValueError(f"ch は 1 文字である必要があります: 長さ {len(ch)}")


# {
#   "責務": {"kuten_to_char": "区点（区・点）から JIS X 0208 の 1 文字を求める"},
#   "処理": [
#     "区と点が int で 1 以上 94 以下か検査する",
#     "区と点を ISO-2022-JP の 2 バイト表現（各値に 0x20 を足す）に変換する",
#     "ESC $ B と ESC ( B で挟んだ列を iso2022_jp で復号する",
#     "復号できない区点（未割当など）なら ValueError を送出する",
#     "復号した 1 文字を返す"
#   ],
#   "引数": {
#     "ku": "区（1 以上 94 以下の int）",
#     "ten": "点（1 以上 94 以下の int）"
#   },
#   "戻り値": {"char": "区点に対応する 1 文字（str）"},
#   "エラー": {
#     "TypeError": "ku または ten が int でない、または bool である",
#     "ValueError": "ku または ten が範囲外、または JIS X 0208 に割り当てのない区点である"
#   },
#   "補足": ["区点 (4, 2) は「あ」になる", "変換表は持たず、標準の iso2022_jp に任せる"]
# }
def kuten_to_char(ku: int, ten: int) -> str:
    # 区と点の型と範囲を検査する
    _require_kuten_part(ku, "ku")
    _require_kuten_part(ten, "ten")
    # ISO-2022-JP の JIS X 0208 の 2 バイト表現を作る
    payload = bytes([ku + _OFFSET, ten + _OFFSET])
    # 漢字モードに入る列・2 バイト・ASCII モードに戻る列をつなげる
    encoded = _ESC_JIS0208 + payload + _ESC_ASCII
    try:
        # 標準の iso2022_jp で復号する
        char = encoded.decode("iso2022_jp")
    except UnicodeDecodeError as exc:
        # 未割当の区点は復号できないので値の誤りとして返す
        raise ValueError(f"JIS X 0208 に割り当てのない区点です: ({ku}, {ten})") from exc
    return char


# {
#   "責務": {"char_to_kuten": "1 文字を JIS X 0208 の区点（区・点）に変換する"},
#   "処理": [
#     "引数が 1 文字の str か検査する",
#     "iso2022_jp で符号化する（JIS X 0208 にない文字は符号化で失敗する）",
#     "ESC $ B と ESC ( B で挟まれた 2 バイトの形か確かめる",
#     "2 バイトから各値の 0x20 を引いて区と点を求める",
#     "(区, 点) の tuple を返す"
#   ],
#   "引数": {"ch": "区点を調べる 1 文字（str）"},
#   "戻り値": {"kuten": "(区, 点) の tuple。区と点は 1 以上 94 以下の int"},
#   "エラー": {
#     "TypeError": "ch が str でない",
#     "ValueError": "ch の長さが 1 ではない、または JIS X 0208 に無い文字（絵文字・半角カナ・ASCII など）である"
#   },
#   "補足": ["「あ」は (4, 2) になる", "ASCII や JIS X 0201 のローマ字（例: ¥）は JIS X 0208 の形にならないため ValueError"]
# }
def char_to_kuten(ch: str) -> tuple:
    # 1 文字の str か検査する
    _require_single_char(ch)
    try:
        # 標準の iso2022_jp で符号化する（JIS X 0208 にない文字はここで失敗する）
        encoded = ch.encode("iso2022_jp")
    except UnicodeEncodeError as exc:
        raise ValueError(f"JIS X 0208 に無い文字です: {ch!r}") from exc
    # JIS X 0208 の形（ESC $ B + 2 バイト + ESC ( B）でなければ JIS X 0208 の文字ではない
    if not (
        len(encoded) == len(_ESC_JIS0208) + 2 + len(_ESC_ASCII)
        and encoded.startswith(_ESC_JIS0208)
        and encoded.endswith(_ESC_ASCII)
    ):
        raise ValueError(f"JIS X 0208 に無い文字です: {ch!r}")
    # 中央の 2 バイトから 0x20 を引いて区と点を求める
    payload = encoded[len(_ESC_JIS0208):-len(_ESC_ASCII)]
    ku = payload[0] - _OFFSET
    ten = payload[1] - _OFFSET
    return (ku, ten)


# {
#   "責務": {"is_jis_x0208": "1 文字が JIS X 0208 の範囲にあるかを判定する"},
#   "処理": [
#     "引数が 1 文字の str か検査する",
#     "char_to_kuten で区点への変換を試みる",
#     "変換できれば True を返す",
#     "JIS X 0208 に無い文字（ValueError）なら False を返す"
#   ],
#   "引数": {"ch": "判定する 1 文字（str）"},
#   "戻り値": {"result": "JIS X 0208 にあれば True、なければ False"},
#   "エラー": {
#     "TypeError": "ch が str でない",
#     "ValueError": "ch の長さが 1 ではない（空文字や 2 文字以上）"
#   },
#   "補足": ["型違いと長さの誤りは判定できないため例外のまま送出する"]
# }
def is_jis_x0208(ch: str) -> bool:
    # 型と長さの誤りは例外のまま送出する
    _require_single_char(ch)
    try:
        # 区点に変換できれば JIS X 0208 の文字
        char_to_kuten(ch)
    except ValueError:
        # JIS X 0208 に無い文字だけを False とする
        return False
    return True
