"""jp_rake の日本語別名です。

別名は英語名と同じ関数オブジェクトを指します。識別子にできるよう、空白は _ にしています。
"""

try:
    # パッケージとして読み込まれた場合
    from .jp_rake import rake, candidate_phrases
except ImportError:
    # このディレクトリが sys.path にある場合（単体のモジュールとして読み込まれた場合）
    from jp_rake import rake, candidate_phrases

# rake の日本語別名（キーワード抽出）
キーワード抽出 = rake

# candidate_phrases の日本語別名（候補語句）
候補語句 = candidate_phrases

__all__ = ["キーワード抽出", "候補語句"]
