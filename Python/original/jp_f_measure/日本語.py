# 日本語の別名を公開するモジュール。
# 実体は jp_f_measure.py の f_measure をそのまま使う。
# パッケージとして読み込まれた場合と、このディレクトリを直接 sys.path に置いた場合の両方に対応する。
try:
    from .jp_f_measure import f_measure
except ImportError:
    from jp_f_measure import f_measure

# {
#   "責務": { "F値": "f_measure の日本語の別名を提供する" },
#   "処理": ["jp_f_measure.py の f_measure を同じ関数オブジェクトとして読み込む"],
#   "引数": {},
#   "戻り値": { "F値": "f_measure と同じ関数" },
#   "補足": ["引数・戻り値・例外は f_measure と同じ"]
# }
F値 = f_measure
