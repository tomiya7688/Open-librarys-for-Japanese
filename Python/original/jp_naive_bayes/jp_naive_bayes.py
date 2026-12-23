"""文字 n-gram の多項ナイーブベイズで、ラベル付きの日本語の文章を分類する（標準ライブラリの math と collections のみ）。

形態素解析や辞書は使わず、隣接する n 文字をトークンにする。式は McCallum と Nigam（1998）の多項モデルと Laplace 平滑化を自前で書く。
"""

import math
from collections import Counter

# 既定の n-gram の長さ（隣接する 2 文字）
_DEFAULT_N = 2


# {
#   "責務": {"_ngrams": "文字列を隣接する n 文字の並び（n-gram）にする"},
#   "処理": [
#     "先頭から 1 文字ずつずらして n 文字の部分文字列を取り出す",
#     "n 文字に満たない文字列では空の list を返す"
#   ],
#   "引数": {
#     "text": "n-gram に分ける文字列（str を前提とする）",
#     "n": "n-gram の長さ（1 以上を前提とする）"
#   },
#   "戻り値": {"grams": "n-gram の list（出現順・重複あり）"},
#   "補足": ["型と範囲の検査は呼び出し元の公開メソッドで行う"]
# }
def _ngrams(text, n):
    # 窓の長さ n を 1 文字ずつずらして取り出す（長さ不足なら range が空になる）
    return [text[i:i + n] for i in range(len(text) - n + 1)]


# {
#   "責務": {"_check_n_alpha": "n と alpha の型と範囲を確かめる"},
#   "処理": [
#     "n と alpha が int か float（bool を除く）でなければ TypeError を送出する",
#     "n が 1 未満なら ValueError を送出する",
#     "alpha が有限で 0 より大きくなければ ValueError を送出する"
#   ],
#   "引数": {
#     "n": "n-gram の長さ",
#     "alpha": "Laplace 平滑化の加算値"
#   },
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "n または alpha が int / float でない",
#     "ValueError": "n が 1 未満、または alpha が 0 以下・有限でない"
#   },
#   "補足": ["n は整数でなければならないため、float の n も TypeError とする"]
# }
def _check_n_alpha(n, alpha) -> None:
    # bool は int の一種だが、設定値として意味がないため拒否する
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n は int である必要があります")
    if isinstance(alpha, bool) or not isinstance(alpha, (int, float)):
        raise TypeError("alpha は int か float である必要があります")
    # 1 文字未満の n-gram は意味を持たないため拒否する
    if n < 1:
        raise ValueError("n は 1 以上である必要があります")
    # NaN と無限大を含め、有限で正の値だけを認める
    if not math.isfinite(alpha) or alpha <= 0:
        raise ValueError("alpha は 0 より大きい有限の値である必要があります")


# {
#   "責務": {"_check_texts_labels": "学習用の texts と labels の型・長さを確かめる"},
#   "処理": [
#     "texts と labels がどちらも list でなければ TypeError を送出する",
#     "texts と labels の長さが違う、または空なら ValueError を送出する",
#     "texts の要素が str でない、または labels の要素が str でなければ TypeError を送出する"
#   ],
#   "引数": {
#     "texts": "学習用の文章の list",
#     "labels": "texts と同じ順の正解ラベルの list"
#   },
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "list でない、または要素の型が str でない",
#     "ValueError": "長さが違う、または空である"
#   },
#   "補足": ["ラベルは同点時の辞書順に使うため str に限る"]
# }
def _check_texts_labels(texts, labels) -> None:
    # tuple などの list 以外は受け付けない
    if not isinstance(texts, list) or not isinstance(labels, list):
        raise TypeError("texts と labels は list である必要があります")
    # 長さの違う組は対応が取れないため拒否する
    if len(texts) != len(labels):
        raise ValueError("texts と labels の長さは同じである必要があります")
    # 空の学習データからは確率を作れないため拒否する
    if len(texts) == 0:
        raise ValueError("学習データが空です")
    for text in texts:
        if not isinstance(text, str):
            raise TypeError("texts の要素は str である必要があります")
    for label in labels:
        if not isinstance(label, str):
            raise TypeError("labels の要素は str である必要があります")


# {
#   "責務": {"NaiveBayes": "文字 n-gram の多項ナイーブベイズで、学習と分類を行う"},
#   "フィールド": {
#     "_n": "n-gram の長さ",
#     "_alpha": "Laplace 平滑化の加算値",
#     "_fitted": "fit が完了しているかどうか",
#     "_labels": "学習データに現れたラベルの辞書順の list",
#     "_log_prior": "ラベルごとの対数事前確率",
#     "_counts": "ラベルごとの n-gram の出現数の Counter",
#     "_totals": "ラベルごとの n-gram の総数",
#     "_vocab": "学習データ全体の n-gram の集合（語彙）"
#   },
#   "処理": [
#     "コンストラクタで n と alpha を検査して保持する",
#     "fit で文書数とラベルごとの n-gram 数を数える",
#     "predict で対数確率を比べ、最も高いラベルを返す"
#   ],
#   "補足": [
#     "出典は McCallum と Nigam（1998）の多項モデル",
#     "外部の辞書や形態素解析は使わない"
#   ]
# }
class NaiveBayes:
    # {
    #   "責務": {"__init__": "n と alpha を検査し、未学習のモデルを作る"},
    #   "処理": ["n と alpha を検査する", "空の状態（未学習）を設定する"],
    #   "引数": {
    #     "n": "n-gram の長さ（既定 2）",
    #     "alpha": "Laplace 平滑化の加算値（既定 1.0）"
    #   },
    #   "戻り値": {"instance": "未学習の NaiveBayes"},
    #   "エラー": {
    #     "TypeError": "n または alpha の型が正しくない",
    #     "ValueError": "n が 1 未満、または alpha が 0 以下・有限でない"
    #   }
    # }
    def __init__(self, n=_DEFAULT_N, alpha=1.0):
        # 不正な設定値は学習の前に弾く
        _check_n_alpha(n, alpha)
        self._n = n
        self._alpha = alpha
        self._fitted = False
        self._labels = []
        self._log_prior = {}
        self._counts = {}
        self._totals = {}
        self._vocab = set()

    # {
    #   "責務": {"fit": "文章とラベルから、ラベルごとの n-gram の数を数える"},
    #   "処理": [
    #     "texts と labels を検査する",
    #     "以前の学習結果を捨てて、ラベルごとの文書数と n-gram 数を数える",
    #     "語彙と、ラベルごとの対数事前確率を作る"
    #   ],
    #   "引数": {
    #     "texts": "学習用の文章の list",
    #     "labels": "texts と同じ順の正解ラベルの list"
    #   },
    #   "戻り値": {"result": "None"},
    #   "副作用": {"モデルの状態": "学習結果で置き換える（再学習すると前の結果は残らない）"},
    #   "エラー": {
    #     "TypeError": "list でない、または要素の型が str でない",
    #     "ValueError": "texts と labels の長さが違う、または空である"
    #   },
    #   "補足": ["n-gram が 1 つも無い文章でも、そのラベルの文書数には数える"]
    # }
    def fit(self, texts, labels):
        # 検査に通らない入力では、既存の学習結果を変えない
        _check_texts_labels(texts, labels)
        # 再学習では前回の結果を完全に置き換える
        doc_counts = Counter(labels)
        counts = {label: Counter() for label in doc_counts}
        totals = {label: 0 for label in doc_counts}
        vocab = set()
        for text, label in zip(texts, labels):
            # 文章を n-gram に分け、ラベルごとの出現数と語彙に加える
            grams = _ngrams(text, self._n)
            counts[label].update(grams)
            totals[label] += len(grams)
            vocab.update(grams)
        # 文書数の比から対数事前確率を作る（ラベルの辞書順に並べる）
        n_docs = len(texts)
        self._labels = sorted(doc_counts)
        self._log_prior = {
            label: math.log(doc_counts[label] / n_docs) for label in self._labels
        }
        self._counts = counts
        self._totals = totals
        self._vocab = vocab
        self._fitted = True
        return None

    # {
    #   "責務": {"predict": "文章に対して、最も確率の高いラベルを返す"},
    #   "処理": [
    #     "学習済みかと text の型を検査する",
    #     "text を n-gram に分け、語彙にないものを除く",
    #     "ラベルごとに対数事前確率と対数尤度を足し合わせる",
    #     "最も高いスコアのラベルを返す（同点は辞書順で先のもの）"
    #   ],
    #   "引数": {"text": "分類する文章"},
    #   "戻り値": {"label": "最も確率の高いラベル（str）"},
    #   "エラー": {
    #     "ValueError": "学習していない",
    #     "TypeError": "text が str でない"
    #   },
    #   "補足": [
    #     "語彙にない n-gram は、どのラベルにも情報がないため無視する",
    #     "n-gram が 1 つも残らない文章は、事前確率だけで判断する"
    #   ]
    # }
    def predict(self, text):
        # 学習前の分類は意味を持たないため拒否する
        if not self._fitted:
            raise ValueError("先に fit で学習してください")
        if not isinstance(text, str):
            raise TypeError("text は str である必要があります")
        # 学習時に見ていない n-gram は除く
        grams = [g for g in _ngrams(text, self._n) if g in self._vocab]
        gram_counts = Counter(grams)
        vocab_size = len(self._vocab)
        best_label = None
        best_score = None
        # ラベルの辞書順に見て、同点なら先に来たものを残す（厳密な大小で更新する）
        for label in self._labels:
            score = self._log_prior[label]
            if gram_counts:
                # 分母は、ラベル内の総数に α×語彙数 を足したもの（Laplace 平滑化）
                denom = math.log(self._totals[label] + self._alpha * vocab_size)
                for gram, times in gram_counts.items():
                    # 語彙にあるが、このラベルで未出現の n-gram は α だけで数える
                    numer = self._counts[label].get(gram, 0) + self._alpha
                    score += times * (math.log(numer) - denom)
            if best_score is None or score > best_score:
                best_label = label
                best_score = score
        return best_label
