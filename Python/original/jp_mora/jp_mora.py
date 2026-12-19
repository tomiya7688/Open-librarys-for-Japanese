"""仮名の文字列を拍（モーラ）に分け、拍数を数える関数（標準ライブラリのみ）。

1 拍は、清音・濁音・半濁音の 1 文字、または直後に小書きの仮名が続く 2 文字（拗音など）です。
促音（っ・ッ）・撥音（ん・ン）・長音（ー）はそれぞれ 1 拍です。
平仮名・片仮名以外の文字（漢字・英字・記号）は 1 文字を 1 拍として扱います。
"""

from __future__ import annotations

from typing import List, Tuple

# 直前の仮名と合わせて 1 拍になる小書きの仮名（平仮名・片仮名）
_SMALL_KANA = frozenset("ゃゅょゎぁぃぅぇぉャュョヮァィゥェォ")

# 小書きの仮名の直前に来ても、拍の先頭（基になる仮名）にはならない仮名
# 促音・撥音・長音は、直後の小書きの仮名と結び付けない
_NON_BASE_KANA = frozenset("っッんンー")


# {
#   "責務": {"_is_kana": "1 文字が平仮名または片仮名の字かを判定する"},
#   "処理": ["コードが平仮名の範囲（ぁ〜ゖ）か判定する", "コードが片仮名の範囲（ァ〜ヶ）か判定する"],
#   "引数": {"ch": "判定する 1 文字"},
#   "戻り値": {"result": "平仮名または片仮名なら True"},
#   "補足": ["長音（ー）・ゝ・ヽ などの記号は範囲に含めない"]
# }
def _is_kana(ch: str) -> bool:
    # 平仮名の範囲（U+3041〜U+3096）と片仮名の範囲（U+30A1〜U+30F6）
    return "\u3041" <= ch <= "\u3096" or "\u30a1" <= ch <= "\u30f6"


# {
#   "責務": {"_is_base_kana": "拍の先頭になれる仮名かを判定する"},
#   "処理": ["平仮名・片仮名か判定する", "小書きの仮名・促音・撥音でないか判定する"],
#   "引数": {"ch": "判定する 1 文字"},
#   "戻り値": {"result": "拍の先頭になれる仮名なら True"},
#   "補足": ["小書きの仮名の直前に置かれた場合だけ、この判定が効く"]
# }
def _is_base_kana(ch: str) -> bool:
    # 仮名であり、小書きでも促音・撥音でもない文字だけを拍の先頭にする
    return _is_kana(ch) and ch not in _SMALL_KANA and ch not in _NON_BASE_KANA


# {
#   "責務": {"_mora_spans": "文字列を拍ごとの（開始位置, 終了位置）の並びに分ける"},
#   "処理": ["先頭から 1 文字ずつ見る", "基になる仮名の直後が小書きの仮名なら、2 文字を 1 拍にする", "それ以外は 1 文字を 1 拍にする", "拍の範囲を順に記録する"],
#   "引数": {"text": "拍に分ける文字列（str であること）"},
#   "戻り値": {"spans": "拍の（開始位置, 終了位置）のリスト（終了位置は含まない）"},
#   "補足": ["空文字列では空のリストを返す", "split_mora と is_mora_boundary の両方がこの結果を使う"]
# }
def _mora_spans(text: str) -> List[Tuple[int, int]]:
    # 拍ごとの範囲を入れるリスト
    spans: List[Tuple[int, int]] = []
    n = len(text)
    i = 0
    while i < n:
        # 拍の開始位置を記録し、まず 1 文字ぶんを進める
        start = i
        i += 1
        # 基になる仮名の直後が小書きの仮名なら、同じ拍に含める（きゃ・ふぁ・てぃ など）
        if i < n and text[i] in _SMALL_KANA and _is_base_kana(text[start]):
            i += 1
        spans.append((start, i))
    return spans


# {
#   "責務": {"split_mora": "仮名の文字列を拍のリストに分ける"},
#   "処理": ["text が str か確かめる", "拍ごとの範囲を求める", "範囲に当たる部分文字列を順に返す"],
#   "引数": {"text": "拍に分ける文字列（ひらがな・カタカナ・その他の文字）"},
#   "戻り値": {"moras": "拍の文字列のリスト。空文字列なら空のリスト"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["拗音は 2 文字で 1 拍になる（例: きゃく → ['きゃ', 'く']）", "長音（ー）は直前の拍に含めず独立した 1 拍になる", "漢字・英字・記号は 1 文字を 1 拍にする"]
# }
def split_mora(text: str) -> List[str]:
    # 引数の型を先に確かめ、str でなければ TypeError にする
    if not isinstance(text, str):
        raise TypeError("text は str である必要があります")
    # 拍の範囲に当たる部分文字列を順に取り出す
    return [text[start:end] for start, end in _mora_spans(text)]


# {
#   "責務": {"mora_count": "仮名の文字列の拍数を返す"},
#   "処理": ["split_mora で拍に分ける", "拍のリストの長さを返す"],
#   "引数": {"text": "拍数を数える文字列"},
#   "戻り値": {"count": "拍数（空文字列なら 0）"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["文字数ではなく拍数を返す（例: きゃく → 2）"]
# }
def mora_count(text: str) -> int:
    # 拍のリストの長さが拍数になる
    return len(split_mora(text))


# {
#   "責務": {"is_mora_boundary": "指定の位置が拍の先頭かどうかを返す"},
#   "処理": ["text が str か、index が int か確かめる", "index が 0 以上で文字列の長さ未満か確かめる", "拍の開始位置の集合に index が含まれるか調べる"],
#   "引数": {"text": "調べる文字列", "index": "調べる文字の位置（0 から始まる）"},
#   "戻り値": {"is_boundary": "index が拍の先頭なら True、途中なら False"},
#   "エラー": {"TypeError": "text が str でない、または index が int でない", "IndexError": "index が 0 未満、または文字列の長さ以上（空文字列を含む）"},
#   "補足": ["0 の位置は、文字列が空でなければ常に True", "split_mora の結果と必ず一致する"]
# }
def is_mora_boundary(text: str, index: int) -> bool:
    # 文字列と位置の型を先に確かめる（bool は int の一種だが位置としては扱わない）
    if not isinstance(text, str):
        raise TypeError("text は str である必要があります")
    if isinstance(index, bool) or not isinstance(index, int):
        raise TypeError("index は int である必要があります")
    # 範囲外（0 未満・長さ以上）は IndexError にする
    if index < 0 or index >= len(text):
        raise IndexError("index が文字列の範囲外です")
    # 拍の開始位置の集合に含まれるかで判定する
    starts = {start for start, _ in _mora_spans(text)}
    return index in starts
