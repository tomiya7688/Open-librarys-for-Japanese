# jp_compression_ratio の日本語の別名です。
# 英語名の関数オブジェクトを同じものとして束ねるだけで、処理は持ちません。
# 別名は識別子として使えるよう、空白は _ にします（今の別名には空白がありません）。

try:
    # パッケージとして読み込まれた場合の相対インポート
    from .jp_compression_ratio import compression_ratio, normalized_compression_distance
except ImportError:
    # ディレクトリを直接 sys.path に置いて読み込まれた場合
    from jp_compression_ratio import compression_ratio, normalized_compression_distance

# 圧縮率（compression_ratio と同じ関数）
圧縮率 = compression_ratio
# 正規化圧縮距離（normalized_compression_distance と同じ関数）
正規化圧縮距離 = normalized_compression_distance

__all__ = ["圧縮率", "正規化圧縮距離"]
