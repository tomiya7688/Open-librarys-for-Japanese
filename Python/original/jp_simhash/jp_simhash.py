"""文字 n-gram の SimHash 指紋を作り、ハミング距離で近い文書を判定する（標準ライブラリの hashlib・collections のみ）。

形態素解析や辞書は使わず、隣接する n 文字を単位にする。式と手順は Charikar（2002）の SimHash の説明から自前で書く。
指紋のハッシュには hashlib.blake2b を使い、実行ごとに変わらない値にする（組み込みの hash() は使わない）。
"""

import hashlib
from collections import Counter

# 文字 n-gram の既定の長さ（隣接する 2 文字）
_DEFAULT_N = 2

# 指紋の既定のビット数
_DEFAULT_BITS = 64

# 1 つの n-gram から取り出すハッシュのビット数（blake2b の 8 バイト）
_HASH_BITS = 64

# 近い重複と判定するハミング距離の既定の閾値
_DEFAULT_THRESHOLD = 3


# {
#   "責務": {"_check_int": "値が bool を除く int であることを確かめる"},
#   "処理": ["int でない、または bool であれば TypeError を送出する"],
#   "引数": {
#     "value": "検査する値",
#     "name": "エラー文に使う引数名"
#   },
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "value が int でない、または bool である"},
#   "補足": ["bool は int の派生型だが、数値として扱わせないため弾く"]
# }
def _check_int(value, name) -> None:
    # bool は int のサブクラスなので、先に除外する
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は int である必要があります")


# {
#   "責務": {"_grams": "文字列を隣接する n 文字の n-gram の list にする"},
#   "処理": [
#     "空文字なら空の list を返す",
#     "長さが n 未満なら、文字列全体を 1 つの n-gram として返す",
#     "先頭から 1 文字ずつずらして n 文字の部分文字列を取り出す"
#   ],
#   "引数": {
#     "text": "n-gram に分ける文字列（str を前提とする）",
#     "n": "n-gram の長さ（1 以上を前提とする）"
#   },
#   "戻り値": {"grams": "n-gram の list（出現順・重複あり）"},
#   "補足": [
#     "短い文字列を空にすると、1 文字の文章の指紋が常に 0 になってしまうため、全体を 1 つの単位として扱う",
#     "型と範囲の検査は呼び出し元の公開関数で行う"
#   ]
# }
def _grams(text, n):
    # 空文字には n-gram が無い
    if text == "":
        return []
    # 文字列が n 文字より短いときは、全体を 1 つの n-gram にする
    if len(text) < n:
        return [text]
    # n 文字の窓を 1 文字ずつずらして取り出す
    return [text[i:i + n] for i in range(len(text) - n + 1)]


# {
#   "責務": {"_hash64": "n-gram を 64 ビットの整数にハッシュする"},
#   "処理": [
#     "n-gram を UTF-8 のバイト列にする",
#     "blake2b で 8 バイトのダイジェストを作る",
#     "ダイジェストをビッグエンディアンの整数にする"
#   ],
#   "引数": {"gram": "ハッシュする n-gram の str"},
#   "戻り値": {"hash": "0 以上 2^64 未満の整数"},
#   "補足": ["同じ n-gram には必ず同じ値を返す（実行をまたいでも同じ）"]
# }
def _hash64(gram):
    # 8 バイトのダイジェストを作り、整数として読む
    digest = hashlib.blake2b(gram.encode("utf-8"), digest_size=_HASH_BITS // 8).digest()
    return int.from_bytes(digest, "big")


# {
#   "責務": {"simhash": "文字 n-gram の重み付きビット和から指紋を作る"},
#   "処理": [
#     "text・n・bits の型と範囲を検査する",
#     "空文字なら 0 を返す",
#     "n-gram ごとの出現回数を数える（同じ n-gram は加算する）",
#     "各 n-gram のハッシュの i ビット目が 1 なら重みを加え、0 なら重みを引く",
#     "和が正のビットだけを 1 にして指紋とする"
#   ],
#   "引数": {
#     "text": "指紋を作る文字列",
#     "n": "n-gram の長さ（1 以上）",
#     "bits": "指紋のビット数（1 以上 64 以下）"
#   },
#   "戻り値": {"fingerprint": "0 以上 2^bits 未満の整数"},
#   "エラー": {
#     "TypeError": "text が str でない、または n・bits が int でない（bool を含む）",
#     "ValueError": "n が 1 未満、または bits が 1 から 64 の範囲外"
#   },
#   "補足": [
#     "重みは出現回数とする",
#     "文字列が n 文字より短いときは、全体を 1 つの n-gram として扱う"
#   ]
# }
def simhash(text, n=_DEFAULT_N, bits=_DEFAULT_BITS) -> int:
    # 引数の型を検査する
    if not isinstance(text, str):
        raise TypeError("text は str である必要があります")
    _check_int(n, "n")
    _check_int(bits, "bits")
    # n は 1 以上でなければ n-gram が作れない
    if n < 1:
        raise ValueError("n は 1 以上である必要があります")
    # bits は 1 から 64 の範囲に限る
    if bits < 1 or bits > _HASH_BITS:
        raise ValueError("bits は 1 から 64 の範囲である必要があります")
    # 空文字の指紋は 0 とする
    if text == "":
        return 0
    # n-gram の出現回数を数える（重みになる）
    counts = Counter(_grams(text, n))
    # 各ビットの重み付き和を入れる
    vector = [0] * bits
    for gram, weight in counts.items():
        # n-gram のハッシュを作る
        h = _hash64(gram)
        # 下位 bits ビットについて、1 なら加算、0 なら減算する
        for i in range(bits):
            if (h >> i) & 1:
                vector[i] += weight
            else:
                vector[i] -= weight
    # 和が正のビットだけを 1 にして指紋を組み立てる
    fingerprint = 0
    for i in range(bits):
        if vector[i] > 0:
            fingerprint |= 1 << i
    return fingerprint


# {
#   "責務": {"hamming_distance": "2 つの指紋で値が違うビットの数を返す"},
#   "処理": [
#     "a と b が bool を除く int であることを検査する",
#     "a と b が 0 以上 2^64 未満であることを検査する",
#     "a と b の排他的論理和を取る",
#     "排他的論理和の 1 のビットの数を数える"
#   ],
#   "引数": {
#     "a": "1 つ目の指紋",
#     "b": "2 つ目の指紋"
#   },
#   "戻り値": {"distance": "違うビットの数（0 以上 64 以下）"},
#   "エラー": {
#     "TypeError": "a または b が int でない（bool を含む）",
#     "ValueError": "a または b が 0 未満、または 2^64 以上"
#   },
#   "補足": ["指紋はどちらも 64 ビット以内の整数である前提とする"]
# }
def hamming_distance(a, b) -> int:
    # 型を検査する
    _check_int(a, "a")
    _check_int(b, "b")
    # 指紋の範囲は 64 ビット以内に限る
    limit = 1 << _HASH_BITS
    if a < 0 or a >= limit or b < 0 or b >= limit:
        raise ValueError("指紋は 0 以上 2^64 未満の整数である必要があります")
    # 違うビットは排他的論理和の 1 の数になる
    return bin(a ^ b).count("1")


# {
#   "責務": {"is_near_duplicate": "2 つの指紋が近い重複と言えるかを判定する"},
#   "処理": [
#     "threshold が bool を除く 0 以上の int であることを検査する",
#     "hamming_distance で 2 つの指紋の距離を求める",
#     "距離が threshold 以下なら True を返す"
#   ],
#   "引数": {
#     "a": "1 つ目の指紋",
#     "b": "2 つ目の指紋",
#     "threshold": "近いと判定するハミング距離の上限"
#   },
#   "戻り値": {"near": "距離が threshold 以下なら True、それ以外は False"},
#   "エラー": {
#     "TypeError": "threshold が int でない（bool を含む）",
#     "ValueError": "threshold が負、または指紋の範囲が不正（hamming_distance と同じ）"
#   },
#   "補足": ["閾値の既定値は 3 とする"]
# }
def is_near_duplicate(a, b, threshold=_DEFAULT_THRESHOLD) -> bool:
    # 閾値の型と範囲を検査する
    _check_int(threshold, "threshold")
    if threshold < 0:
        raise ValueError("threshold は 0 以上である必要があります")
    # 距離が閾値以下かどうかを返す
    return hamming_distance(a, b) <= threshold
