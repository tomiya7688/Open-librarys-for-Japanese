# 日本語の別名を提供するモジュール。実体は英語名の関数を指す。

# パッケージとして読み込まれた時は相対 import を使い、単体で読み込まれた時は同じ場所の名前で import する
try:
    from .jp_fisher_exact import fisher_exact
except ImportError:
    from jp_fisher_exact import fisher_exact

# 日本語の別名。fisher_exact と同じ関数オブジェクトを指す
フィッシャーの正確検定 = fisher_exact
