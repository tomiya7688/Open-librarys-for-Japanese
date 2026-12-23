"""文字単位の語彙多様性指標（TTR・Yule の K・Simpson の D）を計算する（標準ライブラリのみ）。

式は次の定義を、このファイルの中で自前に書く。
- TTR（type-token ratio）: 異なる文字数 / 全文字数
- Yule の K（Yule, 1944）: K = 10^4 × (Σ f_i^2 - N) / N^2
- Simpson の D（Simpson, 1949）: D = 1 - Σ n(n-1) / (N(N-1))

単位は Unicode のコードポイントで、空白（isspace が真の文字）は数えない。
"""

from collections import Counter


# {
#   "責務": {"_require_text": "引数が str であることを確かめる"},
#   "処理": ["str でなければ TypeError を送出する"],
#   "引数": {"text": "確かめる値"},
#   "戻り値": {"result": "なし（検査のみ）"},
#   "エラー": {"TypeError": "str でない（bytes を含む）"},
#   "補足": ["公開関数の先頭で呼び、不正な入力を早く知らせる"]
# }
def _require_text(text) -> None:
    # str 以外（bytes を含む）は受け付けない
    if not isinstance(text, str):
        raise TypeError("text は文字列（str）である必要があります")


# {
#   "責務": {"_count_non_space": "空白を除いた文字ごとの出現回数を数える"},
#   "処理": [
#     "isspace が真の文字（空白・改行・全角空白）を取り除く",
#     "残った文字を 1 コードポイントずつ数える",
#     "出現回数の Counter を返す"
#   ],
#   "引数": {"text": "数える文字列（検査済みの str）"},
#   "戻り値": {"result": "文字をキー、出現回数を値とする Counter（空白は含まない）"},
#   "補足": ["Python の str の反復はコードポイント単位"]
# }
def _count_non_space(text: str) -> Counter:
    # 空白を除いてから数える（語彙の多様性は空白を含めない）
    return Counter(ch for ch in text if not ch.isspace())


# {
#   "責務": {"type_token_ratio": "異なる文字数を全文字数で割った値（TTR）を求める"},
#   "処理": [
#     "str 以外は TypeError を送出する",
#     "空白を除いた文字数 N が 0 なら 0.0 を返す",
#     "異なる文字数 V と全文字数 N から V / N を計算する"
#   ],
#   "引数": {"text": "語彙の多様性を求める文字列（str）"},
#   "戻り値": {"result": "0.0 以上 1.0 以下の float（1.0 に近いほど多様）"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["「あいうえお」は 1.0、「あああ」は 1/3 になる", "空白は数えない"]
# }
def type_token_ratio(text: str) -> float:
    # 型を先に確かめる
    _require_text(text)
    counts = _count_non_space(text)
    # 全文字数 N は counts の値の合計
    total = sum(counts.values())
    # 空白だけ・空文字は ValueError にせず 0.0 とする
    if total == 0:
        return 0.0
    # 異なる文字数 V を全文字数 N で割る
    return len(counts) / total


# {
#   "責務": {"yule_k": "文字の頻度分布から Yule の K を求める"},
#   "処理": [
#     "str 以外は TypeError を送出する",
#     "空白を除いた文字数 N が 0 なら 0.0 を返す",
#     "各文字の出現回数 f_i を数える",
#     "K = 10^4 × (Σ f_i^2 - N) / N^2 を計算する"
#   ],
#   "引数": {"text": "語彙の多様性を求める文字列（str）"},
#   "戻り値": {"result": "Yule の K（float）。値が小さいほど多様、同じ文字の繰り返しほど大きい"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["Yule（1944）の定義による", "全文字が異なる場合や 1 文字の場合は 0.0 になる"]
# }
def yule_k(text: str) -> float:
    # 型を先に確かめる
    _require_text(text)
    counts = _count_non_space(text)
    # 全文字数 N
    total = sum(counts.values())
    # 空白だけ・空文字は 0.0 とする
    if total == 0:
        return 0.0
    # Σ f_i^2 を求める
    sum_squares = sum(f * f for f in counts.values())
    # K = 10^4 × (Σ f_i^2 - N) / N^2
    return 10000.0 * (sum_squares - total) / (total * total)


# {
#   "責務": {"simpson_d": "文字の頻度分布から Simpson の多様度 D を求める"},
#   "処理": [
#     "str 以外は TypeError を送出する",
#     "空白を除いた文字数 N が 0 なら 0.0 を返す",
#     "N が 1 なら分母が 0 になるため 0.0 を返す",
#     "各文字の出現回数 n_i を数える",
#     "D = 1 - Σ n_i(n_i - 1) / (N(N - 1)) を計算する"
#   ],
#   "引数": {"text": "語彙の多様性を求める文字列（str）"},
#   "戻り値": {"result": "Simpson の多様度 D（float、0.0 以上 1.0 未満の値。大きいほど多様）"},
#   "エラー": {"TypeError": "text が str でない"},
#   "補足": ["Simpson（1949）の定義による", "「あいあい」は 1 - 4/12 = 2/3 になる"]
# }
def simpson_d(text: str) -> float:
    # 型を先に確かめる
    _require_text(text)
    counts = _count_non_space(text)
    # 全文字数 N
    total = sum(counts.values())
    # 空白だけ・空文字は 0.0 とする
    if total == 0:
        return 0.0
    # 1 文字だけは分母 N(N-1) が 0 になるため 0.0 とする
    if total == 1:
        return 0.0
    # Σ n_i(n_i - 1) を求める
    same_pairs = sum(n * (n - 1) for n in counts.values())
    # D = 1 - Σ n_i(n_i - 1) / (N(N - 1))
    return 1.0 - same_pairs / (total * (total - 1))
