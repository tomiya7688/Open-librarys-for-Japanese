try:
    # パッケージとして読み込まれた場合の相対インポート
    from .jp_mann_whitney import mann_whitney_u
except ImportError:  # pragma: no cover
    # ディレクトリを直接 sys.path に入れた場合のインポート
    from jp_mann_whitney import mann_whitney_u

# {
#   "責務": { "パッケージ公開": "英語名の mann_whitney_u を利用者に再公開する" },
#   "処理": ["jp_mann_whitney.mann_whitney_u を再公開する"],
#   "補足": ["日本語の別名は 日本語.py で提供する"]
# }
__all__ = ["mann_whitney_u"]
