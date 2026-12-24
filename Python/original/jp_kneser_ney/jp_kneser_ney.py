"""文字の n-gram 言語モデルに interpolated Kneser-Ney 平滑化を施す（標準ライブラリの math と collections のみ）。

学習文を 1 文字ずつ数え、学習に無い文字の並びにも 0 でない確率を与える。式は Kneser と Ney（1995）の interpolated 版を自前で書く。
"""

import math
from collections import Counter

# 文頭を埋める開始記号。長さ 3 の str なので、長さ 1 の文字とは混ざらない
_BOS = "<s>"


# {
#   "責務": {"_check_text": "text が str であることを確かめる"},
#   "処理": ["str でなければ TypeError を送出する"],
#   "引数": {"text": "検査する文字列"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["空文字の扱いは呼び出し元で決める"]
# }
def _check_text(text) -> None:
    # str 以外（None や bytes を含む）は受け付けない
    if not isinstance(text, str):
        raise TypeError("text は str である必要があります")


# {
#   "責務": {"_check_char": "予測する 1 文字が正しい形かを確かめる"},
#   "処理": [
#     "str でなければ TypeError を送出する",
#     "長さが 1 でなければ ValueError を送出する"
#   ],
#   "引数": {"char": "検査する文字"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "char が str でない",
#     "ValueError": "char の長さが 1 でない"
#   },
#   "補足": ["空文字は長さ 0 なので ValueError になる"]
# }
def _check_char(char) -> None:
    if not isinstance(char, str):
        raise TypeError("char は str である必要があります")
    if len(char) != 1:
        raise ValueError("char は 1 文字である必要があります")


# {
#   "責務": {"_check_order": "order が 1 以上の int であることを確かめる"},
#   "処理": [
#     "bool を含む int 以外は TypeError を送出する",
#     "1 未満は ValueError を送出する"
#   ],
#   "引数": {"order": "n-gram の次数"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "order が int でない（bool を含む）",
#     "ValueError": "order が 1 未満"
#   },
#   "補足": ["2.0 のような float も int ではないため拒否する"]
# }
def _check_order(order) -> None:
    # bool は int の部分類だが、フラグを次数として渡した誤りを防ぐため拒否する
    if isinstance(order, bool) or not isinstance(order, int):
        raise TypeError("order は int である必要があります")
    if order < 1:
        raise ValueError("order は 1 以上である必要があります")


# {
#   "責務": {"_check_discount": "discount の型と範囲を確かめる"},
#   "処理": [
#     "bool を含む int と float 以外は TypeError を送出する",
#     "0 より大きく 1 未満で有限でなければ ValueError を送出する"
#   ],
#   "引数": {"discount": "割引の値"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "discount が数値でない（bool を含む）",
#     "ValueError": "discount が 0 以下、1 以上、または NaN・無限大"
#   },
#   "補足": ["NaN は比較が偽になるため、有限かどうかを明示的に確かめる"]
# }
def _check_discount(discount) -> None:
    if isinstance(discount, bool) or not isinstance(discount, (int, float)):
        raise TypeError("discount は int または float である必要があります")
    if not (math.isfinite(discount) and 0.0 < discount < 1.0):
        raise ValueError("discount は 0 より大きく 1 未満である必要があります")


# {
#   "責務": {"_level_counts": "1 段分の数（生の出現数または継続数）を作る"},
#   "処理": [
#     "k が次数と等しく 2 以上なら、列の k-gram の出現数を数える（生の数）",
#     "それ以外は、各 (k+1)-gram の異なりから先頭を除いた k-gram ごとに、先頭の文字の種類数を数える（継続数）",
#     "継続数では先頭が開始記号の (k+1)-gram は数えない（直前の文字ではないため）"
#   ],
#   "引数": {
#     "seq": "開始記号で埋めた文字の list",
#     "k": "この段の gram の長さ（1 以上）",
#     "order": "モデルの次数"
#   },
#   "戻り値": {"counts": "gram（tuple）から数（int）への Counter"},
#   "補足": [
#     "order が 1 のときは最低次数だけなので、継続数を使う",
#     "開始記号は seq の先頭にだけ現れ、末尾に来ない"
#   ]
# }
def _level_counts(seq, k, order):
    # 最高次数（2 以上）は生の出現数を使う
    if k == order and k >= 2:
        return Counter(tuple(seq[i:i + k]) for i in range(len(seq) - k + 1))
    # 最低次数と中間の段は、直前に現れる異なり文字数（継続数）を使う
    grams = {tuple(seq[i:i + k + 1]) for i in range(len(seq) - k)}
    counts = Counter()
    for gram in grams:
        # 先頭が開始記号なら、直前の文字が無いので数えない
        if gram[0] == _BOS:
            continue
        counts[gram[1:]] += 1
    return counts


# {
#   "責務": {"_context_tables": "gram の数から、文脈ごとの合計と種類数を作る"},
#   "処理": [
#     "gram の末尾を除いた文脈 h ごとに、数の合計を求める",
#     "文脈 h ごとに、数が 1 以上の次の文字の種類数を求める"
#   ],
#   "引数": {"counts": "gram（tuple）から数（int）への Counter"},
#   "戻り値": {
#     "totals": "文脈 h から数の合計への Counter",
#     "types": "文脈 h から種類数への Counter"
#   },
#   "補足": ["1 段目の文脈は空の tuple () になり、全体の合計と種類数を表す"]
# }
def _context_tables(counts):
    totals = Counter()
    types = Counter()
    for gram, count in counts.items():
        context = gram[:-1]
        totals[context] += count
        types[context] += 1
    return totals, types


# {
#   "責務": {"KneserNeyModel": "文字の n-gram に interpolated Kneser-Ney 平滑化を施した確率モデル"},
#   "処理": [
#     "fit で学習文から段ごとの数と文脈ごとの合計・種類数を作る",
#     "prob で文脈の末尾から段を下り、最低次数の一様な値から平滑化の式で積み上げる"
#   ],
#   "引数": {
#     "order": "n-gram の次数（1 以上の int、既定 2）",
#     "discount": "絶対割引の値（0 より大きく 1 未満、既定 0.75）"
#   },
#   "フィールド": {
#     "_counts": "段ごとの gram から数への Counter の list",
#     "_ctx_total": "段ごとの文脈から合計への Counter の list",
#     "_ctx_types": "段ごとの文脈から種類数への Counter の list",
#     "_vocab_size": "学習文に現れた異なり文字数",
#     "_fitted": "fit が完了したかどうか"
#   },
#   "副作用": "fit を呼ぶと、以前の学習結果を捨てて作り直す",
#   "エラー": {
#     "TypeError": "order または discount の型が仕様と違う（bool を含む）",
#     "ValueError": "order または discount の範囲が仕様と違う"
#   },
#   "補足": [
#     "未知の文字は、どの文脈でも同じ確率になる（既知の文字と未知の文字 1 種類の合計が 1）",
#     "文頭は開始記号で埋める"
#   ]
# }
class KneserNeyModel:
    def __init__(self, order=2, discount=0.75):
        # 引数の型と範囲を先に確かめる
        _check_order(order)
        _check_discount(discount)
        self._order = order
        self._discount = float(discount)
        self._fitted = False
        self._counts = []
        self._ctx_total = []
        self._ctx_types = []
        self._vocab_size = 0

    # {
    #   "責務": {"fit": "学習文から確率モデルの数を作る"},
    #   "処理": [
    #     "text の型を確かめ、空文字は ValueError にする",
    #     "次数 - 1 個（最低 1 個）の開始記号を先頭に付けた文字の列を作る",
    #     "1 段ずつ数と文脈ごとの合計・種類数を作り、保存する"
    #   ],
    #   "引数": {"text": "学習する文字列（str、1 文字以上）"},
    #   "戻り値": {"self": "自分自身（呼び出しを続けられるように返す）"},
    #   "エラー": {
    #     "TypeError": "text が str でない",
    #     "ValueError": "text が空文字"
    #   },
    #   "副作用": "以前の学習結果を捨てて、学習結果を作り直す",
    #   "補足": ["次数 1 のときも、開始記号を 1 つ付けて継続数を数える"]
    # }
    def fit(self, text):
        _check_text(text)
        if text == "":
            raise ValueError("text は 1 文字以上である必要があります")

        order = self._order
        # 次数 - 1 個の開始記号（次数 1 のときも継続数を数えるため 1 個）
        seq = [_BOS] * max(order - 1, 1) + list(text)

        counts = []
        totals = []
        types = []
        for k in range(1, order + 1):
            level = _level_counts(seq, k, order)
            total, kinds = _context_tables(level)
            counts.append(level)
            totals.append(total)
            types.append(kinds)

        self._counts = counts
        self._ctx_total = totals
        self._ctx_types = types
        self._vocab_size = len(set(text))
        self._fitted = True
        return self

    # {
    #   "責務": {"prob": "文脈のあとに文字が続く確率を求める"},
    #   "処理": [
    #     "fit 済みかと引数の型・長さを確かめる",
    #     "文脈の末尾（次数 - 1 文字）を取り、足りない分は開始記号で埋める",
    #     "未知の文字を含む 1 文字分の一様な値 1 / (異なり文字数 + 1) から始める",
    #     "低次数から高次数へ、文脈の合計が 0 の段は飛ばし、それ以外は絶対割引と低次数の値の混合で更新する"
    #   ],
    #   "引数": {
    #     "context": "直前の文字列（str、空文字可）。次数 - 1 より長ければ末尾だけを使う",
    #     "char": "確率を求める 1 文字（str、長さ 1）"
    #   },
    #   "戻り値": {"probability": "確率（0 より大きい float）"},
    #   "エラー": {
    #     "RuntimeError": "fit を呼んでいない",
    #     "TypeError": "context または char が str でない",
    #     "ValueError": "char の長さが 1 でない"
    #   },
    #   "補足": [
    #     "既知の文字と未知の文字 1 種類の確率の合計は、どの文脈でも 1 になる",
    #     "学習に無い文字でも、一様な値の分だけ 0 より大きい確率になる"
    #   ]
    # }
    def prob(self, context, char):
        if not self._fitted:
            raise RuntimeError("fit を先に呼んでください")
        if not isinstance(context, str):
            raise TypeError("context は str である必要があります")
        _check_char(char)

        n = self._order - 1
        # 文脈の末尾 n 文字を取り、足りない分は開始記号で埋める
        tail = list(context[-n:]) if (n > 0 and context) else []
        tokens = [_BOS] * (n - len(tail)) + tail

        # 最低次数の一様な値（未知の 1 種類を含めて |V| + 1 で割る）
        p = 1.0 / (self._vocab_size + 1)
        discount = self._discount
        for k in range(1, self._order + 1):
            # 長さ k - 1 の文脈（段 k の文脈）
            h = tuple(tokens[n - (k - 1):])
            total = self._ctx_total[k - 1].get(h, 0)
            # この文脈が学習に無ければ、低次数の値をそのまま使う
            if total == 0:
                continue
            count = self._counts[k - 1].get(h + (char,), 0)
            # 割り引いた分を、低次数の値に配る係数
            weight = discount * self._ctx_types[k - 1][h] / total
            p = max(count - discount, 0.0) / total + weight * p
        return float(p)


# {
#   "責務": {"perplexity": "モデルでテキストを読んだときの平均の複雑さを求める"},
#   "処理": [
#     "model の型、text の型と空文字を確かめる",
#     "各文字について、その直前の次数 - 1 文字を文脈として確率を求める",
#     "確率の対数の平均の負の値を指数に取って返す"
#   ],
#   "引数": {
#     "model": "学習済みの KneserNeyModel",
#     "text": "評価する文字列（str、1 文字以上）"
#   },
#   "戻り値": {"complexity": "平均の複雑さ（1 以上の float）"},
#   "エラー": {
#     "TypeError": "model が KneserNeyModel でない、または text が str でない",
#     "ValueError": "text が空文字",
#     "RuntimeError": "model が fit されていない"
#   },
#   "補足": ["確率が 0 にならないため、対数は必ず計算できる"]
# }
def perplexity(model, text):
    if not isinstance(model, KneserNeyModel):
        raise TypeError("model は KneserNeyModel である必要があります")
    _check_text(text)
    if text == "":
        raise ValueError("text は 1 文字以上である必要があります")

    n = model._order - 1
    log_sum = 0.0
    for i, char in enumerate(text):
        # 直前の次数 - 1 文字を文脈にする（先頭側は prob が開始記号で埋める）
        context = text[max(0, i - n):i]
        log_sum += math.log(model.prob(context, char))
    return float(math.exp(-log_sum / len(text)))
