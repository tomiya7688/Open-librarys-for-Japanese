"""jp_bleu の日本語の別名を定義するモジュールです。"""

try:
    # パッケージとして読み込まれたとき
    from .jp_bleu import bleu
except ImportError:
    # ディレクトリを直接 sys.path に入れて読み込まれたとき
    from jp_bleu import bleu


# {
# "責務": { "BLEU": "bleu 関数の日本語の別名を提供する" },
# "処理": ["bleu を同じ関数オブジェクトとして再公開する"],
# "引数": {},
# "戻り値": { "BLEU": "bleu と同じ関数" },
# "補足": ["別名は同じ関数を指すため、動作は bleu と完全に同じ"]
# }
BLEU = bleu
