# {
#   "責務": { "平均逆順位": "mean_reciprocal_rank の日本語の別名を提供する" },
#   "処理": ["jp_mrr の mean_reciprocal_rank を読み込み、同じ関数オブジェクトを別名で公開する"],
#   "フィールド": { "平均逆順位": "mean_reciprocal_rank と同一の関数オブジェクト" },
#   "補足": [
#     "パッケージとして読み込まれた場合は相対 import を使い、直接読み込まれた場合は絶対 import に戻す"
#   ]
# }
try:
    # パッケージとして読み込まれた場合の相対 import
    from .jp_mrr import mean_reciprocal_rank
except ImportError:
    # ディレクトリを直接 sys.path に置いた場合の絶対 import
    from jp_mrr import mean_reciprocal_rank

# 日本語の別名（同じ関数オブジェクトを指す）
平均逆順位 = mean_reciprocal_rank
