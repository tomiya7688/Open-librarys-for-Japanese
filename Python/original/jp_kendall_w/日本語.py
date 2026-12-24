# ケンドールの一致係数 W の日本語の別名を置くモジュールです。
# 実体は jp_kendall_w.py の kendall_w であり、ここでは名前を付け替えるだけです。

try:
    # パッケージとして読み込まれた時の相対インポート
    from .jp_kendall_w import kendall_w
except ImportError:
    # ディレクトリを直接 sys.path に置いて読み込まれた時の絶対インポート
    from jp_kendall_w import kendall_w


# {
#   "責務": { "ケンドールのW": "kendall_w を日本語の名前で利用できるようにする別名" },
#   "フィールド": { "ケンドールのW": "kendall_w と同一の関数オブジェクト" },
#   "補足": [
#     "新しい処理は持たない。引数・戻り値・例外は kendall_w と同じ",
#     "関数の本体は jp_kendall_w.py にある"
#   ]
# }
ケンドールのW = kendall_w
