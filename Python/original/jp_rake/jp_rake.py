"""文章からキーワード候補を抽出する RAKE 法の実装です。

出典: Rose, Engel, Cramer & Cowley, "Automatic Keyword Extraction from Individual Documents" (2010)
式と手順は出典の説明から自前で実装しています。日本語は分かち書きせず、停止語と句読点で区切ります。
"""

import unicodedata
from fractions import Fraction


# {
#   "責務": "1文字が句の区切り（句読点・記号・改行）かを判定する",
#   "処理": [
#     "改行文字（CR・LF）なら区切りとする",
#     "Unicode一般カテゴリの先頭が P（句読点）または S（記号）なら区切りとする"
#   ],
#   "引数": {
#     "ch": "判定する1文字"
#   },
#   "戻り値": {
#     "bool": "区切りなら True、そうでなければ False"
#   },
#   "副作用": {},
#   "エラー": {},
#   "補足": [
#     "空白は句の区切りに含めない。空白は語の区切りとして別に扱う",
#     "アポストロフィ（'）やハイフン（-）も記号として句の区切りになる"
#   ]
# }
def _is_hard_boundary(ch):
    # 改行は文の区切りとして扱う
    if ch in "\r\n":
        return True
    # 句読点・記号のカテゴリなら区切り
    return unicodedata.category(ch)[0] in ("P", "S")


# {
#   "責務": "ASCII の英数字1文字かを判定する",
#   "処理": [
#     "ASCII 範囲かつ英数字なら True を返す"
#   ],
#   "引数": {
#     "ch": "判定する1文字"
#   },
#   "戻り値": {
#     "bool": "ASCII の英数字なら True"
#   },
#   "副作用": {},
#   "エラー": {},
#   "補足": [
#     "英語の停止語を単語単位で一致させるための判定に使う"
#   ]
# }
def _is_ascii_alnum(ch):
    # 日本語の文字は対象外とするため ASCII に限定する
    return ch.isascii() and ch.isalnum()


# {
#   "責務": "引数を検証し、停止語を正規化して返す",
#   "処理": [
#     "text が str でなければ TypeError にする",
#     "stopwords が str 単独なら TypeError にする",
#     "stopwords の各要素が str であることを確認し、前後の空白を除いて空でないものを集める",
#     "max_len が int（bool を除く）であることを確認し、1 未満なら ValueError にする"
#   ],
#   "引数": {
#     "text": "対象の文章",
#     "stopwords": "停止語の集合（str の集合または list など反復可能な str の集まり）",
#     "max_len": "候補語句に含められる語数の上限"
#   },
#   "戻り値": {
#     "stopset": "正規化した停止語の frozenset",
#     "max_stop_len": "停止語の最大文字数（停止語が無ければ 0）"
#   },
#   "副作用": {},
#   "エラー": {
#     "TypeError": "text・stopwords・max_len の型が不正",
#     "ValueError": "max_len が 1 未満"
#   },
#   "補足": [
#     "停止語の前後の空白は除く。空になった停止語は無視する"
#   ]
# }
def _check_args(text, stopwords, max_len):
    # 文章は str に限る
    if not isinstance(text, str):
        raise TypeError("text は str である必要があります")

    # 単独の str は文字の集まりとして誤解されるため拒否する
    if isinstance(stopwords, str):
        raise TypeError("stopwords は str の集合（list も可）である必要があります")
    try:
        items = list(stopwords)
    except TypeError:
        raise TypeError("stopwords は反復可能な str の集まりである必要があります")

    stopset = set()
    for w in items:
        if not isinstance(w, str):
            raise TypeError("stopwords の要素は str である必要があります")
        # 前後の空白を除き、空になったものは無視する
        s = w.strip()
        if s:
            stopset.add(s)

    # bool は int の一種だが、語数の指定としては不正とする
    if isinstance(max_len, bool) or not isinstance(max_len, int):
        raise TypeError("max_len は int である必要があります")
    if max_len < 1:
        raise ValueError("max_len は 1 以上である必要があります")

    max_stop_len = max((len(s) for s in stopset), default=0)
    return frozenset(stopset), max_stop_len


# {
#   "責務": "位置 i から始まる停止語の長さを返す（最長一致）",
#   "処理": [
#     "停止語の最大文字数から1まで、長い方を先に試す",
#     "text[i:i+length] が停止語に含まれ、英字の端が単語の境界になっていれば一致とする",
#     "一致しなければ 0 を返す"
#   ],
#   "引数": {
#     "text": "対象の文章",
#     "i": "照合を始める位置",
#     "stopset": "正規化した停止語の frozenset",
#     "max_stop_len": "停止語の最大文字数"
#   },
#   "戻り値": {
#     "length": "一致した停止語の文字数（一致しなければ 0）"
#   },
#   "副作用": {},
#   "エラー": {},
#   "補足": [
#     "停止語が ASCII の英数字で始まる・終わる場合は、その隣が ASCII の英数字なら一致させない（cat の a を除くため）",
#     "日本語の停止語は文字列の途中でも一致する（分かち書きをしないため）"
#   ]
# }
def _stopword_at(text, i, stopset, max_stop_len):
    n = len(text)
    # 文末を超えない範囲で、長い停止語から順に試す
    for length in range(min(max_stop_len, n - i), 0, -1):
        j = i + length
        word = text[i:j]
        if word not in stopset:
            continue
        # 英字で始まる停止語は、直前が英数字なら単語の途中なので一致させない
        if _is_ascii_alnum(word[0]) and i > 0 and _is_ascii_alnum(text[i - 1]):
            continue
        # 英字で終わる停止語は、直後が英数字なら単語の途中なので一致させない
        if _is_ascii_alnum(word[-1]) and j < n and _is_ascii_alnum(text[j]):
            continue
        return length
    return 0


# {
#   "責務": "語の蓄積バッファを語リストへ移す",
#   "処理": [
#     "バッファが空でなければ、その文字列を語リストに追加する",
#     "バッファを空にする"
#   ],
#   "引数": {
#     "buf": "現在の語の文字を入れたリスト（この関数で空にする）",
#     "words": "現在の句の語を入れたリスト（この関数で追加する）"
#   },
#   "戻り値": [],
#   "副作用": {
#     "buf": "空のリストにする",
#     "words": "語を1つ追加することがある"
#   },
#   "エラー": {},
#   "補足": [
#     "引数のリストを直接書き換える"
#   ]
# }
def _close_word(buf, words):
    # 空の語は作らない
    if buf:
        words.append("".join(buf))
        buf.clear()


# {
#   "責務": "句の語リストを候補の一覧へ移し、語数の上限を超えたものは捨てる",
#   "処理": [
#     "語リストが空なら何もしない",
#     "語数が max_len 以下なら、コピーを phrases に追加する",
#     "語数が max_len を超える句は捨てる",
#     "語リストを空にする"
#   ],
#   "引数": {
#     "words": "現在の句の語を入れたリスト（この関数で空にする）",
#     "phrases": "確定した候補句の語リストを集めるリスト（この関数で追加する）",
#     "max_len": "候補語句に含められる語数の上限"
#   },
#   "戻り値": [],
#   "副作用": {
#     "words": "空のリストにする",
#     "phrases": "候補句を1つ追加することがある"
#   },
#   "エラー": {},
#   "補足": [
#     "語数が max_len を超える句は分割せず捨てる（長い句は候補にしない）"
#   ]
# }
def _close_phrase(words, phrases, max_len):
    # 空の句は作らない
    if not words:
        return
    if len(words) <= max_len:
        phrases.append(list(words))
    words.clear()


# {
#   "責務": "文章を停止語と句読点で区切り、語数の上限内の候補句を順に取り出す",
#   "処理": [
#     "文字を先頭から順に読む",
#     "停止語に一致すれば、語と句を確定して停止語を読み飛ばす",
#     "句読点・記号・改行なら、語と句を確定する",
#     "空白なら、語を確定する（句は続ける）",
#     "それ以外は語の文字として蓄積する",
#     "文末で語と句を確定する"
#   ],
#   "引数": {
#     "text": "対象の文章",
#     "stopset": "正規化した停止語の frozenset",
#     "max_stop_len": "停止語の最大文字数",
#     "max_len": "候補語句に含められる語数の上限"
#   },
#   "戻り値": {
#     "phrases": "候補句の列。各候補句は語のリスト（出現順、重複を含む）"
#   },
#   "副作用": {},
#   "エラー": {},
#   "補足": [
#     "語の区切りは空白。句の区切りは停止語・句読点・記号・改行",
#     "日本語は分かち書きしないため、1つの句が1語になることが多い"
#   ]
# }
def _extract_phrases(text, stopset, max_stop_len, max_len):
    phrases = []
    words = []
    buf = []
    i = 0
    n = len(text)
    while i < n:
        # 停止語は句の区切りとし、読み飛ばす
        skip = _stopword_at(text, i, stopset, max_stop_len)
        if skip:
            _close_word(buf, words)
            _close_phrase(words, phrases, max_len)
            i += skip
            continue

        ch = text[i]
        # 句読点・記号・改行は句の区切り
        if _is_hard_boundary(ch):
            _close_word(buf, words)
            _close_phrase(words, phrases, max_len)
            i += 1
            continue

        # 空白は語の区切りで、句はそのまま続く
        if ch.isspace():
            _close_word(buf, words)
            i += 1
            continue

        buf.append(ch)
        i += 1

    # 文末で残りを確定する
    _close_word(buf, words)
    _close_phrase(words, phrases, max_len)
    return phrases


# {
#   "責務": "停止語で区切った候補語句を、重複を除いて出現順に返す",
#   "処理": [
#     "引数を検証し、停止語を正規化する",
#     "文章を候補句の列に分ける",
#     "各候補句を語を空白で連結した文字列にする",
#     "初出の順に重複を除く"
#   ],
#   "引数": {
#     "text": "対象の文章（str）",
#     "stopwords": "停止語の集合（str の集合、または list など反復可能な str の集まり）",
#     "max_len": "候補語句に含められる語数の上限（既定値 3）"
#   },
#   "戻り値": {
#     "list[str]": "重複を除いた候補語句。出現順。停止語だけなら空のリスト"
#   },
#   "副作用": {},
#   "エラー": {
#     "TypeError": "text・stopwords・max_len の型が不正（stopwords が str 単独を含む）",
#     "ValueError": "max_len が 1 未満"
#   },
#   "補足": [
#     "英語名は candidate_phrases。日本語の別名は 日本語.候補語句",
#     "語は大文字と小文字を区別する"
#   ]
# }
def candidate_phrases(text, stopwords, max_len=3):
    stopset, max_stop_len = _check_args(text, stopwords, max_len)
    phrases = _extract_phrases(text, stopset, max_stop_len, max_len)
    # 候補句を空白で連結した文字列にし、初出の順に重複を除く
    return list(dict.fromkeys(" ".join(p) for p in phrases))


# {
#   "責務": "停止語で区切った候補語句を、RAKE のスコアの降順に並べて返す",
#   "処理": [
#     "引数を検証し、候補句の列を作る",
#     "候補句ごとに、出現する語の deg（共起の数、語自身を含む）と freq（出現数）を数える",
#     "語のスコアを deg(w) / freq(w) とする",
#     "候補句のスコアを構成語のスコアの和とする",
#     "スコアの降順に並べ、同点は候補句の辞書順にする"
#   ],
#   "引数": {
#     "text": "対象の文章（str）",
#     "stopwords": "停止語の集合（str の集合、または list など反復可能な str の集まり）",
#     "max_len": "候補語句に含められる語数の上限（既定値 3）"
#   },
#   "戻り値": {
#     "list[tuple[str, float]]": "(候補語句, スコア) の列。スコアの降順、同点は候補語句の辞書順"
#   },
#   "副作用": {},
#   "エラー": {
#     "TypeError": "text・stopwords・max_len の型が不正（stopwords が str 単独を含む）",
#     "ValueError": "max_len が 1 未満"
#   },
#   "補足": [
#     "スコアの計算は分数（Fraction）で行い、同点の判定を正確にする。戻り値は float",
#     "deg は、語を含む候補句の語数の合計（語自身を含む共起の数）",
#     "停止語だけの文章は空のリストになる"
#   ]
# }
def rake(text, stopwords, max_len=3):
    stopset, max_stop_len = _check_args(text, stopwords, max_len)
    phrases = _extract_phrases(text, stopset, max_stop_len, max_len)

    # 語ごとに deg（共起の数）と freq（出現数）を数える
    deg = {}
    freq = {}
    for p in phrases:
        size = len(p)
        for w in p:
            deg[w] = deg.get(w, 0) + size
            freq[w] = freq.get(w, 0) + 1

    # 語のスコアは deg(w) / freq(w)
    word_score = {w: Fraction(deg[w], freq[w]) for w in deg}

    # 候補句のスコアは構成語のスコアの和
    phrase_score = {}
    for p in phrases:
        key = " ".join(p)
        if key not in phrase_score:
            phrase_score[key] = sum((word_score[w] for w in p), Fraction(0))

    # スコアの降順、同点は候補句の辞書順
    ranked = sorted(phrase_score.items(), key=lambda kv: (-kv[1], kv[0]))
    return [(key, float(score)) for key, score in ranked]
