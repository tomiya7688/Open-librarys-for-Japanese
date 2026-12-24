# 文字 n-gram の言語モデル（加算平滑化）と perplexity の計算を実装するモジュール。
# 出典: Jelinek, Mercer, Bahl & Baker (1977) の perplexity の定義。
# 加算平滑化は Laplace の法則に基づく。
# 式と手順は出典の説明だけから自前で実装している。
import math
from collections import Counter

# 文頭の不足分を埋める記号（語彙の文字とは衝突しない None を使う）。
_文頭記号 = None


# {
#   "責務": { "PerplexityModel": "文字 n-gram モデルを学習し、テキストの perplexity を計算する" },
#   "フィールド": {
#     "_order": "n-gram の次数（1 以上の整数）",
#     "_alpha": "加算平滑化の係数（0.0 より大きい有限の数）",
#     "_counts": "文脈ごとの次の文字の出現回数。未学習のときは None",
#     "_totals": "文脈ごとの出現回数の合計。未学習のときは None",
#     "_vocab": "学習テキストに現れた文字の集合。未学習のときは None"
#   },
#   "処理": [
#     "order と alpha の型と範囲を検証する",
#     "fit で文字ごとの文脈と出現回数を数えて、モデルを丸ごと置き換える",
#     "perplexity で各文字の対数確率を足し、文字数で割って指数を取る"
#   ],
#   "補足": [
#     "文頭の文脈は文頭記号で埋める",
#     "語彙外の文字は、未出現の文字 1 つ分の確率 alpha / (合計 + alpha * V) を与える"
#   ]
# }
class PerplexityModel:
    # {
    #   "責務": { "__init__": "モデルの次数と平滑化係数を検証して保持する" },
    #   "処理": ["order を検証する", "alpha を検証する", "未学習の状態で保持する"],
    #   "引数": {
    #     "order": "n-gram の次数（1 以上の int）",
    #     "alpha": "加算平滑化の係数（0.0 より大きい有限の int または float）"
    #   },
    #   "戻り値": {},
    #   "副作用": { "self": "次数・係数・学習状態を設定する" },
    #   "エラー": {
    #     "TypeError": "order が int でない、または alpha が int/float でない（bool は除く）",
    #     "ValueError": "order が 1 未満、または alpha が 0.0 以下・有限でない"
    #   }
    # }
    def __init__(self, order=2, alpha=1.0):
        # 次数は整数で、bool は int の一種だが数値として扱わないので除外する
        if isinstance(order, bool) or not isinstance(order, int):
            raise TypeError("order は int で指定してください")
        if order < 1:
            raise ValueError("order は 1 以上で指定してください")
        # 係数は int か float で、bool は除外する
        if isinstance(alpha, bool) or not isinstance(alpha, (int, float)):
            raise TypeError("alpha は int か float で指定してください")
        # NaN や無限大を弾くため、有限かどうかも確かめる
        if not math.isfinite(alpha) or alpha <= 0:
            raise ValueError("alpha は 0.0 より大きい有限の数で指定してください")
        self._order = order
        self._alpha = alpha
        # 学習前は未学習を表すため None にしておく
        self._counts = None
        self._totals = None
        self._vocab = None

    # {
    #   "責務": { "_context_at": "text の i 文字目を予測するための文脈を返す" },
    #   "処理": [
    #     "直前の order - 1 文字を取り出す",
    #     "足りない分を文頭記号で埋める",
    #     "タプルにして返す"
    #   ],
    #   "引数": {
    #     "text": "文脈を取り出す対象の文字列",
    #     "i": "予測したい文字の位置（0 始まり）"
    #   },
    #   "戻り値": { "context": "長さ order - 1 のタプル。order が 1 のときは空のタプル" },
    #   "副作用": {},
    #   "エラー": {},
    #   "補足": ["fit と perplexity の両方で同じ文脈の作り方を使う"]
    # }
    def _context_at(self, text, i):
        # 必要な文脈の長さ（order が 1 のときは 0）
        k = self._order - 1
        # 直前の k 文字（先頭側は文字列の端で切れる）
        prefix = text[max(0, i - k):i]
        # 文頭側の不足分を文頭記号で埋める
        padding = (_文頭記号,) * (k - len(prefix))
        return padding + tuple(prefix)

    # {
    #   "責務": { "fit": "テキストで文字 n-gram の出現回数を数え、モデルを置き換える" },
    #   "処理": [
    #     "text の型と空でないことを検証する",
    #     "各位置の文脈と文字の組を数える",
    #     "文脈ごとの合計と語彙を求める",
    #     "求めた結果で既存の学習状態を丸ごと置き換える"
    #   ],
    #   "引数": { "text": "学習に使う文字列" },
    #   "戻り値": {},
    #   "副作用": { "self": "学習済みの出現回数・合計・語彙を置き換える。失敗時は変更しない" },
    #   "エラー": {
    #     "TypeError": "text が str でない",
    #     "ValueError": "text が空文字列"
    #   },
    #   "補足": ["呼ぶたびに前の学習内容は捨てられる"]
    # }
    def fit(self, text):
        if not isinstance(text, str):
            raise TypeError("text は str で指定してください")
        if text == "":
            raise ValueError("学習する text は空にできません")

        # 文脈ごとに、次に来た文字の出現回数を数える
        counts = {}
        for i, ch in enumerate(text):
            context = self._context_at(text, i)
            # 文脈の初回なら空の Counter を作る
            if context not in counts:
                counts[context] = Counter()
            counts[context][ch] += 1

        # 文脈ごとの出現回数の合計を求める
        totals = {context: sum(counter.values()) for context, counter in counts.items()}
        # 学習に使った文字の集合（語彙）
        vocab = frozenset(text)

        # 全部求まってから置き換えるので、途中で失敗しても前の状態は残る
        self._counts = counts
        self._totals = totals
        self._vocab = vocab

    # {
    #   "責務": { "perplexity": "学習済みモデルで評価文の perplexity を計算する" },
    #   "処理": [
    #     "text の型と空でないことを検証する",
    #     "学習済みであることを確かめる",
    #     "各位置の文字の確率を求め、対数を足す",
    #     "平均の負の対数を指数に戻して返す"
    #   ],
    #   "引数": { "text": "評価する文字列" },
    #   "戻り値": { "perplexity": "小さいほど当てはまりが良いことを示す正の float" },
    #   "副作用": {},
    #   "エラー": {
    #     "TypeError": "text が str でない",
    #     "ValueError": "未学習、または text が空文字列"
    #   },
    #   "補足": [
    #     "学習語彙にある文字は (出現回数 + alpha) / (合計 + alpha * V) を使う",
    #     "語彙外の文字は alpha / (合計 + alpha * V) を使う。V は学習語彙の文字数"
    #   ]
    # }
    def perplexity(self, text):
        if not isinstance(text, str):
            raise TypeError("text は str で指定してください")
        if self._counts is None:
            raise ValueError("先に fit で学習してください")
        if text == "":
            raise ValueError("評価する text は空にできません")

        # 語彙の大きさ（加算平滑化の分母に使う）
        v = len(self._vocab)
        alpha = self._alpha
        # 各文字の対数確率の合計
        log_sum = 0.0
        for i, ch in enumerate(text):
            context = self._context_at(text, i)
            # 未出現の文脈は出現回数 0 として扱う
            total = self._totals.get(context, 0)
            denominator = total + alpha * v
            if ch in self._vocab:
                # 学習語彙の文字は、その文脈での出現回数に平滑化を足す
                count = self._counts[context].get(ch, 0) if context in self._counts else 0
                probability = (count + alpha) / denominator
            else:
                # 語彙外の文字は、未出現の文字 1 つ分の確率を与える
                probability = alpha / denominator
            log_sum += math.log(probability)

        # 平均の負の対数尤度を指数に戻すと perplexity になる
        return math.exp(-log_sum / len(text))
