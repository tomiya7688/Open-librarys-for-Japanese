"""文字 n-gram を節点にした TextRank で、重要な語句を順位づける（外部ライブラリは使わず、標準の機能だけで動く）。

形態素解析や辞書は使わず、文字の並び（n-gram）を節点にする。式は Mihalcea と Tarau（2004）の TextRank を自前で書く。
"""

# 既定の n-gram の長さ（隣接する 2 文字）
_DEFAULT_N = 2


# {
#   "責務": {"_check_text": "text が str であることを確かめる"},
#   "処理": ["str でなければ TypeError を送出する"],
#   "引数": {"text": "検査する入力文字列"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["bool は str ではないため、ここでも弾かれる"]
# }
def _check_text(text) -> None:
    # str 以外（None や bytes を含む）は受け付けない
    if not isinstance(text, str):
        raise TypeError("text は str である必要があります")


# {
#   "責務": {"_check_graph_params": "n-gram の長さと窓の幅が有効な値かを確かめる"},
#   "処理": [
#     "n が 1 未満なら ValueError を送出する",
#     "window が 1 未満なら ValueError を送出する"
#   ],
#   "引数": {
#     "n": "n-gram の長さ",
#     "window": "共起を数える窓の幅（連続する n-gram の個数）"
#   },
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "ValueError": "n または window が 1 未満"
#   },
#   "補足": ["n は設計書の規則に無いが、0 以下では節点が作れないため同じ扱いにする"]
# }
def _check_graph_params(n, window) -> None:
    # 長さ 0 以下の n-gram は作れないため弾く
    if n < 1:
        raise ValueError("n は 1 以上である必要があります")
    # 窓の幅が 1 未満では共起の辺が作れないため弾く
    if window < 1:
        raise ValueError("window は 1 以上である必要があります")


# {
#   "責務": {"_check_iteration_params": "damping と iterations が有効な値かを確かめる"},
#   "処理": [
#     "damping が 0 以上 1 以下の外なら ValueError を送出する",
#     "iterations が 1 未満なら ValueError を送出する"
#   ],
#   "引数": {
#     "damping": "減衰係数（0 以上 1 以下）",
#     "iterations": "反復の回数（1 以上）"
#   },
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "ValueError": "damping が 0〜1 の外、または iterations が 1 未満"
#   },
#   "補足": ["値の型は検査せず、比較できない値は Python の TypeError に任せる"]
# }
def _check_iteration_params(damping, iterations) -> None:
    # 減衰係数は 0〜1 の範囲に限る
    if not 0 <= damping <= 1:
        raise ValueError("damping は 0 以上 1 以下である必要があります")
    # 反復回数は 1 回以上が必要
    if iterations < 1:
        raise ValueError("iterations は 1 以上である必要があります")


# {
#   "責務": {"_ngrams": "文字列を連続する n 文字の並び（n-gram）にする"},
#   "処理": [
#     "先頭から 1 文字ずつずらして n 文字の部分文字列を取り出す",
#     "n 文字に満たない文字列では空の list を返す"
#   ],
#   "引数": {
#     "text": "n-gram に分ける文字列",
#     "n": "n-gram の長さ（1 以上を前提とする）"
#   },
#   "戻り値": {"grams": "n-gram の list（出現順・重複あり）"},
#   "補足": ["空白や記号も文字として数える（除去はしない）", "検査は呼び出し元の公開関数で行う"]
# }
def _ngrams(text, n):
    # 長さ n の窓を 1 文字ずつずらして取り出す（文字列が短ければ range が空になる）
    return [text[i:i + n] for i in range(len(text) - n + 1)]


# {
#   "責務": {"_build_graph": "n-gram の列から、窓の中の共起で結ばれた無向グラフを作る"},
#   "処理": [
#     "連続する window 個の n-gram を窓とし、窓の中のすべての組を取り出す",
#     "同じ n-gram どうしの組（自己ループ）は辺にしない",
#     "辺は両端の節点に入れ、隣接先を辞書順の list にする"
#   ],
#   "引数": {
#     "grams": "出現順の n-gram の list（重複あり）",
#     "window": "共起を数える窓の幅"
#   },
#   "戻り値": {"adjacency": "節点の n-gram から、隣接する n-gram の辞書順 list への dict"},
#   "補足": [
#     "隣接先を辞書順にするのは、浮動小数点の加算順を毎回同じにして再現性を保つため",
#     "同じ組が複数の窓に現れても、集合にして 1 本の辺とする"
#   ]
# }
def _build_graph(grams, window):
    # 節点は出現した n-gram の集合（重複は 1 つにまとめる）
    neighbor_sets = {g: set() for g in grams}
    # 各窓の開始位置から、窓の中の全ペアに辺を張る
    for start in range(len(grams)):
        # 窓の中の n-gram（末尾側は文字列の端で短くなる）
        window_grams = grams[start:start + window]
        for i in range(len(window_grams)):
            for j in range(i + 1, len(window_grams)):
                a = window_grams[i]
                b = window_grams[j]
                # 同じ n-gram どうしは辺にしない
                if a == b:
                    continue
                neighbor_sets[a].add(b)
                neighbor_sets[b].add(a)
    # 隣接先を辞書順の list にして返す（加算の順序を固定する）
    return {g: sorted(nbrs) for g, nbrs in neighbor_sets.items()}


# {
#   "責務": {"_run_textrank": "節点のスコアを固定回数の反復で計算する"},
#   "処理": [
#     "全節点のスコアを 1.0 で初期化する",
#     "各節点について、(1 - damping) + damping × Σ（隣接節点のスコア ÷ 隣接節点の次数）を求める",
#     "上の更新を iterations 回繰り返し、収束判定は行わない"
#   ],
#   "引数": {
#     "adjacency": "節点から隣接節点の辞書順 list への dict（各隣接節点の次数は 1 以上）",
#     "damping": "減衰係数（0 以上 1 以下）",
#     "iterations": "反復の回数（1 以上）"
#   },
#   "戻り値": {"scores": "節点の n-gram から TextRank のスコアへの dict"},
#   "補足": [
#     "無向グラフなので、隣接節点の次数は必ず 1 以上になり 0 除算は起きない",
#     "孤立した節点は (1 - damping) に収束する"
#   ]
# }
def _run_textrank(adjacency, damping, iterations):
    # 初期値は全節点 1.0
    scores = {g: 1.0 for g in adjacency}
    # 固定回数だけ、前の反復の値から次の値を作る
    for _ in range(iterations):
        new_scores = {}
        for g, nbrs in adjacency.items():
            # 隣接節点からの寄与（隣接節点のスコアを、その次数で割って足す）
            total = 0.0
            for h in nbrs:
                total += scores[h] / len(adjacency[h])
            new_scores[g] = (1.0 - damping) + damping * total
        scores = new_scores
    return scores


# {
#   "責務": {"rank_ngrams": "文字 n-gram の TextRank スコアを高い順に並べて返す"},
#   "処理": [
#     "引数の型と範囲を検査する",
#     "text から n-gram の列を作る",
#     "n-gram が無ければ空の list を返す",
#     "窓の中の共起から無向グラフを作り、固定回数の TextRank で各節点のスコアを求める",
#     "スコアの高い順に並べ、同点は n-gram の辞書順にする"
#   ],
#   "引数": {
#     "text": "順位づける対象の文字列（str）",
#     "n": "n-gram の長さ（既定は 2）",
#     "window": "共起を数える窓の幅（既定は 3）",
#     "damping": "減衰係数（既定は 0.85）",
#     "iterations": "反復の回数（既定は 50）"
#   },
#   "戻り値": {
#     "ranking": "(n-gram, スコア) の list。スコアの高い順、同点は n-gram の辞書順"
#   },
#   "エラー": {
#     "TypeError": "text が str でない",
#     "ValueError": "n または window が 1 未満、damping が 0〜1 の外、または iterations が 1 未満"
#   },
#   "補足": [
#     "空の入力（n 文字に満たないものを含む）は空の list を返す",
#     "収束判定は行わず、反復回数で打ち切る"
#   ]
# }
def rank_ngrams(text, n=_DEFAULT_N, window=3, damping=0.85, iterations=50):
    # 引数の型と範囲を先に検査する（空の入力でも範囲外なら ValueError にする）
    _check_text(text)
    _check_graph_params(n, window)
    _check_iteration_params(damping, iterations)
    # 文字列から n-gram の列を作る
    grams = _ngrams(text, n)
    # n-gram が無ければ、グラフも作らず空の結果を返す
    if not grams:
        return []
    # 窓の中の共起から無向グラフを作る
    adjacency = _build_graph(grams, window)
    # 固定回数の TextRank でスコアを求める
    scores = _run_textrank(adjacency, damping, iterations)
    # スコアの高い順、同点は n-gram の辞書順に並べる（再現可能な順位にする）
    return sorted(scores.items(), key=lambda item: (-item[1], item[0]))


# {
#   "責務": {"top_keywords": "TextRank の上位 k 件の n-gram を返す"},
#   "処理": [
#     "引数の型と範囲を検査する（k が 0 未満なら ValueError）",
#     "rank_ngrams で順位づけする",
#     "先頭 k 件の n-gram だけを順に取り出す"
#   ],
#   "引数": {
#     "text": "キーワードを抜き出す対象の文字列（str）",
#     "k": "返す件数（既定は 5）",
#     "n": "n-gram の長さ（既定は 2）",
#     "window": "共起を数える窓の幅（既定は 3）"
#   },
#   "戻り値": {
#     "keywords": "スコアの高い順の n-gram の list（最大 k 件）"
#   },
#   "エラー": {
#     "TypeError": "text が str でない",
#     "ValueError": "k が 0 未満、または n・window が 1 未満"
#   },
#   "補足": [
#     "k が候補数より大きければ、候補の数だけ返す",
#     "damping と iterations は rank_ngrams の既定値を使う"
#   ]
# }
def top_keywords(text, k=5, n=_DEFAULT_N, window=3):
    # 件数が負だと後ろからの切り出しになるため、0 未満は弾く（設計書に無い条件を補う）
    if k < 0:
        raise ValueError("k は 0 以上である必要があります")
    # 順位づけの結果から、先頭 k 件の n-gram だけを取り出す
    ranking = rank_ngrams(text, n=n, window=window)
    return [gram for gram, _score in ranking[:k]]
