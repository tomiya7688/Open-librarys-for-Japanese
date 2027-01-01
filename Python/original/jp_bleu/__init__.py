"""jp_bleu パッケージです。英語名の公開関数を再公開します。"""

try:
    # パッケージとして読み込まれたとき
    from .jp_bleu import bleu
except ImportError:
    # ディレクトリを直接 sys.path に入れて読み込まれたとき
    from jp_bleu import bleu

__all__ = ["bleu"]
