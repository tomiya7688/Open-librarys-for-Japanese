# jp_f_measure パッケージの入口。
# 英語名の公開関数を再公開する。
# パッケージとして読み込まれた場合と、このディレクトリを直接 sys.path に置いた場合の両方に対応する。
try:
    from .jp_f_measure import f_measure
except ImportError:
    from jp_f_measure import f_measure

# 公開する名前の一覧
__all__ = ["f_measure"]
