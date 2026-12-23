"""jp_dtw の日本語別名モジュール。

関数の本体は jp_dtw.py にあり、ここでは同じ関数オブジェクトに日本語名を付けるだけです。
"""

try:
    # パッケージとして読み込まれた場合
    from .jp_dtw import dtw_distance, dtw_path
except ImportError:
    # このフォルダを直接 sys.path に置いた場合（unittest の discover など）
    from jp_dtw import dtw_distance, dtw_path

# DTW 距離（dtw_distance と同じ関数）
DTW_距離 = dtw_distance

# (距離, 対応の組の list)（dtw_path と同じ関数）
対応経路 = dtw_path
