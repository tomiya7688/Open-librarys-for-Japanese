# jp_perplexity の日本語の別名を定義するモジュール。
# 新しいクラスや関数は作らず、英語名と同じクラス・メソッドに別名を束ねる。
# 別名は識別子として使えるよう、空白は _ にしている。
try:
    # パッケージとして読み込まれたときは相対 import を使う
    from .jp_perplexity import PerplexityModel
except ImportError:
    # 同じフォルダをモジュールの置き場所として直接読み込むときの予備
    from jp_perplexity import PerplexityModel

# クラスの別名（英語名と同じクラスを指す）
パープレキシティ_モデル = PerplexityModel

# メソッドの別名（英語名と同じ関数を指す）
# 学習 は fit、複雑さ は perplexity と同じ動作をする
PerplexityModel.学習 = PerplexityModel.fit
PerplexityModel.複雑さ = PerplexityModel.perplexity

__all__ = ["パープレキシティ_モデル"]
