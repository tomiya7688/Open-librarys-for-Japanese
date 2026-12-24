# {
#   "責務": { "pmi と ppmi": "(語, 文脈語) の対の列から相互情報量（PMI）と正の相互情報量（PPMI）を計算する" },
#   "処理": [
#     "pairs を一度だけリストに変換して総数 N を求める",
#     "空入力なら ValueError を送出する",
#     "対ごとの出現数、語ごとの出現数、文脈語ごとの出現数を数える",
#     "出現が 0 の組は数えないので結果に含めない",
#     "各組について log(p(w,c) / (p(w) p(c))) を自然対数で求める"
#   ],
#   "引数": { "pairs": "(語, 文脈語) の tuple の反復可能なもの" },
#   "戻り値": { "result": "キーが (語, 文脈語)、値が float の dict" },
#   "エラー": { "ValueError": "pairs が空である" },
#   "補足": [
#     "p(w,c) = count(w,c) / N、p(w) = count(w) / N、p(c) = count(c) / N で計算する",
#     "count(w) は対の第1要素が w の数、count(c) は対の第2要素が c の数である",
#     "標準ライブラリ（math・collections）のみを使う"
#   ]
# }
import math
from collections import Counter


# {
#   "責務": { "_count_pairs": "(語, 文脈語) の対の列から総数と各出現数を数える" },
#   "処理": [
#     "pairs を tuple のリストに変換する",
#     "空なら ValueError を送出する",
#     "総数、対の出現数、語の出現数、文脈語の出現数を数える"
#   ],
#   "引数": { "pairs": "(語, 文脈語) の tuple の反復可能なもの" },
#   "戻り値": {
#     "total": "対の総数 N",
#     "pair_counts": "対ごとの出現数の Counter",
#     "word_counts": "語（第1要素）ごとの出現数の Counter",
#     "context_counts": "文脈語（第2要素）ごとの出現数の Counter"
#   },
#   "エラー": { "ValueError": "pairs が空である" },
#   "補足": ["反復可能な入力は一度しか読めないため、先にリストへ変換する"]
# }
def _count_pairs(pairs):
    # 反復可能な入力は一度しか読めないので、先にリストへ変換する
    pair_list = [tuple(pair) for pair in pairs]
    # 空入力は確率が定義できないため例外にする
    if not pair_list:
        raise ValueError("pairs が空です。少なくとも1つの (語, 文脈語) が必要です")

    # 総数 N は対の個数
    total = len(pair_list)
    # 対 (語, 文脈語) ごとの出現数
    pair_counts = Counter(pair_list)
    # 語（対の第1要素）ごとの出現数
    word_counts = Counter(word for word, _ in pair_list)
    # 文脈語（対の第2要素）ごとの出現数
    context_counts = Counter(context for _, context in pair_list)
    return total, pair_counts, word_counts, context_counts


def pmi(pairs):
    # {
    #   "責務": { "pmi": "(語, 文脈語) の対の列から相互情報量（負の値を含む）を計算する" },
    #   "処理": [
    #     "_count_pairs で総数と各出現数を求める",
    #     "出現した組ごとに確率を求める",
    #     "log(p(w,c) / (p(w) p(c))) を自然対数で計算する"
    #   ],
    #   "引数": { "pairs": "(語, 文脈語) の tuple の反復可能なもの" },
    #   "戻り値": { "result": "キーが (語, 文脈語)、値が PMI の float の dict。出現が 0 の組は含まない" },
    #   "エラー": { "ValueError": "pairs が空である" },
    #   "補足": ["同じ語同士の対（例: (a, a)）も通常の対として扱う"]
    # }
    total, pair_counts, word_counts, context_counts = _count_pairs(pairs)

    result = {}
    # 出現した組だけを順に計算する（出現が 0 の組は pair_counts に無い）
    for (word, context), joint in pair_counts.items():
        # p(w,c)
        p_joint = joint / total
        # p(w)
        p_word = word_counts[word] / total
        # p(c)
        p_context = context_counts[context] / total
        # 自然対数で相互情報量を求める
        result[(word, context)] = math.log(p_joint / (p_word * p_context))
    return result


def ppmi(pairs):
    # {
    #   "責務": { "ppmi": "(語, 文脈語) の対の列から正の相互情報量（0 以上）を計算する" },
    #   "処理": [
    #     "pmi で相互情報量を求める",
    #     "負の値を 0 に置き換える"
    #   ],
    #   "引数": { "pairs": "(語, 文脈語) の tuple の反復可能なもの" },
    #   "戻り値": { "result": "キーが (語, 文脈語)、値が 0 以上の float の dict。出現が 0 の組は含まない" },
    #   "エラー": { "ValueError": "pairs が空である" },
    #   "補足": ["PPMI は 0 未満を 0 にする一般的な定義（Church & Hanks, 1990 の相互情報量に基づく）"]
    # }
    # 相互情報量を求めてから負の値を 0 にする
    return {key: max(0.0, value) for key, value in pmi(pairs).items()}
