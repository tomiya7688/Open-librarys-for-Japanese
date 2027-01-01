"""Pearson のカイ二乗検定による分割表の独立性検定ライブラリ。

英語名の関数 chi2_independence を再公開する。日本語の別名は 日本語 モジュールにある。
"""

from .jp_pearson_chi2 import chi2_independence

# {
#   "責務": {"__all__": "パッケージから公開する英語名の一覧を定める"},
#   "処理": ["公開する名前を chi2_independence のみにする"],
#   "戻り値": [],
#   "補足": ["日本語の別名は 日本語 モジュールから import する"]
# }
__all__ = ["chi2_independence"]
