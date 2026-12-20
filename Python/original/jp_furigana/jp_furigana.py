"""フリガナの検査と、ひらがな・カタカナの相互変換（標準ライブラリのみ）。

ひらがな（U+3041〜U+3096）とカタカナ（U+30A1〜U+30F6）は、コードポイントを 0x60 ずらして対応させる。
ヴ（U+30F4）と ゔ（U+3094）も同じ規則で対応する。
"""

# ひらがなの範囲（U+3041〜U+3096。ゔ U+3094 を含む）
_HIRAGANA_START = 0x3041
_HIRAGANA_END = 0x3096

# カタカナの範囲（U+30A1〜U+30F6。ヴ U+30F4 を含む）
_KATAKANA_START = 0x30A1
_KATAKANA_END = 0x30F6

# ひらがなとカタカナの間のコードポイントの差
_SHIFT = 0x60

# 長音符 ー（U+30FC）
_PROLONGED_SOUND_MARK = "\u30fc"

# 中黒 ・（U+30FB）
_MIDDLE_DOT = "\u30fb"

# フリガナの区切りに使う空白（半角 ' ' と全角 U+3000）
_SPACES = (" ", "\u3000")

# カタカナ化・ひらがな化の両方で、変換せずにそのまま残す文字
_KEPT_AS_IS = (_PROLONGED_SOUND_MARK, _MIDDLE_DOT) + _SPACES


# {
#   "責務": {"_require_str": "引数が str であることを確かめる"},
#   "処理": ["str でなければ TypeError を送出する"],
#   "引数": {"value": "確かめる値"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "str でない値が渡された"},
#   "補足": ["全ての公開関数の先頭で呼び、型の誤りを早く知らせる"]
# }
def _require_str(value) -> None:
    # 文字列以外は受け付けない
    if not isinstance(value, str):
        raise TypeError("text は str である必要があります")


# {
#   "責務": {"_in_range": "1文字のコードポイントが指定の範囲に入るかを調べる"},
#   "処理": ["文字のコードポイントを求める", "開始と終了の範囲に入るか比べる"],
#   "引数": {
#     "ch": "調べる1文字",
#     "start": "範囲の開始コードポイント（含む）",
#     "end": "範囲の終了コードポイント（含む）"
#   },
#   "戻り値": {"result": "範囲に入れば True、そうでなければ False"},
#   "補足": ["範囲は両端を含む"]
# }
def _in_range(ch: str, start: int, end: int) -> bool:
    # 文字のコードポイントを範囲と比べる
    return start <= ord(ch) <= end


# {
#   "責務": {"_remove_spaces": "文字列から半角と全角の空白をすべて取り除く"},
#   "処理": ["空白でない文字だけを順に集める", "集めた文字を連結して返す"],
#   "引数": {"text": "空白を取り除く対象の文字列"},
#   "戻り値": {"result": "空白を除いた文字列"},
#   "補足": ["タブや改行は取り除かない（フリガナの空白は半角と全角の空白だけとする）"]
# }
def _remove_spaces(text: str) -> str:
    # 半角・全角の空白以外の文字だけを残す
    return "".join(ch for ch in text if ch not in _SPACES)


# {
#   "責務": {"is_katakana_reading": "文字列がフリガナとして使える文字だけでできているかを調べる"},
#   "処理": ["半角と全角の空白を取り除く", "結果が空なら False を返す", "残りの各文字がカタカナ・長音符・中黒かを調べる", "1文字でも外れれば False、すべて当てはまれば True を返す"],
#   "引数": {"text": "調べる文字列"},
#   "戻り値": {"result": "カタカナ・長音符・中黒・空白だけで、空白を除いて空でなければ True、それ以外は False"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["例外は文字の内容による判定では投げない（型の誤りだけ TypeError）", "ひらがな・漢字・英数字・記号は含めると False になる"]
# }
def is_katakana_reading(text: str) -> bool:
    # 型の誤りは TypeError で知らせる
    _require_str(text)
    # 空白を除いた文字列を作る
    stripped = _remove_spaces(text)
    # 空白だけ、または空の文字列はフリガナではない
    if stripped == "":
        return False
    # 1文字ずつ、カタカナ・長音符・中黒のどれかを調べる
    for ch in stripped:
        if _in_range(ch, _KATAKANA_START, _KATAKANA_END):
            continue
        if ch == _PROLONGED_SOUND_MARK or ch == _MIDDLE_DOT:
            continue
        # 対象外の文字が1つでもあれば False
        return False
    # すべての文字が対象内
    return True


# {
#   "責務": {"to_katakana": "ひらがなをカタカナに変換する"},
#   "処理": ["str であることを確かめる", "1文字ずつ見る", "ひらがななら 0x60 足してカタカナにする", "カタカナ・長音符・中黒・空白はそのまま残す", "それ以外の文字があれば ValueError を送出する", "変換結果を連結して返す"],
#   "引数": {"text": "変換する文字列（ひらがな・カタカナ・長音符・中黒・空白のみ）"},
#   "戻り値": {"result": "ひらがなをカタカナにした文字列"},
#   "エラー": {"TypeError": "text が str でない", "ValueError": "漢字・英数字・記号など対象外の文字が含まれる"},
#   "補足": ["ヴ（U+30F4）と ゔ（U+3094）も対応する", "空文字は空文字を返す"]
# }
def to_katakana(text: str) -> str:
    # 型の誤りは TypeError で知らせる
    _require_str(text)
    # 変換結果を1文字ずつ溜める
    out = []
    for ch in text:
        # ひらがななら 0x60 足してカタカナにする
        if _in_range(ch, _HIRAGANA_START, _HIRAGANA_END):
            out.append(chr(ord(ch) + _SHIFT))
        # カタカナ・長音符・中黒・空白はそのまま残す
        elif _in_range(ch, _KATAKANA_START, _KATAKANA_END) or ch in _KEPT_AS_IS:
            out.append(ch)
        # 対象外の文字は変換せず、エラーにする
        else:
            raise ValueError(f"対象外の文字が含まれています: {ch!r}")
    # 連結して返す
    return "".join(out)


# {
#   "責務": {"to_hiragana": "カタカナをひらがなに変換する"},
#   "処理": ["str であることを確かめる", "1文字ずつ見る", "カタカナなら 0x60 引いてひらがなにする", "長音符・中黒・空白はそのまま残す", "それ以外の文字があれば ValueError を送出する", "変換結果を連結して返す"],
#   "引数": {"text": "変換する文字列（カタカナ・長音符・中黒・空白のみ）"},
#   "戻り値": {"result": "カタカナをひらがなにした文字列"},
#   "エラー": {"TypeError": "text が str でない", "ValueError": "ひらがな・漢字・英数字・記号など対象外の文字が含まれる"},
#   "補足": ["ヴ（U+30F4）は ゔ（U+3094）に変換する", "空文字は空文字を返す"]
# }
def to_hiragana(text: str) -> str:
    # 型の誤りは TypeError で知らせる
    _require_str(text)
    # 変換結果を1文字ずつ溜める
    out = []
    for ch in text:
        # カタカナなら 0x60 引いてひらがなにする
        if _in_range(ch, _KATAKANA_START, _KATAKANA_END):
            out.append(chr(ord(ch) - _SHIFT))
        # 長音符・中黒・空白はそのまま残す
        elif ch in _KEPT_AS_IS:
            out.append(ch)
        # 対象外の文字は変換せず、エラーにする
        else:
            raise ValueError(f"対象外の文字が含まれています: {ch!r}")
    # 連結して返す
    return "".join(out)
