# 英語名の公開を行うパッケージ初期化ファイル
# 処理: jp_cohen_kappa モジュールから cohen_kappa を取り出して再公開する
# 補足: 日本語の別名は 日本語.py にある
from .jp_cohen_kappa import cohen_kappa

__all__ = ["cohen_kappa"]
