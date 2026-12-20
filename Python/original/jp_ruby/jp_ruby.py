"""漢字に振り仮名（ルビ）を付ける HTML の <ruby> タグを作る（標準ライブラリの html のみ）。

入力の文字列はすべて html.escape でエスケープし、HTML の注入を防ぐ。
本文と読みは str で受け取り、<ruby>本文<rt>読み</rt></ruby> の形の str を返す。
"""

import html

# {
#   "責務": {"_require_base": "本文が空でない str であることを確かめる"},
#   "処理": ["str でなければ TypeError を送出する", "空文字列なら ValueError を送出する"],
#   "引数": {"base": "確かめる本文"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "str でない", "ValueError": "空文字列"},
#   "補足": ["ruby の先頭で呼び、本文の不正を早く知らせる"]
# }
def _require_base(base) -> None:
    # str 以外（bytes や None を含む）は本文として受け付けない
    if not isinstance(base, str):
        raise TypeError("base は str である必要があります")
    # 本文が空では振り仮名を付ける対象がないため、エラーにする
    if base == "":
        raise ValueError("base は空にできません")


# {
#   "責務": {"escape": "HTML の特殊文字（& < > \" '）をエスケープする"},
#   "処理": ["text が str か確かめる", "html.escape を quote=True で呼ぶ"],
#   "引数": {"text": "エスケープする文字列"},
#   "戻り値": {"result": "エスケープ済みの文字列"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["& < > \" ' の 5 文字を実体参照に変換する", "例: escape('<script>') は '&lt;script&gt;' になる"]
# }
def escape(text: str) -> str:
    # str 以外は html.escape に渡すと分かりにくい例外になるため、先に型を確かめる
    if not isinstance(text, str):
        raise TypeError("text は str である必要があります")
    # quote=True で二重引用符と単一引用符も変換し、属性値の中でも安全にする
    return html.escape(text, quote=True)


# {
#   "責務": {"ruby": "1 組の本文と読みから <ruby> の HTML を作る"},
#   "処理": ["base が空でない str か確かめる", "reading が None または空文字列なら escape(base) を返す", "reading が str か確かめる", "本文と読みをエスケープして <ruby> で囲む"],
#   "引数": {
#     "base": "本文（空でない str）",
#     "reading": "読み（str。None または空文字列のときは振り仮名を付けない）"
#   },
#   "戻り値": {"result": "<ruby>本文<rt>読み</rt></ruby> の形の HTML 文字列（読みが無いときは本文だけ）"},
#   "エラー": {
#     "TypeError": "base が str でない、または reading が None でも str でもない",
#     "ValueError": "base が空文字列"
#   },
#   "補足": ["例: ruby('漢字', 'かんじ') は '<ruby>漢字<rt>かんじ</rt></ruby>' になる", "rt の外の本文もエスケープされる"]
# }
def ruby(base: str, reading=None) -> str:
    # 本文を検査してから組み立てる
    _require_base(base)
    # 読みが無い（None または空文字列）ときは、振り仮名を付けず本文だけを出す
    if reading is None or reading == "":
        return escape(base)
    # 読みは str のみ受け付ける（None と空文字列はここまでに処理済み）
    if not isinstance(reading, str):
        raise TypeError("reading は str である必要があります")
    # 本文と読みをそれぞれエスケープし、<ruby> と <rt> で囲む
    return f"<ruby>{escape(base)}<rt>{escape(reading)}</rt></ruby>"


# {
#   "責務": {"ruby_text": "(本文, 読み) の組の列を連結して HTML 文字列にする"},
#   "処理": ["pairs を順に取り出す", "各要素が 2 要素の tuple か確かめる", "各組を ruby で変換する", "変換結果を順に連結する"],
#   "引数": {"pairs": "(本文, 読み) の tuple を並べた反復可能オブジェクト"},
#   "戻り値": {"result": "各組の ruby 結果を連結した HTML 文字列（組が無ければ空文字列）"},
#   "エラー": {
#     "ValueError": "組が 2 要素の tuple でない",
#     "TypeError": "pairs が反復可能でない、または組の本文・読みの型が不正（ruby の規則に従う）"
#   },
#   "補足": ["読みが None または空文字列の組は、本文だけを出す", "例: ruby_text([('漢字', 'かんじ'), ('の', None)]) は '<ruby>漢字<rt>かんじ</rt></ruby>の' になる"]
# }
def ruby_text(pairs) -> str:
    # 各組の変換結果を集めてから、最後にまとめて連結する
    parts = []
    # pairs の各組を順に処理する
    for pair in pairs:
        # 組は 2 要素の tuple に限る（list や文字列は受け付けない）
        if not isinstance(pair, tuple) or len(pair) != 2:
            raise ValueError("pairs の各要素は (本文, 読み) の 2 要素の tuple である必要があります")
        base, reading = pair
        # 1 組を ruby で HTML にして集める
        parts.append(ruby(base, reading))
    # 集めた断片を連結して 1 つの文字列にする
    return "".join(parts)
