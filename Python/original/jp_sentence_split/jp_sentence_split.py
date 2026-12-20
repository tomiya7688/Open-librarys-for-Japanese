"""日本語の文章を文のリストに分ける（標準ライブラリのみ）。

区切りは「。」「！」「？」「!」「?」。かぎ括弧（「」）と二重かぎ括弧（『』）の中では区切らない。
区切りの記号の直後に続く閉じ括弧（」』）は、直前の文に含める。
"""

# 文を区切る記号の集合（全角・半角の感嘆符と疑問符を含む）
_SEPARATORS = frozenset("。！？!?")

# 開き括弧の集合（入れ子の深さを増やす）
_OPEN_BRACKETS = frozenset("「『")

# 閉じ括弧の集合（入れ子の深さを減らす）
_CLOSE_BRACKETS = frozenset("」』")


# {
#   "責務": {"split_sentences": "日本語の文章を、括弧の外にある区切り記号で文のリストに分ける"},
#   "処理": [
#     "text が str でなければ TypeError を送出する",
#     "1 文字ずつ見て、開き括弧で深さを 1 増やし、閉じ括弧で深さを 1 減らす（0 未満にはしない）",
#     "深さが 0 の区切り記号に当たったら、直後に続く閉じ括弧を同じ文に含めて文を確定する",
#     "末尾に残った文字列があれば、それも 1 文として確定する",
#     "各文の前後の空白を取り除き、空になった文は捨てる"
#   ],
#   "引数": {"text": "分割する日本語の文章（str）"},
#   "戻り値": {"sentences": "文字列のリスト。空文字や空白だけの文字列の入力では空のリスト"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": [
#     "括弧が閉じていない場合、その開き括弧以降は区切らず、末尾まで 1 文として扱う",
#     "「」と『』は同じ深さのカウンタで数える。閉じ括弧が余分にあっても深さは 0 未満にならない",
#     "各文は前後の空白を除いた文字列で返す"
#   ]
# }
def split_sentences(text):
    # 入力が str でなければ不正な型として知らせる
    if not isinstance(text, str):
        raise TypeError("text は文字列（str）である必要があります")

    # 確定した文を入れるリスト
    sentences = []
    # 現在の文を作っている文字の一覧
    buf = []
    # 括弧の入れ子の深さ（0 のときだけ区切る）
    depth = 0
    # 次に読む位置
    i = 0
    n = len(text)

    while i < n:
        ch = text[i]
        # 開き括弧なら深さを増やす
        if ch in _OPEN_BRACKETS:
            depth += 1
        # 閉じ括弧なら深さを減らす（余分な閉じ括弧で負にならないようにする）
        elif ch in _CLOSE_BRACKETS:
            if depth > 0:
                depth -= 1
        buf.append(ch)

        # 括弧の外にある区切り記号なら、直後の閉じ括弧を含めて文を確定する
        if ch in _SEPARATORS and depth == 0:
            i += 1
            while i < n and text[i] in _CLOSE_BRACKETS:
                buf.append(text[i])
                i += 1
            _flush(sentences, buf)
            buf = []
            continue
        i += 1

    # 末尾に残った文字（括弧が閉じていない場合を含む）を 1 文として確定する
    _flush(sentences, buf)
    return sentences


# {
#   "責務": {"_flush": "作りかけの文を、空白を除いたうえで結果のリストに加える"},
#   "処理": ["文字の並びを連結する", "前後の空白を取り除く", "空でなければリストに追加する"],
#   "引数": {
#     "sentences": "確定した文を追加する先のリスト（この関数で変更する）",
#     "buf": "作りかけの文字の一覧（変更しない）"
#   },
#   "戻り値": {"result": "なし（sentences を直接変更する）"},
#   "副作用": {"sentences": "空でない文を末尾に追加する"},
#   "補足": ["空白だけの文は追加しない"]
# }
def _flush(sentences, buf) -> None:
    # 文字の一覧を 1 つの文字列にして、前後の空白を取り除く
    sentence = "".join(buf).strip()
    # 空白だけの文は作らない
    if sentence:
        sentences.append(sentence)
