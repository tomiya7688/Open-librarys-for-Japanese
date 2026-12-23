"""文字単位の補間 Kneser-Ney 平滑化による n-gram 言語モデル（標準ライブラリの math と collections のみ）。

文頭は "<s>"、文末は "</s>" の記号で表し、文の困惑度（perplexity）を文字単位で計算する。
式は Kneser と Ney（1995）、Chen と Goodman（1998）の説明から自前で書いた。
"""

import math
from collections import Counter

# 文頭を表す特殊記号（1 文字の文字とは衝突しない多文字の記号）
_BOS = "<s>"
# 文末を表す特殊記号
_EOS = "</s>"


# {
#   "責務": {"_check_order_discount": "order と discount の型と範囲を確かめる"},
#   "処理": [
#     "order が int（bool を除く）でなければ TypeError を送出する",
#     "order が 1 未満なら ValueError を送出する",
#     "discount が int か float（bool を除く）でなければ TypeError を送出する",
#     "discount が有限で 0 以上 1 以下でなければ ValueError を送出する"
#   ],
#   "引数": {
#     "order": "n-gram の長さ（1 以上）",
#     "discount": "割引の大きさ（0 以上 1 以下）"
#   },
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "order または discount が数値でない（bool を含む）",
#     "ValueError": "order が 1 未満、または discount が 0 から 1 の範囲外・NaN・無限大"
#   },
#   "補足": ["NaN は比較が偽になるため、有限かどうかを明示的に確かめる"]
# }
def _check_order_discount(order, discount) -> None:
    # bool は int の部分類だが、フラグを数値として渡した誤りを防ぐため拒否する
    if isinstance(order, bool) or not isinstance(order, int):
        raise TypeError("order は int である必要があります")
    if order < 1:
        raise ValueError("order は 1 以上である必要があります")
    if isinstance(discount, bool) or not isinstance(discount, (int, float)):
        raise TypeError("discount は int または float である必要があります")
    # discount は有限で 0 以上 1 以下（NaN や無限大は確率が壊れるため拒否する）
    if not (math.isfinite(discount) and 0.0 <= discount <= 1.0):
        raise ValueError("discount は 0.0 以上 1.0 以下である必要があります")


# {
#   "責務": {"_check_sentences": "学習用の文の列が str の列であることを確かめる"},
#   "処理": [
#     "str 1 つだけが渡された場合は TypeError を送出する（1 文字ずつ誤って読まないため）",
#     "列でない場合は TypeError を送出する",
#     "要素に str でないものがあれば TypeError を送出する",
#     "列が空なら ValueError を送出する"
#   ],
#   "引数": {"sentences": "検査する文の列（反復できるオブジェクト）"},
#   "戻り値": {"result": "検査済みの文の list"},
#   "エラー": {
#     "TypeError": "str 単体、反復できない、または要素に str でないものがある",
#     "ValueError": "文が 1 つも無い"
#   },
#   "補足": ["空文字の文は有効な入力として扱う（文末の記号だけになる）"]
# }
def _check_sentences(sentences) -> list:
    # str は反復できるため、1 文を渡した誤りとして先に拒否する
    if isinstance(sentences, str):
        raise TypeError("sentences は str の列である必要があります")
    try:
        sentence_list = list(sentences)
    except TypeError as error:
        raise TypeError("sentences は反復できる必要があります") from error
    # 1 つでも str 以外が混ざっていれば拒否する
    for sentence in sentence_list:
        if not isinstance(sentence, str):
            raise TypeError("sentences の要素は str である必要があります")
    # 学習データが空では確率を作れないので拒否する
    if not sentence_list:
        raise ValueError("学習データの文が 1 つも無いため、学習できません")
    return sentence_list


# {
#   "責務": {"_padded": "1 文を、文頭と文末の記号を付けた文字の list にする"},
#   "処理": [
#     "先頭に order - 1 個の文頭記号を付ける",
#     "文字を 1 文字ずつ並べる",
#     "末尾に文末記号を 1 個付ける"
#   ],
#   "引数": {
#     "sentence": "対象の文（str）",
#     "order": "n-gram の長さ（1 以上）"
#   },
#   "戻り値": {"tokens": "記号を含む文字の list"},
#   "補足": ["1 文字ずつ list() で分けるため、文字の中の記号と文頭・文末の記号は衝突しない"]
# }
def _padded(sentence, order):
    # 文頭記号は文脈を満たすために必要な個数だけ付ける（order 1 なら付かない）
    return [_BOS] * (order - 1) + list(sentence) + [_EOS]


# {
#   "責務": {"CharLM": "文字単位の補間 Kneser-Ney 平滑化 n-gram モデルを学習し、文の困惑度を計算する"},
#   "フィールド": {
#     "_order": "n-gram の長さ（既定 3）",
#     "_discount": "割引の大きさ（既定 0.75）",
#     "_counts": "次数ごとの {(文脈, 文字): 数} の辞書（添字は次数、1 から order まで）",
#     "_totals": "次数ごとの {文脈: 数の合計} の辞書",
#     "_types": "次数ごとの {文脈: 異なる後続文字の数} の辞書",
#     "_vocab_size": "語彙サイズ（学習データの文字と文末記号の種類数）",
#     "_fitted": "fit が完了していれば True"
#   },
#   "処理": [
#     "コンストラクタで order と discount を検査して保持する",
#     "fit で最上位の n-gram の数と、下位次数の継続数を数える",
#     "perplexity で文字ごとの確率を補間して対数の平均から困惑度を求める"
#   ],
#   "補足": [
#     "最上位次数は出現回数をそのまま使い、下位次数は左に続く異なる文字の数（継続数）を使う",
#     "学習していない文字は、語彙サイズの一様分布と補間して扱う"
#   ]
# }
class CharLM:
    # 文字単位の補間 Kneser-Ney 平滑化モデル
    # {
    #   "責務": {"__init__": "モデルの次数と割引を検査して保持し、未学習の状態を作る"},
    #   "処理": ["order と discount を検査する", "各フィールドを初期化する"],
    #   "引数": {
    #     "order": "n-gram の長さ（1 以上の int、既定 3）",
    #     "discount": "割引の大きさ（0 以上 1 以下、既定 0.75）"
    #   },
    #   "戻り値": {"result": "なし（インスタンスを作る）"},
    #   "エラー": {
    #     "TypeError": "order または discount が数値でない（bool を含む）",
    #     "ValueError": "order が 1 未満、または discount が範囲外"
    #   }
    # }
    def __init__(self, order=3, discount=0.75):
        # 引数の型と範囲を先に確かめる
        _check_order_discount(order, discount)
        self._order = order
        self._discount = float(discount)
        # 次数ごとの数の辞書（添字 0 は使わない）
        self._counts = [dict() for _ in range(order + 1)]
        self._totals = [dict() for _ in range(order + 1)]
        self._types = [dict() for _ in range(order + 1)]
        self._vocab_size = 0
        self._fitted = False

    # {
    #   "責務": {"fit": "文の列から n-gram の数を数え、モデルを学習する"},
    #   "処理": [
    #     "sentences を検査する",
    #     "各文に文頭と文末の記号を付け、長さ order の窓を数える",
    #     "長さ 2 から order - 1 までの異なる n-gram を集める",
    #     "最上位次数は出現回数、下位次数は継続数を数える",
    #     "文脈ごとの合計・後続の種類数・語彙サイズを求める",
    #     "完成した後で、フィールドを置き換える"
    #   ],
    #   "引数": {"sentences": "学習する文の列（str を要素とする反復可能なもの）"},
    #   "戻り値": {"result": "なし"},
    #   "副作用": {"フィールド": "呼ぶたびに学習結果を置き換える（前の学習結果は残らない）"},
    #   "エラー": {
    #     "TypeError": "sentences が str 単体、反復できない、または要素が str でない",
    #     "ValueError": "文が 1 つも無い"
    #   },
    #   "補足": ["検査に失敗した場合は、前の学習結果を変えない"]
    # }
    def fit(self, sentences) -> None:
        # 文の列を検査する（失敗すれば既存の状態は変わらない）
        sentence_list = _check_sentences(sentences)
        order = self._order

        # 長さ order の窓の出現回数（窓の末尾の文字が予測の対象）
        raw = Counter()
        # 長さ 2 から order - 1 までの、異なる n-gram の集合
        distinct = {n: set() for n in range(2, order)}
        for sentence in sentence_list:
            seq = _padded(sentence, order)
            # 文頭記号だけの窓は予測しないので、予測位置は order - 1 から始める
            for j in range(order - 1, len(seq)):
                for n in range(2, order):
                    distinct[n].add(tuple(seq[j - n + 1:j + 1]))
                raw[tuple(seq[j - order + 1:j + 1])] += 1

        # 次数ごとの数を作る。最上位は出現回数そのもの
        counts = [dict() for _ in range(order + 1)]
        counts[order] = {(gram[:-1], gram[-1]): c for gram, c in raw.items()}
        # 下位次数は、左に続く異なる文字の数（継続数）を使う
        for k in range(1, order):
            n = k + 1
            grams = raw.keys() if n == order else distinct[n]
            level = Counter()
            for gram in grams:
                # 文脈は長さ k - 1、後続は最後の文字、左の文字は数えない
                level[(gram[1:-1], gram[-1])] += 1
            counts[k] = dict(level)

        # 文脈ごとの合計と、後続の種類数を求める
        totals = [dict() for _ in range(order + 1)]
        types = [dict() for _ in range(order + 1)]
        for k in range(1, order + 1):
            for (context, _word), c in counts[k].items():
                totals[k][context] = totals[k].get(context, 0) + c
                types[k][context] = types[k].get(context, 0) + 1

        # 語彙は学習データに現れた文字と文末記号（文頭記号は予測しない）
        vocab = {word for (_context, word) in counts[1]}
        vocab.add(_EOS)

        # 検査と計算が終わってから、まとめて状態を置き換える
        self._counts = counts
        self._totals = totals
        self._types = types
        self._vocab_size = len(vocab)
        self._fitted = True

    # {
    #   "責務": {"perplexity": "文の困惑度（文字単位、文頭と文末の記号を含む）を計算する"},
    #   "処理": [
    #     "学習済みかを確かめ、sentence が str かを検査する",
    #     "文頭と文末の記号を付けた列を作る",
    #     "各予測位置で、直前の order - 1 個を文脈として確率を求める",
    #     "確率の対数の平均を取り、負の符号を付けて指数をとる"
    #   ],
    #   "引数": {"sentence": "困惑度を計算する文（str）。空文字も有効"},
    #   "戻り値": {"perplexity": "困惑度（正の float。小さいほど良い）"},
    #   "エラー": {
    #     "TypeError": "sentence が str でない",
    #     "ValueError": "学習前に呼ばれた"
    #   },
    #   "補足": ["予測した記号の数は、文の文字数に文末記号の 1 を足した数になる"]
    # }
    def perplexity(self, sentence) -> float:
        # 型の検査（bool や None も str ではないので拒否される）
        if not isinstance(sentence, str):
            raise TypeError("sentence は str である必要があります")
        if not self._fitted:
            raise ValueError("学習（fit）の前に perplexity は呼べません")

        order = self._order
        seq = _padded(sentence, order)
        # 対数確率の合計と、予測した記号の数
        log_sum = 0.0
        predicted = 0
        for j in range(order - 1, len(seq)):
            # 直前の order - 1 個の記号を文脈にする
            context = tuple(seq[j - order + 1:j])
            p = self._prob(context, seq[j])
            log_sum += math.log(p)
            predicted += 1
        # 文末記号があるので predicted は 1 以上
        return math.exp(-log_sum / predicted)

    # {
    #   "責務": {"_prob": "文脈の後に記号が来る確率を、下位次数との補間で求める"},
    #   "処理": [
    #     "次数 1 の基準として 1 / 語彙サイズ の一様分布から始める",
    #     "次数 1 から order へ、文脈の長さを増やしながら補間を重ねる",
    #     "文脈が未観測の次数は、下位次数の確率をそのまま使う",
    #     "観測済みなら、割引後の出現割合と下位の確率を足し合わせる"
    #   ],
    #   "引数": {
    #     "context": "直前の order - 1 個の記号の tuple",
    #     "word": "確率を求める記号（文字または文末記号）"
    #   },
    #   "戻り値": {"p": "確率（0 より大きい float）"},
    #   "補足": [
    #     "語彙上の確率の総和は、どの文脈でも 1 になる",
    #     "学習していない文字は、一様分布の項により正の確率を持つ"
    #   ]
    # }
    def _prob(self, context, word) -> float:
        order = self._order
        d = self._discount
        # 次数 1 の基準は一様分布（語彙サイズで割る）
        p = 1.0 / self._vocab_size
        for k in range(1, order + 1):
            # 次数 k の文脈は、直前の k - 1 個（k が 1 なら空の tuple）
            ctx = context[order - k:]
            total = self._totals[k].get(ctx, 0)
            # 文脈が未観測なら、下位次数の確率をそのまま使う
            if total == 0:
                continue
            c = self._counts[k].get((ctx, word), 0)
            n_types = self._types[k][ctx]
            # 割引後の出現割合 + 割引で浮いた分を下位の確率で配る
            p = max(c - d, 0.0) / total + d * n_types / total * p
        return p


# このモジュールから公開する名前（import * で出すもの）
__all__ = ["CharLM"]
