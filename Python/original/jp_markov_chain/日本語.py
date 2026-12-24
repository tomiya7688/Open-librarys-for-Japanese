# -*- coding: utf-8 -*-
# 日本語の別名を英語名と同じ関数・クラスに束ねるモジュールです。
# 別名は識別子として使えるよう、空白を _ にしています。

try:
    # パッケージとして読み込まれたとき
    from .jp_markov_chain import MarkovChain
except ImportError:
    # モジュールとして直接読み込まれたとき
    from jp_markov_chain import MarkovChain

# 日本語の別名。同じクラスを指すので、どちらを使っても結果は同じです
マルコフ連鎖 = MarkovChain
文字マルコフ連鎖 = MarkovChain

__all__ = ["マルコフ連鎖", "文字マルコフ連鎖"]
