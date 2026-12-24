# {
#   "責務": {
#     "日本語の別名": "bootstrap_ci を日本語名で公開する"
#   },
#   "補足": [
#     "ブートストラップ信頼区間は bootstrap_ci と同じ関数オブジェクトを指す",
#     "使う場合はこのディレクトリを sys.path に入れる"
#   ]
# }
from jp_bootstrap_ci import bootstrap_ci

# 日本語の別名（同じ関数オブジェクト）
ブートストラップ信頼区間 = bootstrap_ci

__all__ = ["ブートストラップ信頼区間"]
