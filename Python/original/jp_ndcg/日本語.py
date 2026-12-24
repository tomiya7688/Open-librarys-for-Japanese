"""jp_ndcg の日本語の別名を定義するモジュールです。"""

try:
    # パッケージとして読み込まれた場合は相対 import を使う。
    from .jp_ndcg import ndcg_at_k
except ImportError:
    # 単体のモジュールとして読み込まれた場合は絶対 import を使う。
    from jp_ndcg import ndcg_at_k


# {
#   "責務": "日本語の別名 nDCG を提供する",
#   "処理": "英語名 ndcg_at_k と同じ関数オブジェクトを別名で束縛する",
#   "引数": "なし（ndcg_at_k の引数に従う）",
#   "戻り値": "ndcg_at_k と同じ（float）",
#   "エラー": "ndcg_at_k と同じ（ValueError・TypeError）",
#   "補足": "別名は同じ関数を指します。処理の重複はありません。"
# }
nDCG = ndcg_at_k
