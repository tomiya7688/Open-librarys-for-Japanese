"""jp_average_precision の日本語の別名を提供する。"""

# 同じパッケージ内から読み込む場合は相対インポートを使い、直接読み込む場合は絶対インポートに戻す
try:
    from .jp_average_precision import average_precision
except ImportError:
    from jp_average_precision import average_precision


# {
#   "責務": { "平均適合率": "average_precision の日本語の別名を提供する" },
#   "補足": [
#     "平均適合率 は average_precision と同じ関数オブジェクトを指す",
#     "引数・戻り値・エラーは average_precision と同じ"
#   ]
# }
平均適合率 = average_precision
