# -*- coding: utf-8 -*-
# jp_markov_chain の単体テストです。
# 実行: python3 -I -m unittest discover -s Python/original/jp_markov_chain -p "test_*.py" -v

import unittest

from jp_markov_chain import MarkovChain
import 日本語

# テスト用の学習データ（同じ文字の繰り返しを含む日本語）
SAMPLE = "今日は良い天気ですね。明日も良い天気になるでしょう。今日は散歩に行きましょう。"


# {
#   "責務": "MarkovChain の生成結果と引数検証を確認する",
#   "処理": "同じ seed の再現性、学習文字のみの生成、不正引数の例外、遷移がない場合の停止、再学習の置き換え、日本語の別名を検査する",
#   "引数": "なし（unittest の TestCase）",
#   "戻り値": "なし",
#   "副作用": "なし",
#   "エラー": "アサーション失敗で unittest が報告する",
#   "補足": "テストは学習データと seed を固定して決定的に動く"
# }
class TestMarkovChain(unittest.TestCase):

    # {
    #   "責務": "同じ条件で2回生成して同じ文字列になることを確認する",
    #   "処理": "同じ seed・同じ学習データ・同じ引数で generate を2回呼び、比較する。別インスタンスでも同じことを確認する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "副作用": "なし",
    #   "エラー": "不一致なら AssertionError",
    #   "補足": "seed が違うと結果が変わることも確認する"
    # }
    def test_same_seed_gives_same_output(self):
        a = MarkovChain(order=2, seed=7)
        a.fit(SAMPLE)
        first = a.generate(40)
        self.assertEqual(first, a.generate(40))

        b = MarkovChain(order=2, seed=7)
        b.fit(SAMPLE)
        self.assertEqual(first, b.generate(40))

        c = MarkovChain(order=2, seed=8)
        c.fit(SAMPLE)
        self.assertNotEqual(first, c.generate(40))

    # {
    #   "責務": "生成文字がすべて学習データの文字であることを確認する",
    #   "処理": "複数の seed と order で生成し、学習データに含まれない文字がないことを検査する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "副作用": "なし",
    #   "エラー": "学習データにない文字があれば AssertionError",
    #   "補足": "開始文字列も学習データの先頭なので対象に含まれる"
    # }
    def test_generated_chars_come_from_training_text(self):
        allowed = set(SAMPLE)
        for order in (1, 2, 3):
            for seed in range(5):
                model = MarkovChain(order=order, seed=seed)
                model.fit(SAMPLE)
                text = model.generate(60)
                self.assertTrue(set(text) <= allowed, text)

    # {
    #   "責務": "長さの指定と開始文字列の扱いを確認する",
    #   "処理": "length が 0 なら空文字、結果は length 以内、指定の start で始まり、start が length より長いときは切り詰めることを検査する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "副作用": "なし",
    #   "エラー": "不一致なら AssertionError",
    #   "補足": "開始文字列は学習データの文脈を使う"
    # }
    def test_length_and_start(self):
        model = MarkovChain(order=2, seed=1)
        model.fit(SAMPLE)
        self.assertEqual(model.generate(0), "")
        self.assertLessEqual(len(model.generate(10)), 10)
        self.assertTrue(model.generate(12, start="今日").startswith("今日"))
        self.assertEqual(model.generate(1, start="今日"), "今")

    # {
    #   "責務": "遷移先がない文脈に当たったら、そこまでの文字列で止まることを確認する",
    #   "処理": "order 1 で 'abc' を学習し、末尾の 'c' には遷移がないので 'abc' で止まることを検査する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "副作用": "なし",
    #   "エラー": "不一致なら AssertionError",
    #   "補足": "例外にはならず、長さの指定より短い結果になる"
    # }
    def test_stops_at_dead_end(self):
        model = MarkovChain(order=1, seed=0)
        model.fit("abc")
        self.assertEqual(model.generate(10, start="a"), "abc")
        # 学習データにない開始文脈は、開始文字列だけを返す
        self.assertEqual(model.generate(10, start="xy"), "xy")

    # {
    #   "責務": "不正な引数が例外になることを確認する",
    #   "処理": "order 0、order 負数、未学習の generate、負の length、int でない引数などを検査する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "副作用": "なし",
    #   "エラー": "期待する例外が出ないと AssertionError",
    #   "補足": "order・length の範囲外は ValueError、型違いは TypeError"
    # }
    def test_invalid_arguments_raise(self):
        with self.assertRaises(ValueError):
            MarkovChain(order=0)
        with self.assertRaises(ValueError):
            MarkovChain(order=-1)
        with self.assertRaises(TypeError):
            MarkovChain(order="2")
        with self.assertRaises(TypeError):
            MarkovChain(order=True)
        with self.assertRaises(TypeError):
            MarkovChain(seed=1.5)

        # 学習していないモデルは生成できない
        with self.assertRaises(ValueError):
            MarkovChain().generate(5)

        model = MarkovChain()
        model.fit(SAMPLE)
        with self.assertRaises(ValueError):
            model.generate(-1)
        with self.assertRaises(TypeError):
            model.generate("5")
        with self.assertRaises(ValueError):
            model.generate(5, start="今")  # order 2 に対して短すぎる
        with self.assertRaises(TypeError):
            model.fit(123)

    # {
    #   "責務": "fit を呼ぶたびに学習結果が置き換わることを確認する",
    #   "処理": "'aaaa' を学習後に 'bbbb' で再学習し、生成結果に 'a' が出ないことを検査する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "副作用": "なし",
    #   "エラー": "不一致なら AssertionError",
    #   "補足": "前の学習結果は残らない"
    # }
    def test_refit_replaces_previous_counts(self):
        model = MarkovChain(order=1, seed=0)
        model.fit("aaaa")
        model.fit("bbbb")
        self.assertEqual(model.generate(4, start="b"), "bbbb")
        self.assertNotIn("a", model.generate(10, start="b"))

    # {
    #   "責務": "日本語の別名が同じクラスを指すことを確認する",
    #   "処理": "日本語.py の別名の is 比較と、別名で作ったモデルの生成結果を検査する",
    #   "引数": "なし",
    #   "戻り値": "なし",
    #   "副作用": "なし",
    #   "エラー": "不一致なら AssertionError",
    #   "補足": "別名は英語名と同じ関数・クラスに束ねている"
    # }
    def test_japanese_alias_is_same_class(self):
        self.assertIs(日本語.マルコフ連鎖, MarkovChain)
        self.assertIs(日本語.文字マルコフ連鎖, MarkovChain)
        model = 日本語.マルコフ連鎖(order=2, seed=7)
        model.fit(SAMPLE)
        expected = MarkovChain(order=2, seed=7)
        expected.fit(SAMPLE)
        self.assertEqual(model.generate(30), expected.generate(30))


if __name__ == "__main__":
    unittest.main()
