"""jp_char_lm の日本語別名モジュール。

クラスの本体は jp_char_lm.py にあり、ここでは同じクラスオブジェクトに日本語名を付けるだけです。
"""

try:
    # パッケージとして読み込まれた場合
    from .jp_char_lm import CharLM
except ImportError:
    # このフォルダを直接 sys.path に置いた場合（unittest の discover など）
    from jp_char_lm import CharLM

# 文字単位の補間 Kneser-Ney 平滑化モデル（CharLM と同じクラス）
文字言語モデル = CharLM
