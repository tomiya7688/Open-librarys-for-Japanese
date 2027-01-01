# {
#   "責務": "英語名 cliffs_delta の日本語の別名を提供する",
#   "処理": "パッケージ内の相対 import を試し、失敗したらモジュール直下の import に切り替えて cliffs_delta を取り込む",
#   "引数": "なし",
#   "戻り値": "なし（クリフのデルタ を公開する）",
#   "エラー": "どちらの import も失敗した場合は ImportError を送出する",
#   "補足": "テストを discover で直接実行する時はパッケージ外として読み込まれるため、直下の import を使う"
# }
try:
    from .jp_cliffs_delta import cliffs_delta
except ImportError:
    from jp_cliffs_delta import cliffs_delta

__all__ = ["クリフのデルタ"]

# {
#   "責務": "日本語の別名 クリフのデルタ を cliffs_delta と同じ関数として定義する",
#   "処理": "cliffs_delta を別の名前で束縛する。新しい関数は作らない",
#   "引数": "なし（呼び出し時の引数は cliffs_delta と同じ x, y）",
#   "戻り値": "cliffs_delta の戻り値と同じ浮動小数点数",
#   "エラー": "cliffs_delta と同じ（TypeError・ValueError）",
#   "補足": "別名であり、同じ関数オブジェクトを指す"
# }
クリフのデルタ = cliffs_delta
