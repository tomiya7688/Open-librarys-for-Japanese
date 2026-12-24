# __init__.py
# jp_ks_test パッケージの公開関数を英語名で再公開する。

from .jp_ks_test import ks_two_sample

#
# {
#   "責務": { "__all__": "パッケージから公開する名前の一覧を定める" },
#   "フィールド": { "__all__": "公開する英語名の文字列リスト" }
# }
#
__all__ = ["ks_two_sample"]
