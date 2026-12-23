"""jp_entropy_rate の日本語別名モジュール。

関数の本体は jp_entropy_rate.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

try:
    # パッケージとして読み込まれた場合
    from .jp_entropy_rate import conditional_entropy, entropy_rate
except ImportError:
    # このフォルダを直接 sys.path に置いた場合（unittest の discover など）
    from jp_entropy_rate import conditional_entropy, entropy_rate

# order 次の条件付きエントロピーを返す（conditional_entropy と同じ関数）
条件付きエントロピー = conditional_entropy

# エントロピー率を返す（entropy_rate と同じ関数）
エントロピー率 = entropy_rate
