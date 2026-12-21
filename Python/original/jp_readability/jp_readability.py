"""日本語文章の読みやすさの特徴量を、透明な数値として取り出す（標準ライブラリのみ）。

総合点は出さない。各特徴量は定義どおりに数えるだけで、重み付けや式は含まない。
文の分割は 。！？ と改行で行い、他のライブラリの関数は使わない。
"""

import re

# 文の区切りになる文字（。！？ と改行）。split に使う
_SENTENCE_SPLIT_PATTERN = re.compile(r"[。！？\r\n]")

# 読点（、）。文あたりの読点数に使う
_COMMA = "、"

# 漢字の範囲（開始, 終了）。両端を含む。拡張A・CJK統合漢字・互換漢字
_KANJI_RANGES = (
    (0x3400, 0x4DBF),
    (0x4E00, 0x9FFF),
    (0xF900, 0xFAFF),
)

# ひらがなの範囲（U+3040〜U+309F のブロック全体）
_HIRAGANA_RANGE = (0x3040, 0x309F)

# カタカナの範囲（U+30A0〜U+30FF のブロック全体。長音記号ーを含む）
_KATAKANA_RANGE = (0x30A0, 0x30FF)


# {
#   "責務": {"_in_ranges": "コードポイントが範囲のどれかに入るかを判定する"},
#   "処理": ["範囲の表を順に調べ、開始以上かつ終了以下なら True を返す", "どれにも入らなければ False を返す"],
#   "引数": {"code": "判定するコードポイント（整数）", "ranges": "（開始, 終了）の組の並び"},
#   "戻り値": {"result": "範囲のどれかに入れば True、入らなければ False"}
# }
def _in_ranges(code, ranges):
    # 範囲の表を順に調べる
    for start, end in ranges:
        if start <= code <= end:
            return True
    return False


# {
#   "責務": {"_count_non_space": "空白（str.isspace が真の文字）を除いた文字数を数える"},
#   "処理": ["文字列を1文字ずつ見て、空白でない文字を数える"],
#   "引数": {"text": "数える文字列（str）"},
#   "戻り値": {"count": "空白を除いた文字数（整数）"}
# }
def _count_non_space(text):
    # 空白でない文字の数を返す
    return sum(1 for ch in text if not ch.isspace())


# {
#   "責務": {"text_features": "日本語文章の特徴量を dict で返す（総合点は出さない）"},
#   "処理": [
#     "text が str か確かめ、str でなければ TypeError を送出する",
#     "空文字や空白だけなら ValueError を送出する",
#     "。！？ と改行で分割し、空白だけの断片を除いて文を数える",
#     "文ごとに空白を除いた文字数を数え、平均を求める（文が無ければ 0.0）",
#     "空白を除いた全文字を数え、漢字・ひらがな・カタカナの割合を求める",
#     "読点（、）の数を文の数で割る（文が無ければ 0.0）"
#   ],
#   "引数": {"text": "対象の文章（str）。空文字・空白だけは不可"},
#   "戻り値": {
#     "sentence_count": "文の数（整数）",
#     "mean_sentence_length": "文の文字数の平均。空白を除き、区切り記号は含めない（浮動小数点）",
#     "kanji_ratio": "漢字の割合（空白を除いた全文字に対する比、浮動小数点）",
#     "hiragana_ratio": "ひらがなの割合（同上）",
#     "katakana_ratio": "カタカナの割合（同上）",
#     "comma_per_sentence": "文あたりの読点（、）の数（浮動小数点）"
#   },
#   "エラー": {
#     "TypeError": "text が str でない",
#     "ValueError": "text が空文字、または空白だけ"
#   },
#   "補足": [
#     "割合の分母は、区切り記号や読点を含めて空白を除いた全文字数",
#     "文が1つも無い場合（区切り記号だけの文字列など）は、平均と文あたりの読点数を 0.0 にする",
#     "漢字は U+3400〜U+4DBF、U+4E00〜U+9FFF、U+F900〜U+FAFF。々（U+3005）は含めない",
#     "副作用は無く、引数の文字列は変更しない"
#   ]
# }
def text_features(text):
    # 型を確かめる。str 以外は TypeError
    if not isinstance(text, str):
        raise TypeError("text は str である必要があります")

    # 空文字や空白だけは範囲外として ValueError
    if text.strip() == "":
        raise ValueError("text は空文字や空白だけにできません")

    # 。！？ と改行で分割し、空白だけの断片は文として数えない
    segments = _SENTENCE_SPLIT_PATTERN.split(text)
    sentences = [seg for seg in segments if seg.strip()]
    sentence_count = len(sentences)

    # 文ごとの文字数（空白を除く。区切り記号は split で取り除かれているので含まない）
    lengths = [_count_non_space(seg) for seg in sentences]

    # 文が無い場合は 0.0 にする（0 で割らない）
    if sentence_count:
        mean_sentence_length = sum(lengths) / sentence_count
    else:
        mean_sentence_length = 0.0

    # 割合の分母。空白を除いた全文字数（text.strip() が空でないので 0 にはならない）
    chars = [ch for ch in text if not ch.isspace()]
    total = len(chars)

    # 漢字・ひらがな・カタカナの数
    kanji = sum(1 for ch in chars if _in_ranges(ord(ch), _KANJI_RANGES))
    hiragana = sum(1 for ch in chars if _in_ranges(ord(ch), (_HIRAGANA_RANGE,)))
    katakana = sum(1 for ch in chars if _in_ranges(ord(ch), (_KATAKANA_RANGE,)))

    # 読点の数を文あたりに直す。文が無ければ 0.0
    comma = text.count(_COMMA)
    if sentence_count:
        comma_per_sentence = comma / sentence_count
    else:
        comma_per_sentence = 0.0

    return {
        "sentence_count": sentence_count,
        "mean_sentence_length": mean_sentence_length,
        "kanji_ratio": kanji / total,
        "hiragana_ratio": hiragana / total,
        "katakana_ratio": katakana / total,
        "comma_per_sentence": comma_per_sentence,
    }
