"""文字 n-gram の TF-IDF ベクトルを、Lloyd 法の k-means で k 個のまとまりに分ける（標準ライブラリの math・random・collections のみ）。

形態素解析は使わず、隣接する n 文字をトークンにする。初期値は k-means++ の確率的な選び方で、乱数は seed から作るため、同じ seed なら同じ結果になる。
"""

import math
import random
from collections import Counter


# {
#   "責務": {"_check_int": "値が int（bool を除く）で、下限以上であることを確かめる"},
#   "処理": [
#     "bool または int 以外なら TypeError を送出する",
#     "minimum が None でなく、値が minimum より小さければ ValueError を送出する"
#   ],
#   "引数": {
#     "name": "エラー文に出す引数名",
#     "value": "検査する値",
#     "minimum": "許す最小値（None なら下限を調べない）"
#   },
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "int でない、または bool である",
#     "ValueError": "minimum より小さい"
#   },
#   "補足": ["bool は int の部分類だが、フラグを数値として渡した誤りを防ぐため拒否する"]
# }
def _check_int(name, value, minimum=None) -> None:
    # bool と int 以外（float や str を含む）は受け付けない
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は int である必要があります")
    # 下限が指定されていれば、それより小さい値を拒否する
    if minimum is not None and value < minimum:
        raise ValueError(f"{name} は {minimum} 以上である必要があります")


# {
#   "責務": {"_check_documents": "documents が str の list であることを確かめる"},
#   "処理": [
#     "documents が list でなければ TypeError を送出する",
#     "要素に str でないものがあれば TypeError を送出する"
#   ],
#   "引数": {"documents": "検査する文書の list"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "list でない、または要素に str でないものがある"},
#   "補足": ["空の list は有効な入力として扱う（後段の k の検査で弾かれる）"]
# }
def _check_documents(documents) -> None:
    # tuple などの list 以外は受け付けない
    if not isinstance(documents, list):
        raise TypeError("documents は list である必要があります")
    # 1 つでも str 以外が混ざっていれば拒否する
    for document in documents:
        if not isinstance(document, str):
            raise TypeError("documents の要素は str である必要があります")


# {
#   "責務": {"_check_k": "クラスタ数 k が 1 以上で、文書数以下であることを確かめる"},
#   "処理": [
#     "k が int（bool を除く）でなければ TypeError を送出する",
#     "k が 1 未満、または文書数より大きければ ValueError を送出する"
#   ],
#   "引数": {
#     "k": "クラスタ数",
#     "n_docs": "文書の総数"
#   },
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "k が int でない、または bool である",
#     "ValueError": "k が 1 未満、または文書数より大きい"
#   },
#   "補足": ["文書が 0 件のときは、どの k も文書数より大きいため ValueError になる"]
# }
def _check_k(k, n_docs) -> None:
    _check_int("k", k, 1)
    # 空のクラスタを作らないために、文書数以下に限る
    if k > n_docs:
        raise ValueError("k は文書数以下である必要があります")


# {
#   "責務": {"_ngrams": "文字列を隣接する n 文字の並び（n-gram）にする"},
#   "処理": [
#     "先頭から 1 文字ずつずらして n 文字の部分文字列を取り出す",
#     "文字列が n 文字より短ければ空の list を返す"
#   ],
#   "引数": {
#     "text": "n-gram に分ける文字列（str を前提とする）",
#     "n": "n-gram の長さ（1 以上の int を前提とする）"
#   },
#   "戻り値": {"grams": "n-gram の list（出現順・重複あり）"},
#   "補足": ["型と範囲の検査は呼び出し元の公開関数で行う"]
# }
def _ngrams(text, n):
    # 長さ n の窓を 1 文字ずつずらして取り出す（長さが足りなければ range が空になる）
    return [text[i:i + n] for i in range(len(text) - n + 1)]


# {
#   "責務": {"_build_vectors": "文書を文字 n-gram の TF-IDF ベクトル（L2 正規化済み）にする"},
#   "処理": [
#     "各文書の n-gram を取り出し、文書頻度（df）を数える",
#     "df の列から語彙を作り、語の順序を昇順に固定する",
#     "IDF を ln((1 + N) / (1 + df)) + 1 で計算する",
#     "TF を文書内の n-gram 出現数 ÷ 文書内の n-gram 総数で計算する",
#     "TF と IDF の積を語彙の位置に置き、L2 ノルムで割る（ノルムが 0 なら零ベクトルのまま）"
#   ],
#   "引数": {
#     "documents": "ベクトルにする文書の list（str を前提とする）",
#     "n": "n-gram の長さ"
#   },
#   "戻り値": {"vectors": "文書ごとの list[float]（語彙の長さに揃える）"},
#   "補足": [
#     "語彙の位置は昇順で固定するため、同じ入力なら同じベクトルになる",
#     "n 文字より短い文書は、すべての成分が 0.0 の零ベクトルになる",
#     "語彙を密な list で持つため、語彙が大きい入力では時間と記憶を多く使う"
#   ]
# }
def _build_vectors(documents, n):
    # 各文書の n-gram の列
    grams_per_doc = [_ngrams(document, n) for document in documents]
    n_docs = len(documents)

    # 文書頻度（その語を含む文書の数）を数える
    df = Counter()
    for grams in grams_per_doc:
        df.update(set(grams))

    # 語彙を昇順に並べ、語から位置への対応を作る
    vocab = sorted(df)
    index = {term: i for i, term in enumerate(vocab)}
    # 滑らかな IDF（+1 を含むため、全文書に含まれても正になる）
    idf = [math.log((1 + n_docs) / (1 + df[term])) + 1.0 for term in vocab]

    vectors = []
    for grams in grams_per_doc:
        vector = [0.0] * len(vocab)
        if grams:
            # 文書内の出現割合（TF）に IDF を掛けて、語彙の位置に置く
            total = len(grams)
            for term, count in Counter(grams).items():
                position = index[term]
                vector[position] = (count / total) * idf[position]
        # L2 ノルムで割って長さを 1 にする（ノルムが 0 の零ベクトルはそのまま）
        norm = math.sqrt(sum(value * value for value in vector))
        if norm > 0:
            vector = [value / norm for value in vector]
        vectors.append(vector)
    return vectors


# {
#   "責務": {"_sq_dist": "2 つのベクトルの距離の二乗（各成分の差の二乗和）を計算する"},
#   "処理": ["対応する成分の差を二乗して合計する"],
#   "引数": {
#     "a": "1 つ目のベクトル（list[float]）",
#     "b": "2 つ目のベクトル（同じ長さの list[float]）"
#   },
#   "戻り値": {"dist2": "距離の二乗（0 以上の float。長さ 0 のときは 0）"},
#   "補足": ["平方根を取らないのは、k-means の目的関数（二乗和）と比較を揃えるため"]
# }
def _sq_dist(a, b):
    # 成分ごとの差の二乗を合計する
    return sum((x - y) * (x - y) for x, y in zip(a, b))


# {
#   "責務": {"_assign": "各文書を最も近い中心に割り当てる"},
#   "処理": [
#     "文書ごとに、全中心との距離の二乗を調べる",
#     "最も近い中心の番号と、その距離の二乗を記録する",
#     "距離が同じときは番号の小さい中心を選ぶ（strict な比較で先に見つかったものを残す）"
#   ],
#   "引数": {
#     "vectors": "文書ごとのベクトルの list",
#     "centers": "中心ベクトルの list（番号は 0 始まり）"
#   },
#   "戻り値": {
#     "labels": "文書ごとのクラスタ番号の list[int]",
#     "dists": "文書ごとの、所属中心との距離の二乗の list[float]"
#   },
#   "補足": ["dists は、空クラスタの修復で最も遠い文書を探すために使う"]
# }
def _assign(vectors, centers):
    labels = []
    dists = []
    for vector in vectors:
        # 中心 0 を暫定の最近傍にし、残りの中心と比べる
        best = 0
        best_dist = _sq_dist(vector, centers[0])
        for j in range(1, len(centers)):
            dist = _sq_dist(vector, centers[j])
            # 厳密に小さいときだけ入れ替えるので、同点は番号の小さい方が残る
            if dist < best_dist:
                best = j
                best_dist = dist
        labels.append(best)
        dists.append(best_dist)
    return labels, dists


# {
#   "責務": {"_init_centers": "k-means++ の確率的な選び方で、初期の中心を k 個選ぶ"},
#   "処理": [
#     "seed から乱数の生成器を作り、最初の中心を一様に選ぶ",
#     "残りの中心は、既存の中心までの距離の二乗に比例する確率で選ぶ",
#     "距離の二乗の合計が 0 なら、番号の小さい未選択の文書を選ぶ"
#   ],
#   "引数": {
#     "vectors": "文書ごとのベクトルの list（1 件以上を前提とする）",
#     "k": "中心の数（文書数以下を前提とする）",
#     "seed": "乱数の種（同じ値なら同じ中心になる）"
#   },
#   "戻り値": {"centers": "k 個の中心ベクトルの list（各要素は vectors の文書の複製）"},
#   "副作用": {"乱数": "random.Random(seed) を新しく作るだけで、グローバルな乱数の状態は変えない"},
#   "補足": [
#     "選ばれた文書は距離が 0 になるため、同じ文書が二度選ばれない",
#     "浮動小数点の誤差で選べなかった場合は、距離が正の最後の文書を選ぶ"
#   ]
# }
def _init_centers(vectors, k, seed):
    # グローバルの乱数を汚さないよう、専用の生成器を使う
    rng = random.Random(seed)
    # 最初の中心は一様に選ぶ
    first = rng.randrange(len(vectors))
    chosen = {first}
    centers = [list(vectors[first])]
    # 各文書から最も近い中心までの距離の二乗
    min_dists = [_sq_dist(vector, centers[0]) for vector in vectors]

    while len(centers) < k:
        total = sum(min_dists)
        if total > 0:
            # 距離の二乗に比例する確率で次の中心を選ぶ（累積和が target を超えた文書）
            target = rng.random() * total
            acc = 0.0
            pick = None
            for i, dist in enumerate(min_dists):
                acc += dist
                if dist > 0 and acc > target:
                    pick = i
                    break
            if pick is None:
                # 浮動小数点の誤差で見つからなければ、距離が正の最後の文書を選ぶ
                pick = max(i for i, dist in enumerate(min_dists) if dist > 0)
        else:
            # 残りの文書がすべて既存の中心と同じ位置にあるので、番号の小さい未選択の文書を選ぶ
            pick = min(i for i in range(len(vectors)) if i not in chosen)

        chosen.add(pick)
        centers.append(list(vectors[pick]))
        # 新しい中心で、各文書までの最短距離を更新する
        for i, vector in enumerate(vectors):
            dist = _sq_dist(vector, vectors[pick])
            if dist < min_dists[i]:
                min_dists[i] = dist
    return centers


# {
#   "責務": {"_cluster_means": "クラスタごとの平均ベクトル（重心）を計算する"},
#   "処理": [
#     "クラスタごとに、所属するベクトルの成分を足し合わせる",
#     "所属数で割って平均を求める",
#     "所属が 0 件のクラスタは None にする"
#   ],
#   "引数": {
#     "vectors": "文書ごとのベクトルの list",
#     "labels": "文書ごとのクラスタ番号の list[int]（0 以上 k 未満を前提とする）",
#     "k": "クラスタ数"
#   },
#   "戻り値": {"means": "クラスタ番号の順の list。平均ベクトル、または所属が無いときは None"},
#   "補足": ["vectors が空のときは、長さ 0 の平均ベクトルを返す"]
# }
def _cluster_means(vectors, labels, k):
    dim = len(vectors[0]) if vectors else 0
    sums = [[0.0] * dim for _ in range(k)]
    counts = [0] * k
    # 所属するベクトルの成分を、クラスタごとに足し合わせる
    for vector, label in zip(vectors, labels):
        counts[label] += 1
        total = sums[label]
        for t in range(dim):
            total[t] += vector[t]

    means = []
    for j in range(k):
        if counts[j] > 0:
            means.append([value / counts[j] for value in sums[j]])
        else:
            # 所属が無いクラスタは平均を決められないので None にする
            means.append(None)
    return means


# {
#   "責務": {"_update": "所属の平均で中心を更新し、空クラスタは最も遠い文書で埋める"},
#   "処理": [
#     "クラスタごとの平均ベクトルを計算する",
#     "所属が 0 件のクラスタごとに、中心までの距離が最も大きい文書を探す",
#     "見つけた文書のベクトルをその空クラスタの中心にし、その文書の距離を無効にする"
#   ],
#   "引数": {
#     "vectors": "文書ごとのベクトルの list",
#     "labels": "文書ごとのクラスタ番号の list[int]",
#     "dists": "文書ごとの、所属中心との距離の二乗（空クラスタの修復で書き換える）",
#     "k": "クラスタ数"
#   },
#   "戻り値": {"new_centers": "更新後の中心ベクトルの list（k 個）"},
#   "副作用": {"dists": "空クラスタを埋めた文書の値を -1.0 にし、同じ文書が二度選ばれないようにする"},
#   "補足": ["最も遠い文書が、別の空クラスタの中心にも選ばれることはない"]
# }
def _update(vectors, labels, dists, k):
    new_centers = _cluster_means(vectors, labels, k)
    for j in range(k):
        if new_centers[j] is None:
            # 空クラスタは、最も遠い文書（距離が最大、同点なら番号の小さい方）を中心にする
            far = max(range(len(dists)), key=lambda i: dists[i])
            new_centers[j] = list(vectors[far])
            # 同じ文書を二度選ばないように、距離を無効な値にする
            dists[far] = -1.0
    return new_centers


# {
#   "責務": {"kmeans": "文書を文字 n-gram の TF-IDF ベクトルにして、Lloyd 法の k-means で k 個に分ける"},
#   "処理": [
#     "documents・n・seed・max_iter・k を検査する",
#     "文書を TF-IDF ベクトル（L2 正規化済み）にする",
#     "k-means++ の確率的な選び方で初期の中心を k 個選ぶ",
#     "各文書を最も近い中心に割り当てる",
#     "割り当てが前回と同じになるか、max_iter に達するまで、所属の平均で中心を更新して繰り返す",
#     "空クラスタが出たら、最も遠い文書を中心にする"
#   ],
#   "引数": {
#     "documents": "分類する文書の list（str の list）",
#     "k": "クラスタ数（1 以上、文書数以下）",
#     "n": "文字 n-gram の長さ（1 以上、既定値は 2）",
#     "seed": "乱数の種（同じ値なら同じ結果になる。既定値は 0）",
#     "max_iter": "繰り返しの上限（1 以上。既定値は 100）"
#   },
#   "戻り値": {"labels": "文書ごとのクラスタ番号（0 始まり）の list[int]"},
#   "エラー": {
#     "TypeError": "documents が list でない、要素が str でない、または整数の引数が int でない（bool を含む）",
#     "ValueError": "k が 1 未満か文書数より大きい、n または max_iter が 1 未満"
#   },
#   "補足": [
#     "同じ seed と同じ入力なら、同じ結果になる",
#     "max_iter に達した場合は、そのときの割り当てを返す"
#   ]
# }
def kmeans(documents, k, n=2, seed=0, max_iter=100):
    # 引数の検査（型と範囲）
    _check_documents(documents)
    _check_int("n", n, 1)
    _check_int("seed", seed)
    _check_int("max_iter", max_iter, 1)
    _check_k(k, len(documents))

    # 文字 n-gram の TF-IDF ベクトルにする
    vectors = _build_vectors(documents, n)
    # 初期の中心を k-means++ で選ぶ
    centers = _init_centers(vectors, k, seed)

    labels = None
    for _ in range(max_iter):
        new_labels, dists = _assign(vectors, centers)
        # 割り当てが変わらなければ収束したので終える
        if new_labels == labels:
            break
        labels = new_labels
        centers = _update(vectors, labels, dists, k)
    return labels


# {
#   "責務": {"inertia": "各文書と所属する中心との距離の二乗の和（クラスタ内の二乗誤差和）を計算する"},
#   "処理": [
#     "documents・n・k・labels を検査する",
#     "文書を kmeans と同じ TF-IDF ベクトルにする",
#     "クラスタごとの平均ベクトルを中心にする",
#     "各文書について、所属の中心までの距離の二乗を合計する"
#   ],
#   "引数": {
#     "documents": "評価する文書の list（str の list）",
#     "labels": "文書ごとのクラスタ番号の list[int]（0 以上 k 未満）",
#     "k": "クラスタ数（1 以上、文書数以下）",
#     "n": "文字 n-gram の長さ（1 以上、既定値は 2）"
#   },
#   "戻り値": {"inertia": "距離の二乗の和（0 以上の float）"},
#   "エラー": {
#     "TypeError": "documents が list でない、要素が str でない、labels が list でない、または要素が int でない（bool を含む）",
#     "ValueError": "k・n が範囲外、labels の長さが documents と違う、または labels の値が 0 以上 k 未満でない"
#   },
#   "補足": [
#     "中心は labels から計算するため、kmeans の結果を渡すとクラスタ内の二乗誤差和になる",
#     "どの文書も所属しないクラスタは中心を持たないので、和に影響しない"
#   ]
# }
def inertia(documents, labels, k, n=2):
    # 引数の検査（型と範囲）
    _check_documents(documents)
    _check_int("n", n, 1)
    _check_k(k, len(documents))
    if not isinstance(labels, list):
        raise TypeError("labels は list である必要があります")
    if len(labels) != len(documents):
        raise ValueError("labels の長さは documents と同じである必要があります")
    for label in labels:
        if isinstance(label, bool) or not isinstance(label, int):
            raise TypeError("labels の要素は int である必要があります")
        if not 0 <= label < k:
            raise ValueError("labels の値は 0 以上 k 未満である必要があります")

    # kmeans と同じ方法でベクトルにする
    vectors = _build_vectors(documents, n)
    # 所属の平均を中心にする（所属が無いクラスタは None のまま）
    centers = _cluster_means(vectors, labels, k)

    # 各文書と所属中心との距離の二乗を合計する
    total = 0.0
    for vector, label in zip(vectors, labels):
        total += _sq_dist(vector, centers[label])
    return total
