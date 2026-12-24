try:
    # パッケージとして読み込まれた場合の相対インポート
    from .jp_mann_whitney import mann_whitney_u
except ImportError:
    # ディレクトリを直接 sys.path に入れた場合のインポート
    from jp_mann_whitney import mann_whitney_u


# {
#   "責務": { "マンホイットニーU検定": "英語名 mann_whitney_u を日本語の名前で提供する別名" },
#   "処理": ["mann_whitney_u をそのまま同じ関数オブジェクトとして再公開する"],
#   "補足": ["引数・戻り値・例外は mann_whitney_u と同じ"]
# }
マンホイットニーU検定 = mann_whitney_u
