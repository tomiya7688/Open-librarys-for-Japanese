# -*- coding: utf-8 -*-
# 文字 n-gram のマルコフ連鎖ライブラリ本体です。
# 出典: Shannon (1948) の文字単位のマルコフ連鎖の考え方。
# 乱数は固定 seed から作る決定的な列を使います。

import random

__all__ = ["MarkovChain"]


# {
#   "責務": "文字 n-gram のマルコフ連鎖を学習し、固定 seed で文字列を生成する",
#   "処理": "fit で文脈ごとの次文字の出現数を数え、generate で重み付きの乱数選択を繰り返す",
#   "引数": {
#     "order": "文脈の長さ（文字数）。1 以上の int",
#     "seed": "乱数の種。int"
#   },
#   "戻り値": "なし（インスタンスを作る）",
#   "副作用": "インスタンスの状態（order・seed）を保持する",
#   "エラー": {
#     "ValueError": "order が 1 未満のとき",
#     "TypeError": "order または seed が int でないとき"
#   },
#   "補足": "出典の手法の説明から自前で実装した。既存の実装コードは参照していない"
# }
class MarkovChain:
    # 文脈ごとの次文字の数え上げ・生成の状態を持つクラスです。

    # {
    #   "責務": "モデルを初期化し、設定値を検証する",
    #   "処理": "order と seed の型と範囲を確認し、学習前の状態を作る",
    #   "引数": {
    #     "order": "文脈の長さ。既定値 2",
    #     "seed": "乱数の種。既定値 0"
    #   },
    #   "戻り値": "なし",
    #   "副作用": "self._order・self._seed・学習前の内部状態を設定する",
    #   "エラー": {
    #     "ValueError": "order が 1 未満のとき",
    #     "TypeError": "order または seed が int でないとき（bool も不可）"
    #   },
    #   "補足": "学習前は _fitted が False で、generate は ValueError になる"
    # }
    def __init__(self, order=2, seed=0):
        # bool は int の一種なので、型の判定から除外する
        if isinstance(order, bool) or not isinstance(order, int):
            raise TypeError("order は int で指定してください")
        if isinstance(seed, bool) or not isinstance(seed, int):
            raise TypeError("seed は int で指定してください")
        if order < 1:
            raise ValueError("order は 1 以上で指定してください")
        self._order = order
        self._seed = seed
        # 文脈 -> {次文字: 出現数} の辞書
        self._counts = {}
        # 生成の開始文脈（学習データの先頭 order 文字）。短すぎる場合は None
        self._start = None
        # fit を一度でも呼んだかどうか
        self._fitted = False

    # {
    #   "責務": "学習テキストから文脈ごとの次文字の出現数を数える",
    #   "処理": "先頭から order 文字ずつ文脈を取り、直後の1文字の出現数を加算する。前回の学習結果は捨てる",
    #   "引数": {
    #     "text": "学習に使う文字列。str"
    #   },
    #   "戻り値": "None",
    #   "副作用": "_counts・_start・_fitted を置き換える。呼ぶたびに前の学習結果は消える",
    #   "エラー": {
    #     "TypeError": "text が str でないとき"
    #   },
    #   "補足": "text が order 文字以下の場合は遷移が作られず、生成は開始文脈のみになる"
    # }
    def fit(self, text):
        if not isinstance(text, str):
            raise TypeError("text は str で指定してください")
        order = self._order
        counts = {}
        # 文脈の末尾の次の文字がある位置まで、1文字ずつ進めて数える
        for i in range(len(text) - order):
            context = text[i:i + order]
            following = text[i + order]
            bucket = counts.setdefault(context, {})
            bucket[following] = bucket.get(following, 0) + 1
        self._counts = counts
        # 学習データの先頭 order 文字を、生成の既定の開始文脈にする
        self._start = text[:order] if len(text) >= order else None
        self._fitted = True

    # {
    #   "責務": "学習済みモデルから指定の文字数の文字列を生成する",
    #   "処理": "開始文脈から、末尾 order 文字に対応する次文字を重み付きで選ぶ操作を length まで繰り返す。遷移先がない文脈に当たったら止める。乱数は呼び出しごとに seed から作り直す",
    #   "引数": {
    #     "length": "出力する最大の文字数。0 以上の int",
    #     "start": "開始文字列。省略時は学習データの先頭 order 文字。指定時は order 文字以上の str"
    #   },
    #   "戻り値": "生成した文字列。先頭は開始文字列で、length 文字以内",
    #   "副作用": "なし（モデルの状態は変えない）",
    #   "エラー": {
    #     "ValueError": "未学習のとき、length が 0 未満のとき、start が order 文字未満のとき",
    #     "TypeError": "length が int でないとき、start が str でないとき"
    #   },
    #   "補足": "同じ seed と同じ学習データなら同じ結果になる。開始文脈が学習データにない場合は開始文字列だけを返す"
    # }
    def generate(self, length, start=None):
        if not self._fitted:
            raise ValueError("先に fit で学習してください")
        if isinstance(length, bool) or not isinstance(length, int):
            raise TypeError("length は int で指定してください")
        if length < 0:
            raise ValueError("length は 0 以上で指定してください")
        if start is None:
            start = self._start
            # 学習データが order 文字未満のときは生成する文字がない
            if start is None:
                return ""
        else:
            if not isinstance(start, str):
                raise TypeError("start は str で指定してください")
            if len(start) < self._order:
                raise ValueError("start は order 文字以上で指定してください")

        # 生成のたびに同じ seed から始めるので、結果は呼び出し順に依存しない
        rng = random.Random(self._seed)
        result = start
        order = self._order
        # 長さに届くまで、末尾の文脈から次の1文字を選んで連結する
        while len(result) < length:
            context = result[-order:]
            choices = self._counts.get(context)
            # 遷移先がない文脈に当たったら、そこまでの文字列で止める
            if not choices:
                break
            result += self._choose(choices, rng)
        return result[:length]

    # {
    #   "責務": "次文字の出現数に比例した重みで1文字を選ぶ",
    #   "処理": "候補を文字順に並べ、累積の出現数の範囲に乱数の位置が入る文字を返す",
    #   "引数": {
    #     "choices": "次文字 -> 出現数 の辞書。空でないこと",
    #     "rng": "random.Random のインスタンス"
    #   },
    #   "戻り値": "選ばれた1文字の str",
    #   "副作用": "rng の内部状態を1回進める",
    #   "エラー": "なし（呼び出し元が空の辞書を渡さないこと）",
    #   "補足": "文字順に並べるので、辞書の挿入順に依存せず決定的になる"
    # }
    @staticmethod
    def _choose(choices, rng):
        total = sum(choices.values())
        pick = rng.randrange(total)
        # 文字順に累積し、乱数の位置を含む文字を選ぶ
        accumulated = 0
        for char in sorted(choices):
            accumulated += choices[char]
            if pick < accumulated:
                return char
        # ここには到達しない（pick は total 未満）
        return sorted(choices)[-1]
