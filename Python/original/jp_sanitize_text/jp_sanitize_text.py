"""HTML の危険な要素を、標準ライブラリだけで取り除くモジュールです。

完全な安全性は保証しません。表示前の検査や除去の補助に使ってください。
"""

from html.parser import HTMLParser

# 開始タグから対応する終了タグまで、内容ごと読み飛ばす要素名
_SKIP_TAGS = ("script", "style")


# {
#   "責務": { "_StripParser": "HTML を読み、危険な要素を除いたテキストを集める" },
#   "フィールド": {
#     "_parts": "残すテキストの断片を出現順に保持する",
#     "_skip_tag": "内容を読み飛ばしている要素名（読み飛ばし中でなければ None）"
#   },
#   "処理": [
#     "script と style の開始タグで読み飛ばしを始める",
#     "対応する終了タグで読み飛ばしを終える",
#     "読み飛ばし中でない本文と文字参照を残す",
#     "それ以外のタグは残さない"
#   ],
#   "補足": [
#     "convert_charrefs を False にし、文字参照を handle_entityref と handle_charref で受け取る",
#     "script と style の内容は HTMLParser が CDATA として扱うため、内部のタグは読まれない",
#     "コメント・宣言・処理命令は残さない"
#   ]
# }
class _StripParser(HTMLParser):
    # {
    #   "責務": { "__init__": "文字参照を変換しない設定で解析器を初期化する" },
    #   "処理": ["HTMLParser を convert_charrefs=False で初期化する", "断片の保持先と読み飛ばし状態を初期化する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def __init__(self):
        # 文字参照を元の形で受け取るため convert_charrefs を False にする
        super().__init__(convert_charrefs=False)
        self._parts = []
        self._skip_tag = None

    # {
    #   "責務": { "handle_starttag": "開始タグを処理し、script と style の読み飛ばしを始める" },
    #   "処理": [
    #     "読み飛ばし中なら何もしない",
    #     "script または style なら読み飛ばしの対象として記録する",
    #     "それ以外のタグは捨てる"
    #   ],
    #   "引数": {
    #     "tag": "小文字化された要素名",
    #     "attrs": "属性の (名前, 値) の配列（使わない）"
    #   },
    #   "戻り値": [],
    #   "副作用": { "_skip_tag": "script または style の開始時に要素名を記録する" }
    # }
    def handle_starttag(self, tag, attrs):
        # 読み飛ばし中は開始タグも内容の一部として扱う
        if self._skip_tag is not None:
            return
        # script と style は内容ごと除くため、読み飛ばしの対象にする
        if tag in _SKIP_TAGS:
            self._skip_tag = tag

    # {
    #   "責務": { "handle_startendtag": "自己終了タグを開始タグと同じく扱う" },
    #   "処理": ["handle_starttag に任せる"],
    #   "引数": {
    #     "tag": "小文字化された要素名",
    #     "attrs": "属性の (名前, 値) の配列（使わない）"
    #   },
    #   "戻り値": [],
    #   "補足": ["HTML では <script/> も内容を読み飛ばす開始タグとして扱うため、同じ処理にする"]
    # }
    def handle_startendtag(self, tag, attrs):
        # <script/> も読み飛ばしを始める開始タグとして扱う
        self.handle_starttag(tag, attrs)

    # {
    #   "責務": { "handle_endtag": "読み飛ばし中の要素の終了タグで読み飛ばしを終える" },
    #   "処理": [
    #     "読み飛ばし中で、終了タグが対応する要素名と一致するなら読み飛ばしを終える",
    #     "それ以外の終了タグは捨てる"
    #   ],
    #   "引数": { "tag": "小文字化された要素名" },
    #   "戻り値": [],
    #   "副作用": { "_skip_tag": "対応する終了タグで None に戻す" }
    # }
    def handle_endtag(self, tag):
        # 読み飛ばし中の要素の終了タグに達したら読み飛ばしを終える
        if self._skip_tag is not None and tag == self._skip_tag:
            self._skip_tag = None

    # {
    #   "責務": { "handle_data": "読み飛ばし中でない本文を残す" },
    #   "処理": ["読み飛ばし中なら捨てる", "それ以外は断片として保持する"],
    #   "引数": { "data": "本文の文字列" },
    #   "戻り値": [],
    #   "副作用": { "_parts": "本文の断片を追加する" }
    # }
    def handle_data(self, data):
        # script と style の内容は読み飛ばす
        if self._skip_tag is not None:
            return
        self._parts.append(data)

    # {
    #   "責務": { "handle_entityref": "名前付きの文字参照を元の形で残す" },
    #   "処理": ["読み飛ばし中なら捨てる", "&名前; の形に組み直して保持する"],
    #   "引数": { "name": "文字参照の名前（例: amp）" },
    #   "戻り値": [],
    #   "副作用": { "_parts": "文字参照の断片を追加する" },
    #   "補足": ["元に終端の ; が無かった場合も ; を付けて出す"]
    # }
    def handle_entityref(self, name):
        # 読み飛ばし中の文字参照は残さない
        if self._skip_tag is not None:
            return
        self._parts.append("&" + name + ";")

    # {
    #   "責務": { "handle_charref": "数値の文字参照を元の形で残す" },
    #   "処理": ["読み飛ばし中なら捨てる", "&#番号; の形に組み直して保持する"],
    #   "引数": { "name": "文字参照の中身（例: 12354 や x3042）" },
    #   "戻り値": [],
    #   "副作用": { "_parts": "文字参照の断片を追加する" },
    #   "補足": ["元に終端の ; が無かった場合も ; を付けて出す"]
    # }
    def handle_charref(self, name):
        # 読み飛ばし中の文字参照は残さない
        if self._skip_tag is not None:
            return
        self._parts.append("&#" + name + ";")

    # {
    #   "責務": { "text": "保持した断片を連結して返す" },
    #   "処理": ["断片を出現順に連結する"],
    #   "引数": {},
    #   "戻り値": { "text": "除去後の文字列" }
    # }
    def text(self):
        # 残した断片を連結して返す
        return "".join(self._parts)


# {
#   "責務": { "strip_dangerous": "HTML から script と style の要素とタグを除き、残りの文字を返す" },
#   "処理": [
#     "引数が str であることを確認する",
#     "_StripParser に入力を渡して解析を終える",
#     "残ったテキストと文字参照を返す"
#   ],
#   "引数": { "html": "除去したい HTML の文字列" },
#   "戻り値": { "text": "script と style の内容とタグを除いた文字列。文字参照は元の形で残す" },
#   "エラー": { "TypeError": "html が str ではない" },
#   "補足": [
#     "完全な安全性は保証しない。検査や表示前の補助として使う",
#     "script と style の閉じ忘れは、入力の終わりまで読み飛ばす",
#     "HTML 以外の不正な入力は、HTMLParser の規則に従って解析する"
#   ]
# }
def strip_dangerous(html):
    # 型が str でなければ解析せずに例外を出す
    if not isinstance(html, str):
        raise TypeError("html は str で指定してください")
    # 解析器に全文を渡し、終わりまで処理する
    parser = _StripParser()
    parser.feed(html)
    parser.close()
    # 残したテキストを返す
    return parser.text()
