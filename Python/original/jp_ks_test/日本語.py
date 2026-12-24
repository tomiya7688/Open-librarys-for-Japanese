# 日本語.py
# jp_ks_test の日本語の別名を定義する。

try:
    # パッケージとして読み込まれた場合
    from .jp_ks_test import ks_two_sample
except ImportError:
    # 単独のモジュールとして読み込まれた場合
    from jp_ks_test import ks_two_sample


#
# {
#   "責務": { "コルモゴロフスミルノフ検定": "ks_two_sample の日本語の別名を提供する" },
#   "補足": [
#     "中黒（・）は Python の識別子に使えないため、識別子からは除いている",
#     "中黒を含む正式な名称は 別名 の辞書から引く"
#   ]
# }
#
コルモゴロフスミルノフ検定 = ks_two_sample

# 中黒を含む正式な日本語名から関数を引くための辞書
#
# {
#   "責務": { "別名": "中黒を含む日本語の名称と ks_two_sample の対応を保持する" },
#   "フィールド": { "コルモゴロフ・スミルノフ検定": "ks_two_sample" }
# }
#
別名 = {"コルモゴロフ・スミルノフ検定": ks_two_sample}
