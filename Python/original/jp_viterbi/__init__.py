"""jp_viterbi パッケージ。公開する関数を再輸出する。"""

from .jp_viterbi import log_viterbi, viterbi

__all__ = ["viterbi", "log_viterbi"]
