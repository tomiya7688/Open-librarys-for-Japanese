"""HTML の ruby 要素からルビを除いて本文を取り出し、本文とルビの組を取り出す（標準ライブラリの html.parser のみ）。

HTML は HTMLParser で字句に分け、要素の木に組み立ててから処理する。正規表現では解析しない。
ruby 以外の部分は元の文字列をそのまま残すため、タグの書き方や実体参照は変わらない。
"""

import html
from html.parser import HTMLParser

# 終了タグを持たない要素。開いたままにせず、その場で閉じた扱いにする
_VOID_ELEMENTS = frozenset(
    ["area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"]
)

# ruby の注釈に使うタグ名。ruby の内側で対応しない終了タグを取り除くかの判定に使う
_RUBY_MARKUP = frozenset(["ruby", "rb", "rt", "rp"])


# {
#   "責務": {"_require_str": "引数が str であることを確かめる"},
#   "処理": ["str でなければ TypeError を送出する"],
#   "引数": {"value": "確かめる値"},
#   "戻り値": [],
#   "エラー": {"TypeError": "value が str でない"},
#   "補足": ["bytes や None も受け付けない"]
# }
def _require_str(value) -> None:
    # str 以外は HTML として解析しない
    if not isinstance(value, str):
        raise TypeError("html_text は str である必要があります")


# {
#   "責務": {"_line_starts": "各行の先頭の文字位置を一覧にする"},
#   "処理": ["先頭行の 0 を入れる", "改行文字の次の位置を順に入れる"],
#   "引数": {"source": "元の HTML 文字列"},
#   "戻り値": {"starts": "各行の先頭の文字位置のリスト（1 行目は 0）"},
#   "補足": ["HTMLParser の行番号は改行文字の数で数えるため、それに合わせる"]
# }
def _line_starts(source: str) -> list:
    # 1 行目は文字位置 0 から始まる
    starts = [0]
    # 改行の直後の位置を行の先頭として記録する
    for index, char in enumerate(source):
        if char == "\n":
            starts.append(index + 1)
    return starts


# {
#   "責務": {"_Node": "HTML の要素・文字・その他の字句を木のノードとして保持する"},
#   "フィールド": {
#     "kind": "elem（要素）・text（文字データ）・endtag（開始に対応しない終了タグ）・other（コメントや宣言など）のどれか",
#     "name": "要素名または終了タグ名（小文字）。text と other では None",
#     "raw": "元の HTML の該当部分（text・endtag・other で使う）",
#     "open_raw": "開始タグの元の文字列（elem で使う）",
#     "close_raw": "終了タグの元の文字列。終了タグが無いとき（閉じられていないとき）は None",
#     "children": "子ノードのリスト（elem で使う）"
#   },
#   "処理": ["種類・名前・元の文字列を受け取って保持する", "子ノードのリストを空で作る"],
#   "補足": ["void 要素と <name/> の形の要素は close_raw を空文字列にして、閉じた扱いにする"]
# }
class _Node:
    # 種類・名前・元の文字列を設定し、子ノードは空で始める
    def __init__(self, kind, name=None, raw="", open_raw="", close_raw=None):
        # 要素の種類（elem・text・endtag・other のどれか）
        self.kind = kind
        # 要素名または終了タグ名（文字データなどでは None）
        self.name = name
        # 文字データなどの元の文字列
        self.raw = raw
        # 開始タグの元の文字列
        self.open_raw = open_raw
        # 終了タグの元の文字列（閉じられていなければ None）
        self.close_raw = close_raw
        # 子ノードのリスト
        self.children = []


# {
#   "責務": {"_EventCollector": "HTML の字句を、元の文字列上の位置つきで記録する"},
#   "フィールド": {
#     "events": "(種類, 名前, 開始位置) の字句の列。種類は start・selfclose・end・text・other のどれか",
#     "_line_starts": "各行の先頭の文字位置のリスト（行と列から文字位置を求めるのに使う）",
#     "_source": "解析する元の HTML 文字列"
#   },
#   "処理": ["文字参照を変換せず、字句を HTMLParser から受け取る", "各字句の開始位置を記録する"],
#   "補足": ["convert_charrefs=False にして &amp; などを元の文字列のまま残す"]
# }
class _EventCollector(HTMLParser):
    # 解析する文字列と行の位置を準備し、字句の記録を空で始める
    def __init__(self, source):
        # 文字参照を変換せず、元の文字列のまま字句として受け取る
        super().__init__(convert_charrefs=False)
        # 行と列から文字位置を求めるための行の先頭位置
        self._line_starts = _line_starts(source)
        # 解析した字句の列
        self.events = []
        # 解析する元の文字列
        self._source = source

    # {
    #   "責務": {"_position": "HTMLParser の現在位置を文字位置に直す"},
    #   "処理": ["（行, 列）を取り出す", "行の先頭位置に列を足す"],
    #   "戻り値": {"position": "元の文字列上の文字位置"}
    # }
    def _position(self) -> int:
        # HTMLParser の位置は（1 始まりの行, 0 始まりの列）なので、文字位置に直す
        lineno, column = self.getpos()
        return self._line_starts[lineno - 1] + column

    # {
    #   "責務": {"handle_starttag": "開始タグの字句を記録する"},
    #   "処理": ["現在の位置を求める", "start の字句として記録する"],
    #   "引数": {"tag": "タグ名（小文字）", "attrs": "属性の一覧（元の文字列を使うため参照しない）"},
    #   "戻り値": []
    # }
    def handle_starttag(self, tag, attrs):
        # 属性は元の文字列で残すため、ここでは使わない
        self.events.append(("start", tag, self._position()))

    # {
    #   "責務": {"handle_startendtag": "<name/> の形の字句を記録する"},
    #   "処理": ["現在の位置を求める", "selfclose の字句として記録する"],
    #   "引数": {"tag": "タグ名（小文字）", "attrs": "属性の一覧（参照しない）"},
    #   "戻り値": []
    # }
    def handle_startendtag(self, tag, attrs):
        # 自己終了の形は、既定の動作（開始と終了の 2 回の通知）にせず 1 回だけ記録する
        self.events.append(("selfclose", tag, self._position()))

    # {
    #   "責務": {"handle_endtag": "終了タグの字句を記録する"},
    #   "処理": ["現在の位置を求める", "end の字句として記録する"],
    #   "引数": {"tag": "タグ名（小文字）"},
    #   "戻り値": []
    # }
    def handle_endtag(self, tag):
        self.events.append(("end", tag, self._position()))

    # {
    #   "責務": {"handle_data": "文字データと文字参照を text の字句として記録する"},
    #   "処理": ["現在の位置を求める", "text の字句として記録する"],
    #   "引数": {"data": "文字データ（元の文字列を使うため参照しない）"},
    #   "戻り値": []
    # }
    def handle_data(self, data):
        self.events.append(("text", None, self._position()))

    # 文字参照（&amp; や &#x41; など）も、文字データと同じ text として扱う
    handle_entityref = handle_data
    handle_charref = handle_data

    # {
    #   "責務": {"handle_other": "コメント・宣言・処理命令を other の字句として記録する"},
    #   "処理": ["現在の位置を求める", "other の字句として記録する"],
    #   "引数": {"data": "内容（元の文字列を使うため参照しない）"},
    #   "戻り値": []
    # }
    def handle_other(self, data):
        self.events.append(("other", None, self._position()))

    # コメント・宣言・処理命令・未知の宣言も、そのまま残す other として扱う
    handle_comment = handle_other
    handle_decl = handle_other
    handle_pi = handle_other
    unknown_decl = handle_other


# {
#   "責務": {"_collect_events": "HTML 文字列を字句の列に分ける"},
#   "処理": ["_EventCollector で解析する", "未完成の字句も含めて閉じる", "記録した字句の列を返す"],
#   "引数": {"source": "解析する HTML 文字列（str）"},
#   "戻り値": {"events": "(種類, 名前, 開始位置) の字句の列"},
#   "補足": ["入力の型は呼び出し側で確かめてある前提"]
# }
def _collect_events(source: str) -> list:
    # 字句を記録する解析器を作り、全体を読み込む
    collector = _EventCollector(source)
    collector.feed(source)
    # 末尾に残った字句（閉じていない文字データなど）も記録する
    collector.close()
    return collector.events


# {
#   "責務": {"_find_open": "開いている要素のうち、指定した名前に最も近いものを探す"},
#   "処理": ["スタックの末尾から先頭に向かって名前を比べる", "見つかった位置を返す"],
#   "引数": {
#     "stack": "開いている要素のスタック（先頭は根ノード）",
#     "name": "探す要素名"
#   },
#   "戻り値": {"index": "見つかった要素のスタック上の位置。無ければ None"},
#   "補足": ["根ノード（先頭）は要素名を持たないため探索しない"]
# }
def _find_open(stack: list, name: str):
    # 内側（末尾側）から探し、最初に見つかったものを使う
    for index in range(len(stack) - 1, 0, -1):
        if stack[index].name == name:
            return index
    return None


# {
#   "責務": {"_build_tree": "字句の列から要素の木を組み立てる"},
#   "処理": [
#     "各字句の元の文字列を、開始位置から次の字句の開始位置までで切り出す",
#     "開始タグは要素を作って子として加え、void 要素以外は開いたまま積む",
#     "終了タグは開いている同名の要素を閉じ、その内側の要素は終了タグなしで閉じる",
#     "対応する開始が無い終了タグは endtag の字句として残す"
#   ],
#   "引数": {
#     "source": "元の HTML 文字列",
#     "events": "_collect_events が返した字句の列"
#   },
#   "戻り値": {"root": "要素名を持たない根ノード（全体の子を持つ）"},
#   "補足": ["切り出した元の文字列を連結すると、元の HTML と同じになる"]
# }
def _build_tree(source: str, events: list) -> _Node:
    # 各字句の開始位置を並べ、末尾には文字列の長さを入れる（最後の字句の終わりに使う）
    starts = [position for (_kind, _name, position) in events]
    starts.append(len(source))
    # 木の根と、開いている要素のスタック（根から始める）
    root = _Node("elem")
    stack = [root]
    for number, (kind, name, _pos) in enumerate(events):
        # この字句の元の文字列
        raw = source[starts[number]:starts[number + 1]]
        # 次の字句を入れる親は、開いている要素の一番内側
        parent = stack[-1]
        if kind == "start":
            node = _Node("elem", name=name, open_raw=raw)
            parent.children.append(node)
            # 終了タグを待つ要素だけを開いたまま積む。void 要素は閉じた扱いにする
            if name in _VOID_ELEMENTS:
                node.close_raw = ""
            else:
                stack.append(node)
        elif kind == "selfclose":
            # <name/> の形は子を持たない完結した要素にする
            parent.children.append(_Node("elem", name=name, open_raw=raw, close_raw=""))
        elif kind == "end":
            open_index = _find_open(stack, name)
            if open_index is None:
                # 開始に対応しない終了タグは、元の文字列のまま残す字句にする
                parent.children.append(_Node("endtag", name=name, raw=raw))
            else:
                # 対応する要素を閉じ、その内側の要素は終了タグなしで閉じる
                stack[open_index].close_raw = raw
                del stack[open_index:]
        elif kind == "text":
            parent.children.append(_Node("text", raw=raw))
        else:
            parent.children.append(_Node("other", raw=raw))
    return root


# {
#   "責務": {"_check_ruby_closed": "終了タグのない ruby 要素が無いか確かめる"},
#   "処理": ["子の要素を順に調べる", "ruby で終了タグが無ければ ValueError を送出する", "子の要素の中も同じように調べる"],
#   "引数": {"node": "調べる木のノード"},
#   "戻り値": [],
#   "エラー": {"ValueError": "閉じられていない ruby 要素がある"},
#   "補足": ["閉じられていない ruby は、親の終了タグで暗黙に閉じられた場合も含む"]
# }
def _check_ruby_closed(node: _Node) -> None:
    # 子の要素だけを調べる（文字データなどは対象外）
    for child in node.children:
        if child.kind != "elem":
            continue
        # 終了タグが無い ruby は、本文とルビの対応が決められないためエラーにする
        if child.name == "ruby" and child.close_raw is None:
            raise ValueError("閉じられていない ruby 要素があります")
        _check_ruby_closed(child)


# {
#   "責務": {"_parse": "HTML 文字列を要素の木にし、閉じていない ruby が無いか確かめる"},
#   "処理": ["字句に分ける", "要素の木に組み立てる", "閉じていない ruby があれば ValueError にする"],
#   "引数": {"source": "解析する HTML 文字列（str）"},
#   "戻り値": {"root": "要素の木の根ノード"},
#   "エラー": {"ValueError": "閉じられていない ruby 要素がある"},
#   "補足": ["空文字列は子を持たない根ノードになる"]
# }
def _parse(source: str) -> _Node:
    # 字句に分けてから木を組み立てる
    events = _collect_events(source)
    root = _build_tree(source, events)
    # ruby の終了タグが無い場合は、ここで止める
    _check_ruby_closed(root)
    return root


# {
#   "責務": {"_render_stripped": "ruby の注釈を除き、その他の部分は元の文字列のまま書き出す"},
#   "処理": [
#     "ruby と ruby 内の rb は、タグだけを除いて中身を書き出す",
#     "ruby 内の rt と rp は、中身ごと除く",
#     "ruby の注釈以外の要素は、開始タグ・中身・終了タグをそのまま書き出す",
#     "ruby 内の対応しない終了タグのうち注釈用のものは除く"
#   ],
#   "引数": {
#     "children": "書き出す子ノードのリスト",
#     "in_ruby": "子が ruby の内側にあるかどうか",
#     "out": "書き出した文字列の断片を集めるリスト（この関数が追加する）"
#   },
#   "戻り値": [],
#   "補足": ["ruby の外の rb・rt・rp は注釈ではない通常のタグとして残す"]
# }
def _render_stripped(children, in_ruby: bool, out: list) -> None:
    # 子を順に書き出す
    for child in children:
        if child.kind == "elem":
            name = child.name
            # ruby と、ruby の内側の rb は、タグだけを除いて中身を書き出す
            if name == "ruby" or (name == "rb" and in_ruby):
                _render_stripped(child.children, True, out)
            # ruby の内側の rt と rp は、中身ごと除く
            elif name in ("rt", "rp") and in_ruby:
                continue
            # それ以外の要素は、元の開始タグ・中身・終了タグをそのまま残す
            else:
                out.append(child.open_raw)
                _render_stripped(child.children, in_ruby, out)
                # 終了タグが無い要素（void や閉じられていない要素）は空として扱う
                out.append(child.close_raw or "")
        elif child.kind == "endtag":
            # ruby の内側の注釈用の終了タグは、対応する開始が無い断片として除く
            if in_ruby and child.name in _RUBY_MARKUP:
                continue
            out.append(child.raw)
        else:
            # 文字データ・コメントなどは元の文字列のまま残す
            out.append(child.raw)


# {
#   "責務": {"_find_parts": "ruby の内側から指定した名前の要素を探す"},
#   "処理": ["子の要素を順に見る", "名前が一致すれば集め、その中には入らない", "入れ子の ruby の中には入らない", "それ以外は子をさらに探す"],
#   "引数": {
#     "node": "探す対象の ruby 要素（またはその子）",
#     "name": "探す要素名（rb または rt）"
#   },
#   "戻り値": {"found": "見つかった要素のリスト（見つからなければ空リスト）"},
#   "補足": ["入れ子の ruby の rb や rt は、その内側の ruby のものとして扱う"]
# }
def _find_parts(node: _Node, name: str) -> list:
    found = []
    for child in node.children:
        if child.kind != "elem":
            continue
        # 名前が一致した要素は集める（その中の要素は探さない）
        if child.name == name:
            found.append(child)
        # 入れ子の ruby は、外側の ruby の注釈として数えない
        elif child.name != "ruby":
            found.extend(_find_parts(child, name))
    return found


# {
#   "責務": {"_collect_text": "要素の中の文字を、rt と rp を除いて pieces に追加する"},
#   "処理": ["子を順に見る", "文字データは実体参照を戻して追加する", "rt と rp の要素は中身ごと飛ばす", "それ以外の要素は中を再帰的に調べる"],
#   "引数": {
#     "node": "文字を集める要素",
#     "pieces": "集めた文字列の断片のリスト（この関数が追加する）"
#   },
#   "戻り値": [],
#   "補足": ["入れ子の ruby の本文は含め、その中の rt と rp は除く"]
# }
def _collect_text(node: _Node, pieces: list) -> None:
    for child in node.children:
        if child.kind == "text":
            # 元の文字列の実体参照（&amp; など）を文字に戻す
            pieces.append(html.unescape(child.raw))
        elif child.kind == "elem" and child.name not in ("rt", "rp"):
            _collect_text(child, pieces)


# {
#   "責務": {"_text_of": "要素の中の文字を、rt と rp を除いて連結する"},
#   "処理": ["_collect_text で断片を集める", "断片を連結して返す"],
#   "引数": {"node": "文字を集める要素"},
#   "戻り値": {"text": "rt と rp を除いた文字列（無ければ空文字列）"},
#   "補足": ["要素自身のタグは含めない"]
# }
def _text_of(node: _Node) -> str:
    pieces = []
    _collect_text(node, pieces)
    return "".join(pieces)


# {
#   "責務": {"_ruby_pair": "1 つの ruby 要素から (本文, ルビ) の組を作る"},
#   "処理": ["rb の要素があれば、その中身を本文とする", "rb が無ければ rt と rp を除いた ruby の中身を本文とする", "rt の中身をルビとして連結する"],
#   "引数": {"ruby_node": "ruby 要素のノード"},
#   "戻り値": {"pair": "(本文, ルビ) の組。rt が無ければルビは空文字列"},
#   "補足": ["rt が複数ある場合は、中身をそのまま連結する"]
# }
def _ruby_pair(ruby_node: _Node) -> tuple:
    # rb があれば、その中身を本文とする
    bases = _find_parts(ruby_node, "rb")
    if bases:
        body = "".join(_text_of(base) for base in bases)
    # rb が無ければ、ruby の直接の本文（rt と rp を除いた部分）を本文とする
    else:
        body = _text_of(ruby_node)
    # rt の中身をルビとする（rt が無ければ空）
    readings = _find_parts(ruby_node, "rt")
    reading = "".join(_text_of(reading_node) for reading_node in readings)
    return (body, reading)


# {
#   "責務": {"_collect_rubies": "木の中の ruby 要素を順に見つけ、(本文, ルビ) の組を集める"},
#   "処理": ["子を順に見る", "ruby なら組を作って集める", "ruby の内側（入れ子の ruby を含む）も再帰的に調べる"],
#   "引数": {
#     "node": "調べる木のノード",
#     "out": "集めた組のリスト（この関数が追加する）"
#   },
#   "戻り値": [],
#   "補足": ["外側の ruby を先に、その内側の ruby を後に集める"]
# }
def _collect_rubies(node: _Node, out: list) -> None:
    for child in node.children:
        if child.kind != "elem":
            continue
        # 外側の ruby の組を先に集める
        if child.name == "ruby":
            out.append(_ruby_pair(child))
        # 入れ子の ruby も見つける
        _collect_rubies(child, out)


# {
#   "責務": {"strip_ruby": "HTML の ruby からルビを除き、本文だけを残した HTML を返す"},
#   "処理": [
#     "html_text が str か確かめる",
#     "HTML を要素の木にする（閉じていない ruby があれば ValueError）",
#     "ruby の注釈（rt・rp）を中身ごと除き、ruby と rb のタグを除く",
#     "ruby 以外のタグと文字は元の文字列のまま残す"
#   ],
#   "引数": {"html_text": "ルビを含む HTML 文字列（str）"},
#   "戻り値": {"result": "ルビを除いた HTML 文字列"},
#   "エラー": {
#     "TypeError": "html_text が str でない",
#     "ValueError": "閉じられていない ruby 要素がある"
#   },
#   "補足": ["例: strip_ruby('<ruby>漢字<rt>かんじ</rt></ruby>') は '漢字' になる", "実体参照（&amp; など）は元のまま残す"]
# }
def strip_ruby(html_text: str) -> str:
    # 型を確かめてから解析する
    _require_str(html_text)
    root = _parse(html_text)
    # 断片を集めて最後にまとめて連結する
    out = []
    _render_stripped(root.children, False, out)
    return "".join(out)


# {
#   "責務": {"extract_ruby": "HTML の ruby ごとに (本文, ルビ) の組のリストを返す"},
#   "処理": [
#     "html_text が str か確かめる",
#     "HTML を要素の木にする（閉じていない ruby があれば ValueError）",
#     "ruby を出現順に見つけ、rb（なければ ruby の本文）を本文、rt の中身をルビとして組にする"
#   ],
#   "引数": {"html_text": "ルビを含む HTML 文字列（str）"},
#   "戻り値": {"pairs": "(本文, ルビ) の組のリスト。ruby が無ければ空リスト"},
#   "エラー": {
#     "TypeError": "html_text が str でない",
#     "ValueError": "閉じられていない ruby 要素がある"
#   },
#   "補足": ["例: extract_ruby('<ruby>漢字<rt>かんじ</rt></ruby>') は [('漢字', 'かんじ')] になる", "rt が無い ruby のルビは空文字列"]
# }
def extract_ruby(html_text: str) -> list:
    # 型を確かめてから解析する
    _require_str(html_text)
    root = _parse(html_text)
    # ruby ごとの組を集める
    pairs = []
    _collect_rubies(root, pairs)
    return pairs
