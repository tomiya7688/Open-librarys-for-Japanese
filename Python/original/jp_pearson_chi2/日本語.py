"""jp_pearson_chi2 の日本語の別名を定義するモジュール。"""

try:
    # パッケージとして読み込まれた場合
    from .jp_pearson_chi2 import chi2_independence
except ImportError:
    # 同じディレクトリを直接 import した場合
    from jp_pearson_chi2 import chi2_independence

# {
#   "責務": {"カイ二乗独立性検定": "chi2_independence の日本語の別名"},
#   "処理": ["chi2_independence を同じ関数オブジェクトとして別名に割り当てる"],
#   "戻り値": [],
#   "補足": ["別名は同じ関数を指し、動作や例外は chi2_independence と同じ"]
# }
カイ二乗独立性検定 = chi2_independence

__all__ = ["カイ二乗独立性検定"]
