"""かな（ひらがな・カタカナ）をヘボン式のローマ字にする関数（標準ライブラリのみ）。

漢字は読みの辞書を持たないため変換せず、そのまま残す。
"""

import re
import unicodedata
from typing import Optional, Tuple

# 半角カナの連続区間（U+FF66〜U+FF9F）。句読点（U+FF61〜U+FF65）は含めない
_HALFWIDTH_KANA_RUN = re.compile("[\uFF66-\uFF9F]+")

# カタカナとひらがなのコードの差（U+30A1〜U+30F6 と U+3041〜U+3096 の対応）
_KANA_OFFSET = 0x60

# ひらがな 1 文字からローマ字への表（清音・濁音・半濁音・撥音・ゔ）
_SINGLE_KANA = {
    "あ": "a", "い": "i", "う": "u", "え": "e", "お": "o",
    "か": "ka", "き": "ki", "く": "ku", "け": "ke", "こ": "ko",
    "さ": "sa", "し": "shi", "す": "su", "せ": "se", "そ": "so",
    "た": "ta", "ち": "chi", "つ": "tsu", "て": "te", "と": "to",
    "な": "na", "に": "ni", "ぬ": "nu", "ね": "ne", "の": "no",
    "は": "ha", "ひ": "hi", "ふ": "fu", "へ": "he", "ほ": "ho",
    "ま": "ma", "み": "mi", "む": "mu", "め": "me", "も": "mo",
    "や": "ya", "ゆ": "yu", "よ": "yo",
    "ら": "ra", "り": "ri", "る": "ru", "れ": "re", "ろ": "ro",
    "わ": "wa", "を": "o", "ん": "n",
    "が": "ga", "ぎ": "gi", "ぐ": "gu", "げ": "ge", "ご": "go",
    "ざ": "za", "じ": "ji", "ず": "zu", "ぜ": "ze", "ぞ": "zo",
    "だ": "da", "ぢ": "ji", "づ": "zu", "で": "de", "ど": "do",
    "ば": "ba", "び": "bi", "ぶ": "bu", "べ": "be", "ぼ": "bo",
    "ゔ": "vu",
    "ぱ": "pa", "ぴ": "pi", "ぷ": "pu", "ぺ": "pe", "ぽ": "po",
}

# ひらがな 2 文字（拗音：い段の字に「ゃ・ゅ・ょ」を続けたもの）からローマ字への表
_YOON_KANA = {
    "きゃ": "kya", "きゅ": "kyu", "きょ": "kyo",
    "ぎゃ": "gya", "ぎゅ": "gyu", "ぎょ": "gyo",
    "しゃ": "sha", "しゅ": "shu", "しょ": "sho",
    "じゃ": "ja", "じゅ": "ju", "じょ": "jo",
    "ちゃ": "cha", "ちゅ": "chu", "ちょ": "cho",
    "ぢゃ": "ja", "ぢゅ": "ju", "ぢょ": "jo",
    "にゃ": "nya", "にゅ": "nyu", "にょ": "nyo",
    "ひゃ": "hya", "ひゅ": "hyu", "ひょ": "hyo",
    "びゃ": "bya", "びゅ": "byu", "びょ": "byo",
    "ぴゃ": "pya", "ぴゅ": "pyu", "ぴょ": "pyo",
    "みゃ": "mya", "みゅ": "myu", "みょ": "myo",
    "りゃ": "rya", "りゅ": "ryu", "りょ": "ryo",
}


# {
#   "責務": {"_require_str": "引数が str であることを確かめる"},
#   "処理": ["値が str か判定する", "str でなければ TypeError を送出する"],
#   "引数": {"value": "確かめる値"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "value が str でない"},
#   "補足": ["公開関数の先頭で呼び、不正な型を早く知らせる"]
# }
def _require_str(value) -> None:
    # str 以外は変換の対象にできないため、ここで止める
    if not isinstance(value, str):
        raise TypeError("text は str である必要があります")


# {
#   "責務": {"_normalize_halfwidth_kana": "半角カナの区間を全角にする（濁点・半濁点の結合を含む）"},
#   "処理": ["半角カナの連続区間を正規表現で探す", "各区間を NFKC で全角にする", "区間の外の文字はそのまま残す"],
#   "引数": {"text": "変換する文字列"},
#   "戻り値": {"result": "半角カナを全角にした文字列"},
#   "補足": ["句読点・英数字・記号は区間に含めないため変わらない"]
# }
def _normalize_halfwidth_kana(text: str) -> str:
    # 区間ごとに NFKC を掛け、「ｶﾞ」のような濁点付きも 1 文字の「ガ」にする
    return _HALFWIDTH_KANA_RUN.sub(lambda match: unicodedata.normalize("NFKC", match.group(0)), text)


# {
#   "責務": {"_to_hiragana_char": "1 文字のカタカナをひらがなにする"},
#   "処理": ["コードがカタカナの範囲か判定する", "範囲内なら 0x60 を引いてひらがなにする", "それ以外は元の文字のまま返す"],
#   "引数": {"char": "1 文字の文字列"},
#   "戻り値": {"result": "ひらがなにした 1 文字、またはもとの文字"},
#   "補足": ["ヴ（U+30F4）は ゔ になる", "長音記号「ー」は範囲外のため変わらない"]
# }
def _to_hiragana_char(char: str) -> str:
    # カタカナの範囲（ァ〜ヶ）だけを対象にし、表の参照を一つにそろえる
    code = ord(char)
    if 0x30A1 <= code <= 0x30F6:
        return chr(code - _KANA_OFFSET)
    return char


# {
#   "責務": {"_read_plain": "位置から拗音または 1 文字のかなを読み、ローマ字と読んだ文字数を返す"},
#   "処理": ["範囲外なら None を返す", "2 文字で拗音の表に一致するか調べる", "1 文字で表に一致するか調べる", "一致しなければ None を返す"],
#   "引数": {"chars": "ひらがなに揃えた 1 文字ずつの列", "index": "読み始める位置"},
#   "戻り値": {"result": "(ローマ字, 読んだ文字数) の組。読めなければ None"},
#   "補足": ["撥音の n' 判定は含めない（呼び出し側の _read_kana が行う）"]
# }
def _read_plain(chars: list, index: int) -> Optional[Tuple[str, int]]:
    # 範囲外の位置は読めないため None にする
    if index >= len(chars):
        return None
    # 拗音（2 文字）を先に調べる。「きゃ」は「き」と「ゃ」に分けて読まない
    if index + 1 < len(chars):
        pair = chars[index] + chars[index + 1]
        if pair in _YOON_KANA:
            return (_YOON_KANA[pair], 2)
    # 1 文字のかなを調べる
    char = chars[index]
    if char in _SINGLE_KANA:
        return (_SINGLE_KANA[char], 1)
    return None


# {
#   "責務": {"_read_kana": "位置からかなを読み、ローマ字と読んだ文字数を返す"},
#   "処理": ["ん なら次の音が母音か y かを見て n または n' にする", "それ以外は _read_plain で読む"],
#   "引数": {"chars": "ひらがなに揃えた 1 文字ずつの列", "index": "読み始める位置"},
#   "戻り値": {"result": "(ローマ字, 読んだ文字数) の組。かなでなければ None"},
#   "補足": ["次の音が母音か y の時だけ n' にし、例えば かんい は kan'i になる"]
# }
def _read_kana(chars: list, index: int) -> Optional[Tuple[str, int]]:
    # 撥音「ん」は、次の音との区切りを示すため次の音を先に見る
    if chars[index] == "ん":
        following = _read_plain(chars, index + 1)
        if following is not None and following[0][0] in "aiueoy":
            return ("n'", 1)
        return ("n", 1)
    return _read_plain(chars, index)


# {
#   "責務": {"_double_consonant": "ローマ字の先頭の子音を重ね、促音のローマ字を作る"},
#   "処理": ["先頭が ch なら t を前に付ける", "それ以外は先頭の 1 文字を前に付ける"],
#   "引数": {"romaji": "次の音のローマ字（先頭は子音）"},
#   "戻り値": {"result": "子音を重ねたローマ字"},
#   "補足": ["ch は tch とする（ヘボン式の慣習。例: まっちゃ は matcha）"]
# }
def _double_consonant(romaji: str) -> str:
    # ch で始まる音は、ヘボン式に従い t を重ねる
    if romaji.startswith("ch"):
        return "t" + romaji
    return romaji[0] + romaji


# {
#   "責務": {"_last_vowel": "ローマ字の末尾側にある最後の母音字を返す"},
#   "処理": ["末尾から 1 文字ずつ見る", "母音字（a・i・u・e・o）に当たったら返す", "無ければ None を返す"],
#   "引数": {"romaji": "調べるローマ字"},
#   "戻り値": {"result": "最後の母音字。母音が無ければ None"},
#   "補足": ["撥音の n や n' は母音を持たないため None になる"]
# }
def _last_vowel(romaji: str) -> Optional[str]:
    # 長音記号の直前の母音を取り出すため、後ろから探す
    for char in reversed(romaji):
        if char in "aiueo":
            return char
    return None


# {
#   "責務": {"to_romaji": "ひらがな・カタカナをヘボン式のローマ字にする"},
#   "処理": [
#     "text が str か確かめる",
#     "半角カナを全角にし、ひらがなに揃えて 1 文字ずつ並べる",
#     "促音「っ」は次のかなの子音を重ねる印を付けて出力しない",
#     "長音「ー」は直前のかなの母音字を繰り返す（無ければ「ー」のまま残す）",
#     "かなは拗音・清音・濁音・撥音などの表で読む",
#     "かな以外（漢字・英数字・記号など）はそのまま残す"
#   ],
#   "引数": {"text": "変換する文字列"},
#   "戻り値": {"result": "かなをローマ字にし、それ以外の文字はそのまま残した文字列"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": [
#     "漢字の読みは扱わない（辞書を持たない）",
#     "助詞の「は」「を」は判定せず、「ha」「o」にする",
#     "促音の後に次の音が無い、またはかな以外の時は、促音は出力しない"
#   ]
# }
def to_romaji(text: str) -> str:
    # 型を確かめ、半角カナを全角にしてからひらがなの列にする
    _require_str(text)
    normalized = _normalize_halfwidth_kana(text)
    chars = [_to_hiragana_char(char) for char in normalized]

    out = []  # 変換したローマ字や残した文字を積む
    pending_sokuon = False  # 直前が促音「っ」かどうか
    last_vowel = None  # 直前のかなが出した最後の母音字（長音の繰り返しに使う）
    index = 0
    while index < len(chars):
        char = chars[index]

        # 促音は出力せず、次のかなの子音を重ねる印だけを付ける
        if char == "っ":
            pending_sokuon = True
            last_vowel = None
            index += 1
            continue

        # 長音は直前の母音字を繰り返す。直前に母音が無ければ記号として残す
        if char == "ー":
            out.append(last_vowel if last_vowel is not None else char)
            pending_sokuon = False
            index += 1
            continue

        token = _read_kana(chars, index)
        # かな以外は、そのまま残して直前の状態を消す
        if token is None:
            out.append(char)
            pending_sokuon = False
            last_vowel = None
            index += 1
            continue

        romaji, width = token
        # 促音の直後で子音から始まる音は、子音を重ねる（母音から始まる音は何もしない）
        if pending_sokuon and romaji[0] not in "aiueo":
            romaji = _double_consonant(romaji)
        pending_sokuon = False
        out.append(romaji)
        last_vowel = _last_vowel(romaji)
        index += width

    return "".join(out)
