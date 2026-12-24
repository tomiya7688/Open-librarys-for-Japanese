# 日本語の別名を定義するモジュール
# 処理: cohen_kappa を コーエンのカッパ という名前で再公開する
# 補足: 同じ関数オブジェクトを指すため、動作は英語名と完全に同じ
from jp_cohen_kappa import cohen_kappa

# コーエンのカッパ（cohen_kappa と同一の関数）
コーエンのカッパ = cohen_kappa
