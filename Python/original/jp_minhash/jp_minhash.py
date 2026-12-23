"""文字 2-gram の集合から MinHash の署名を作り、Jaccard 類似度を推定する（標準ライブラリの hashlib のみ）。

形態素解析は使わず、隣接する 2 文字をトークンにする。手法は Broder（1997）の MinHash を自前で書く。
ハッシュは hashlib.blake2b を seed 付きで使うため、同じ入力と seed では同じ署名になる。
"""

import hashlib

# 文字 2-gram の長さ（隣接する 2 文字）
_NGRAM_SIZE = 2
# 1 つのハッシュ値のバイト数（8 バイトなら 64 ビットの整数になる）
_DIGEST_SIZE = 8
# ハッシュ値の最大値。空の集合の署名はこの値で埋める
_MAX_HASH = (1 << (8 * _DIGEST_SIZE)) - 1
# seed の上限（64 ビットに収まる非負の整数）
_SEED_LIMIT = 1 << 64


# {
#   "責務": {"_bigrams": "文字列を隣接する 2 文字の並び（2-gram）にする"},
#   "処理": [
#     "先頭から 1 文字ずつずらして 2 文字の部分文字列を取り出す",
#     "1 文字以下の文字列では空の list を返す"
#   ],
#   "引数": {"text": "2-gram に分ける文字列（str を前提とする）"},
#   "戻り値": {"grams": "2-gram の list（出現順・重複あり）"},
#   "補足": ["型の検査は呼び出し元の公開関数で行う", "空白も除かない"]
# }
def _bigrams(text):
    # 2 文字の窓を 1 文字ずつずらして取り出す（長さ 1 以下なら range が空になる）
    return [text[i:i + _NGRAM_SIZE] for i in range(len(text) - _NGRAM_SIZE + 1)]


# {
#   "責務": {"_check_text": "text が str であることを確かめる"},
#   "処理": ["str でなければ TypeError を送出する"],
#   "引数": {"text": "検査する文字列"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["bool や bytes も str ではないため、ここで弾かれる"]
# }
def _check_text(text) -> None:
    # str 以外は 2-gram に分けられないので拒否する
    if not isinstance(text, str):
        raise TypeError("text は str である必要があります")


# {
#   "責務": {"_check_num_perm": "num_perm が 1 以上の int であることを確かめる"},
#   "処理": [
#     "int でない（bool を含む）なら TypeError を送出する",
#     "1 未満なら ValueError を送出する"
#   ],
#   "引数": {"num_perm": "検査する並べ替えの数"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "num_perm が int でない（bool を含む）",
#     "ValueError": "num_perm が 1 未満"
#   },
#   "補足": ["bool は int の部分類だが、フラグを数値として渡した誤りを防ぐため拒否する"]
# }
def _check_num_perm(num_perm) -> None:
    # bool を除いた int 以外は拒否する
    if isinstance(num_perm, bool) or not isinstance(num_perm, int):
        raise TypeError("num_perm は int である必要があります")
    # 署名の長さは 1 以上でなければならない
    if num_perm < 1:
        raise ValueError("num_perm は 1 以上である必要があります")


# {
#   "責務": {"_check_seed": "seed が 0 以上 2 の 64 乗未満の int であることを確かめる"},
#   "処理": [
#     "int でない（bool を含む）なら TypeError を送出する",
#     "範囲外（負数や 2 の 64 乗以上）なら ValueError を送出する"
#   ],
#   "引数": {"seed": "検査する seed"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "seed が int でない（bool を含む）",
#     "ValueError": "seed が 0 未満、または 2 の 64 乗以上"
#   },
#   "補足": ["seed は 8 バイトの鍵として blake2b に渡すため、範囲を 64 ビットに限る"]
# }
def _check_seed(seed) -> None:
    # bool を除いた int 以外は拒否する
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed は int である必要があります")
    # 鍵の長さを 8 バイトに固定するため、範囲外は拒否する
    if not (0 <= seed < _SEED_LIMIT):
        raise ValueError("seed は 0 以上 2 の 64 乗未満である必要があります")


# {
#   "責務": {"_check_signature": "署名が空でない int の list または tuple であることを確かめる"},
#   "処理": [
#     "list か tuple でなければ TypeError を送出する",
#     "空なら ValueError を送出する",
#     "要素に int（bool を除く）でないものがあれば TypeError を送出する"
#   ],
#   "引数": {"sig": "検査する署名", "name": "エラー文に出す引数名"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {
#     "TypeError": "list・tuple でない、または要素に int でないものがある",
#     "ValueError": "空の署名"
#   },
#   "補足": ["長さの一致はここでは検査せず、呼び出し元の estimate_jaccard で行う"]
# }
def _check_signature(sig, name) -> None:
    # list と tuple 以外は署名として扱わない
    if not isinstance(sig, (list, tuple)):
        raise TypeError(f"{name} は list または tuple である必要があります")
    # 空の署名では一致割合を求められない
    if len(sig) == 0:
        raise ValueError(f"{name} は空であってはなりません")
    # 要素は int（bool を除く）のみ
    for value in sig:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} の要素は int である必要があります")


# {
#   "責務": {"_hash_gram": "2-gram 1 つと並べ替えの番号から 64 ビットのハッシュ値を作る"},
#   "処理": [
#     "seed の鍵と並べ替えの番号を salt にして blake2b をかける",
#     "8 バイトの結果をリトルエンディアンの整数にする"
#   ],
#   "引数": {
#     "gram_bytes": "2-gram を UTF-8 で符号化したバイト列",
#     "seed_bytes": "seed を 8 バイトに符号化した鍵",
#     "perm_index": "並べ替えの番号（0 始まり）"
#   },
#   "戻り値": {"hash_value": "0 以上 2 の 64 乗未満の int"},
#   "副作用": {},
#   "補足": ["同じ入力と seed なら常に同じ値になる（blake2b は乱数化されない）"]
# }
def _hash_gram(gram_bytes, seed_bytes, perm_index) -> int:
    # 並べ替えの番号を 8 バイトの salt にして、並べ替えごとに別のハッシュ関数とみなす
    salt = perm_index.to_bytes(_DIGEST_SIZE, "little")
    digest = hashlib.blake2b(
        gram_bytes, digest_size=_DIGEST_SIZE, key=seed_bytes, salt=salt
    ).digest()
    return int.from_bytes(digest, "little")


# {
#   "責務": {"bigram_set": "文字列の文字 2-gram の集合を作る"},
#   "処理": [
#     "text が str か検査する",
#     "隣接する 2 文字を取り出し、重複を除いて frozenset にする"
#   ],
#   "引数": {"text": "2-gram に分ける文字列"},
#   "戻り値": {"grams": "文字 2-gram の frozenset[str]（空白は除かない）"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["1 文字以下の文字列では空の frozenset を返す"]
# }
def bigram_set(text):
    # 型を先に確かめる
    _check_text(text)
    # 重複を除いた 2-gram の集合にする
    return frozenset(_bigrams(text))


# {
#   "責務": {"minhash_signature": "文字 2-gram の集合から MinHash の署名を作る"},
#   "処理": [
#     "引数の型と範囲を確かめる",
#     "2-gram の集合を UTF-8 のバイト列にする",
#     "2-gram が 0 個なら、全要素を最大値とした署名を返す",
#     "並べ替えの番号ごとに、全 2-gram のハッシュ値の最小値を求める"
#   ],
#   "引数": {
#     "text": "署名を作る文字列（str）",
#     "num_perm": "並べ替え（ハッシュ関数）の数（1 以上、既定 128）",
#     "seed": "ハッシュの seed（0 以上 2 の 64 乗未満、既定 0）"
#   },
#   "戻り値": {
#     "signature": "並べ替えごとの最小値の list[int]（長さ num_perm）"
#   },
#   "エラー": {
#     "TypeError": "型が仕様と違う（bool を含む）",
#     "ValueError": "num_perm が 1 未満、または seed が範囲外"
#   },
#   "補足": [
#     "同じ text・num_perm・seed なら同じ署名になる",
#     "最大値は 2 の 64 乗から 1 を引いた値"
#   ]
# }
def minhash_signature(text, num_perm=128, seed=0):
    # 引数の型と範囲を先に確かめる
    _check_text(text)
    _check_num_perm(num_perm)
    _check_seed(seed)

    # 2-gram を UTF-8 のバイト列にする（重複は集合で除かれている）
    grams = [gram.encode("utf-8", "surrogatepass") for gram in bigram_set(text)]
    # 2-gram が 1 つも無いときは、どの並べ替えでも最小値を決められないので全要素を最大値にする
    if not grams:
        return [_MAX_HASH] * num_perm

    # 鍵の seed を 8 バイトにする
    seed_bytes = seed.to_bytes(_DIGEST_SIZE, "little")
    signature = []
    for perm_index in range(num_perm):
        # この並べ替えでの 2-gram のハッシュ値の最小値を記録する
        signature.append(min(_hash_gram(gram, seed_bytes, perm_index) for gram in grams))
    return signature


# {
#   "責務": {"estimate_jaccard": "2 つの署名の一致する割合から Jaccard 類似度を推定する"},
#   "処理": [
#     "2 つの署名の型と空でないことを確かめる",
#     "長さが違えば ValueError を送出する",
#     "同じ位置で値が一致する要素の数を数える",
#     "一致数を長さで割って返す"
#   ],
#   "引数": {
#     "sig_a": "1 つ目の署名（minhash_signature の戻り値）",
#     "sig_b": "2 つ目の署名（同じ長さ）"
#   },
#   "戻り値": {"estimate": "一致する割合の float（0.0 以上 1.0 以下）"},
#   "エラー": {
#     "TypeError": "署名が list・tuple でない、または要素が int でない",
#     "ValueError": "署名が空、または長さが異なる"
#   },
#   "補足": ["同じ入力・同じ seed で作った署名同士なら、結果は位置ごとの比較と一致する"]
# }
def estimate_jaccard(sig_a, sig_b):
    # 両方の署名の型と空でないことを確かめる
    _check_signature(sig_a, "sig_a")
    _check_signature(sig_b, "sig_b")
    # 位置ごとに比べるため、長さが同じでなければならない
    if len(sig_a) != len(sig_b):
        raise ValueError("sig_a と sig_b の長さは同じである必要があります")

    # 同じ位置で値が一致する並べ替えの数
    matches = sum(1 for x, y in zip(sig_a, sig_b) if x == y)
    return matches / len(sig_a)
