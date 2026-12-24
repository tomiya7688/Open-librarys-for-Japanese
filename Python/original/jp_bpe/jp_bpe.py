"""Byte-Pair Encoding（BPE）による文字列の学習・分割・復元を行うモジュールです。

外部の辞書や形態素解析を使わず、文字の隣接ペアを頻度順に結合して語彙を作ります。
"""

from collections import Counter


# {
#   "責務": { "_merge_sequence": "トークンの列の中で、指定した隣接ペアを左から順に1つのトークンへ結合する" },
#   "処理": [
#     "結合結果を入れるリストを用意する",
#     "左から順に位置を見る",
#     "現在位置と次の位置が指定ペアと一致したら、連結した1つのトークンを出力し2つ進む",
#     "一致しなければ現在のトークンをそのまま出力し1つ進む"
#   ],
#   "引数": {
#     "seq": "トークン（文字列）の列",
#     "pair": "結合対象の (左, 右) のタプル"
#   },
#   "戻り値": { "merged": "結合後の新しいトークンのリスト" },
#   "副作用": { "なし": "引数の seq は変更しない" },
#   "補足": [
#     "重なるペアは左から非重複に結合する（例: [a, a, a] と (a, a) は [aa, a]）",
#     "学習時と符号化時で同じ結合手順を使うため、両者の結果は一致する"
#   ]
# }
def _merge_sequence(seq, pair):
    # 結合結果を入れるリスト
    merged = []
    # 現在の位置
    i = 0
    while i < len(seq):
        # 次の位置があり、指定ペアと一致するかを確かめる
        if i + 1 < len(seq) and seq[i] == pair[0] and seq[i + 1] == pair[1]:
            merged.append(seq[i] + seq[i + 1])
            i += 2
        else:
            merged.append(seq[i])
            i += 1
    return merged


# {
#   "責務": { "BPE": "文字列の隣接ペアを頻度順に結合する規則を学習し、学習した規則で文字列の符号化と復号を行う" },
#   "フィールド": {
#     "_merges": "学習した結合規則のリスト。(左, 右) のタプルを学習順に並べる。未学習のときは空リスト"
#   },
#   "処理": [
#     "fit で結合規則を学習する",
#     "encode で文字列を文字単位に分け、学習順に規則を適用する",
#     "decode でトークンを連結して元の文字列に戻す"
#   ],
#   "補足": [
#     "decode(encode(x)) == x を保証する",
#     "学習していないモデルの encode は文字単位の分割を返す",
#     "出典は Gage (1994) の圧縮手法と Sennrich, Haddow & Birch (2016) のサブワード分割への応用"
#   ]
# }
class BPE:
    # {
    #   "責務": { "__init__": "未学習の空のモデルを作る" },
    #   "処理": ["結合規則のリストを空にする"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def __init__(self):
        # 学習した結合規則（未学習なら空）
        self._merges = []

    # {
    #   "責務": { "fit": "文章の列から頻出の隣接ペアを merges 回まで結合する規則を学習する" },
    #   "処理": [
    #     "merges が int かつ 0 以上であることを検証する",
    #     "texts が文字列の列であることを検証し、各文章を文字の列にする",
    #     "前回の学習結果を捨てる",
    #     "各文章内の隣接ペアの頻度を数える（文章をまたぐペアは数えない）",
    #     "頻度が最大のペアを選ぶ。同頻度ならペアの辞書順で先のものを選ぶ",
    #     "選んだペアを規則として記録し、全文章に結合を適用する",
    #     "ペアが無くなったら、merges 回に達していなくても終了する"
    #   ],
    #   "引数": {
    #     "texts": "文字列の反復可能オブジェクト（単独の str は不可）",
    #     "merges": "結合を行う最大回数（int, 0 以上。既定値 10）"
    #   },
    #   "戻り値": [],
    #   "副作用": { "self._merges": "学習した結合規則で置き換える" },
    #   "エラー": {
    #     "TypeError": "merges が int でない（bool を含む）、texts が str 単独、または texts の要素が str でない",
    #     "ValueError": "merges が負"
    #   },
    #   "補足": [
    #     "戻り値は None（返り値なし）",
    #     "texts は1回だけ走査する。ジェネレーターも受け付ける",
    #     "ペアの辞書順は (左, 右) のタプルの順序で比べる"
    #   ]
    # }
    def fit(self, texts, merges=10):
        # merges は bool を除く int であること
        if isinstance(merges, bool) or not isinstance(merges, int):
            raise TypeError("merges は int で指定してください")
        if merges < 0:
            raise ValueError("merges は 0 以上で指定してください")
        # 単独の str は文字の列とみなされ誤用になりやすいので拒否する
        if isinstance(texts, str):
            raise TypeError("texts は文字列の列で指定してください（単独の str は不可）")
        # 文章ごとに文字の列へ分ける
        sequences = []
        for text in texts:
            if not isinstance(text, str):
                raise TypeError("texts の要素は str である必要があります")
            sequences.append(list(text))
        # 学習し直すので、前回の規則を捨てる
        self._merges = []
        for _ in range(merges):
            # 各文章内の隣接ペアの頻度を数える
            counts = Counter()
            for seq in sequences:
                counts.update(zip(seq, seq[1:]))
            if not counts:
                # 結合できるペアが無いので学習を終える
                break
            # 頻度の多い順、同頻度ならペアの辞書順で先のものを選ぶ（再現性のため）
            best = min(counts, key=lambda p: (-counts[p], p))
            self._merges.append(best)
            # 全文章に新しい規則を適用する
            sequences = [_merge_sequence(seq, best) for seq in sequences]

    # {
    #   "責務": { "encode": "学習した規則で文字列を分割する" },
    #   "処理": [
    #     "text が str であることを検証する",
    #     "文字単位の列を作る",
    #     "学習順に各結合規則を適用する"
    #   ],
    #   "引数": { "text": "分割する文字列" },
    #   "戻り値": { "tokens": "分割したトークン（文字列）のリスト。空文字列なら空リスト" },
    #   "エラー": { "TypeError": "text が str でない" },
    #   "補足": [
    #     "未学習のモデルでは文字単位の分割を返す",
    #     "decode(encode(text)) == text が成り立つ"
    #   ]
    # }
    def encode(self, text):
        if not isinstance(text, str):
            raise TypeError("text は str で指定してください")
        # 文字単位の列から始める
        seq = list(text)
        # 学習した順に規則を適用する（順序を変えると結果が変わる）
        for pair in self._merges:
            seq = _merge_sequence(seq, pair)
        return seq

    # {
    #   "責務": { "decode": "トークンの列を連結して元の文字列に戻す" },
    #   "処理": [
    #     "tokens が str 単独でないことを検証する",
    #     "各要素が str であることを検証する",
    #     "要素を順に連結する"
    #   ],
    #   "引数": { "tokens": "トークン（文字列）の反復可能オブジェクト" },
    #   "戻り値": { "text": "連結した文字列" },
    #   "エラー": {
    #     "TypeError": "tokens が str 単独、または要素が str でない"
    #   },
    #   "補足": [
    #     "tokens は1回だけ走査する",
    #     "空のリストを渡すと空文字列を返す"
    #   ]
    # }
    def decode(self, tokens):
        # str 単独は文字ごとのトークンと誤解されやすいので拒否する
        if isinstance(tokens, str):
            raise TypeError("tokens はトークンの列で指定してください（単独の str は不可）")
        # 1回だけ走査できるように、リストへ写しておく
        items = list(tokens)
        for token in items:
            if not isinstance(token, str):
                raise TypeError("tokens の要素は str である必要があります")
        return "".join(items)
