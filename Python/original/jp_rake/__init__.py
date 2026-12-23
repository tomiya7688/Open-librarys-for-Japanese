"""jp_rake パッケージです。英語名の関数を再公開します。

日本語の別名は 日本語 モジュール（キーワード抽出・候補語句）にあります。
"""

from .jp_rake import rake, candidate_phrases

__all__ = ["rake", "candidate_phrases"]
