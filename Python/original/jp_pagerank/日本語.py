"""jp_pagerank の日本語別名モジュール。

関数の本体は jp_pagerank.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

try:
    # パッケージとして読み込まれた場合
    from .jp_pagerank import pagerank, rank_nodes
except ImportError:
    # このフォルダを直接 sys.path に置いた場合（unittest の discover など）
    from jp_pagerank import pagerank, rank_nodes

# 各ノードの PageRank 値を返す（pagerank と同じ関数）
PageRank = pagerank

# 値の高い順に (ノード, 値) を返す（rank_nodes と同じ関数）
順位付け = rank_nodes
