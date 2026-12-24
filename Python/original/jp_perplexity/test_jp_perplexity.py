# jp_perplexity の単体テスト。
# 実行: python3 -I -m unittest discover -s Python/original/jp_perplexity -p "test_*.py" -v
import importlib
import math
import unittest

# discover の -s で、このフォルダが sys.path に入るため直接 import できる
from jp_perplexity import PerplexityModel


# {
#   "責務": { "PerplexityModelTest": "学習と perplexity 計算の結果と例外を確かめる" },
#   "処理": ["手計算の値と比べる", "同じ文章と無関係な文章を比べる", "引数の例外を確かめる"]
# }
class PerplexityModelTest(unittest.TestCase):
    # {
    #   "責務": { "test_hand_calculated_order2": "order 2 で手計算と一致することを確かめる" },
    #   "処理": ["学習文 ab で学習する", "評価文 ab の perplexity が 1.5 になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_hand_calculated_order2(self):
        # 文脈 文頭 で a が 1 回、文脈 a で b が 1 回。V = 2、alpha = 1
        # p(a|文頭) = 2/3、p(b|a) = 2/3、perplexity = 1/(2/3) = 1.5
        model = PerplexityModel(order=2, alpha=1.0)
        model.fit("ab")
        self.assertAlmostEqual(model.perplexity("ab"), 1.5, places=12)

    # {
    #   "責務": { "test_hand_calculated_unseen_char": "未出現の文字の確率が手計算と一致することを確かめる" },
    #   "処理": ["学習文 ab で学習する", "評価文 b を文頭から評価する", "perplexity が 3 になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_hand_calculated_unseen_char(self):
        # p(b|文頭) = (0 + 1) / (1 + 1 * 2) = 1/3 なので perplexity は 3
        model = PerplexityModel(order=2, alpha=1.0)
        model.fit("ab")
        self.assertAlmostEqual(model.perplexity("b"), 3.0, places=12)

    # {
    #   "責務": { "test_hand_calculated_two_steps": "2 文字の評価が幾何平均として手計算と一致することを確かめる" },
    #   "処理": ["学習文 ab で学習する", "評価文 aa の perplexity が 3/√2 になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_hand_calculated_two_steps(self):
        # p(a|文頭) = 2/3、p(a|a) = (0 + 1)/(1 + 2) = 1/3
        # perplexity = (2/9)^(-1/2) = 3/√2
        model = PerplexityModel(order=2, alpha=1.0)
        model.fit("ab")
        self.assertAlmostEqual(model.perplexity("aa"), 3 / math.sqrt(2), places=12)

    # {
    #   "責務": { "test_hand_calculated_order1": "order 1 で手計算と一致することを確かめる" },
    #   "処理": ["学習文 aab で学習する", "評価文 a の perplexity が 5/3 になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_hand_calculated_order1(self):
        # a は 2 回、b は 1 回、合計 3。V = 2。p(a) = (2 + 1) / (3 + 2) = 3/5
        model = PerplexityModel(order=1, alpha=1.0)
        model.fit("aab")
        self.assertAlmostEqual(model.perplexity("a"), 5 / 3, places=12)

    # {
    #   "責務": { "test_out_of_vocab_char": "語彙外の文字が未出現の文字 1 つ分の確率になることを確かめる" },
    #   "処理": ["学習文 ab で学習する", "語彙外の c を含む評価文 c を評価する", "perplexity が 3 になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_out_of_vocab_char(self):
        # p(c|文頭) = alpha / (1 + alpha * 2) = 1/3 なので perplexity は 3
        model = PerplexityModel(order=2, alpha=1.0)
        model.fit("ab")
        self.assertAlmostEqual(model.perplexity("c"), 3.0, places=12)

    # {
    #   "責務": { "test_same_text_is_lower_than_unrelated": "同じ文章の perplexity が無関係な文章より小さいことを確かめる" },
    #   "処理": ["文章で学習する", "同じ文章と無関係な文章を評価する", "同じ文章の方が小さいことを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_same_text_is_lower_than_unrelated(self):
        text = "吾輩は猫である。名前はまだ無い。どこで生れたかとんと見当がつかぬ。"
        model = PerplexityModel(order=2, alpha=1.0)
        model.fit(text)
        same = model.perplexity(text)
        unrelated = model.perplexity("今日は晴れて、海へ遊びに行きました。")
        self.assertLess(same, unrelated)

    # {
    #   "責務": { "test_refit_replaces_model": "fit の再呼び出しで前の学習内容が捨てられることを確かめる" },
    #   "処理": ["ab で学習してから aa で学習し直す", "b の perplexity が語彙 a だけの値 2 になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_refit_replaces_model(self):
        # 2 回目の学習の語彙は a だけ（V = 1）。文頭の合計は 1 なので
        # b は語彙外として p = alpha / (1 + alpha * 1) = 1/2 となり perplexity は 2
        # （前の学習の b の出現が残っていれば、この値にはならない）
        model = PerplexityModel(order=2, alpha=1.0)
        model.fit("ab")
        model.fit("aa")
        self.assertAlmostEqual(model.perplexity("b"), 2.0, places=12)

    # {
    #   "責務": { "test_order_and_alpha_are_checked": "order と alpha の型と範囲の例外を確かめる" },
    #   "処理": ["範囲外の値で ValueError になることを確かめる", "型違いで TypeError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_order_and_alpha_are_checked(self):
        with self.assertRaises(ValueError):
            PerplexityModel(order=0)
        with self.assertRaises(ValueError):
            PerplexityModel(order=-1)
        with self.assertRaises(ValueError):
            PerplexityModel(alpha=0.0)
        with self.assertRaises(ValueError):
            PerplexityModel(alpha=-1.0)
        with self.assertRaises(ValueError):
            PerplexityModel(alpha=float("nan"))
        with self.assertRaises(ValueError):
            PerplexityModel(alpha=float("inf"))
        with self.assertRaises(TypeError):
            PerplexityModel(order="2")
        with self.assertRaises(TypeError):
            PerplexityModel(order=2.0)
        with self.assertRaises(TypeError):
            PerplexityModel(order=True)
        with self.assertRaises(TypeError):
            PerplexityModel(alpha="1.0")
        with self.assertRaises(TypeError):
            PerplexityModel(alpha=True)

    # {
    #   "責務": { "test_untrained_perplexity_raises": "未学習のモデルで perplexity を呼ぶと ValueError になることを確かめる" },
    #   "処理": ["学習せずに perplexity を呼ぶ", "ValueError を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_untrained_perplexity_raises(self):
        model = PerplexityModel()
        with self.assertRaises(ValueError):
            model.perplexity("ab")

    # {
    #   "責務": { "test_empty_text_raises": "空の学習文と空の評価文が ValueError になることを確かめる" },
    #   "処理": ["空の文字列で fit する", "学習済みのモデルで空の文字列を評価する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_empty_text_raises(self):
        model = PerplexityModel()
        with self.assertRaises(ValueError):
            model.fit("")
        model.fit("ab")
        with self.assertRaises(ValueError):
            model.perplexity("")

    # {
    #   "責務": { "test_text_type_is_checked": "text の型違いが TypeError になることを確かめる" },
    #   "処理": ["fit に数値を渡す", "学習済みのモデルで perplexity に数値を渡す"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_text_type_is_checked(self):
        model = PerplexityModel()
        with self.assertRaises(TypeError):
            model.fit(123)
        model.fit("ab")
        with self.assertRaises(TypeError):
            model.perplexity(None)


# {
#   "責務": { "JapaneseAliasTest": "日本語の別名が英語名と同じクラス・メソッドを指すことを確かめる" },
#   "処理": ["日本語.py を読み込む", "別名と英語名の同一性を確かめる", "別名で学習と評価ができることを確かめる"]
# }
class JapaneseAliasTest(unittest.TestCase):
    # {
    #   "責務": { "test_aliases_point_to_same_objects": "別名が英語名と同じ対象を指すことを確かめる" },
    #   "処理": ["日本語.py を読み込む", "クラスと関数の同一性を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_aliases_point_to_same_objects(self):
        ja = importlib.import_module("日本語")
        self.assertIs(ja.パープレキシティ_モデル, PerplexityModel)
        self.assertIs(PerplexityModel.学習, PerplexityModel.fit)
        self.assertIs(PerplexityModel.複雑さ, PerplexityModel.perplexity)

    # {
    #   "責務": { "test_alias_gives_same_value": "別名で求めた perplexity が英語名と一致することを確かめる" },
    #   "処理": ["日本語の別名で学習する", "英語名で評価した値と一致することを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_alias_gives_same_value(self):
        ja = importlib.import_module("日本語")
        model = ja.パープレキシティ_モデル(order=2, alpha=1.0)
        model.学習("ab")
        self.assertAlmostEqual(model.複雑さ("ab"), 1.5, places=12)


if __name__ == "__main__":
    unittest.main()
