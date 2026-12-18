"""kanji_eto の unittest。十干・十二支の規則、60 年周期、入力の検査、日本語別名を確かめる。"""

import unittest

import kanji_eto as ke
import 日本語 as alias


# {
#   "責務": {"EtoRuleTests": "十干・十二支・動物名の対応と検算例を確かめる"},
#   "処理": ["周期の境目（4 年と 3 年）を確かめる", "検算例（2026 年と 1984 年）を確かめる", "動物名の対応を確かめる"],
#   "フィールド": {}
# }
class EtoRuleTests(unittest.TestCase):
    # 十干・十二支の規則を確かめるテストクラス

    # {
    #   "責務": {"test_stem_boundaries": "十干の境目（西暦 mod 10）が設計どおりであることを確かめる"},
    #   "処理": ["4 年から 3 年までの 10 通りの年を並べる", "期待する十干と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_stem_boundaries(self):
        # 西暦 mod 10 と十干の期待される対応（4→甲 … 3→癸）
        cases = {
            2024: "甲", 2025: "乙", 2026: "丙", 2027: "丁", 2028: "戊",
            2029: "己", 2030: "庚", 2031: "辛", 2032: "壬", 2033: "癸",
        }
        for year, stem in cases.items():
            with self.subTest(year=year):
                self.assertEqual(ke.eto(year)[0], stem)

    # {
    #   "責務": {"test_branch_boundaries": "十二支の境目（西暦 mod 12）が設計どおりであることを確かめる"},
    #   "処理": ["4 年から 3 年までの 12 通りの年を並べる", "期待する十二支と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_branch_boundaries(self):
        # 西暦 mod 12 と十二支の期待される対応（4→子 … 3→亥）
        cases = {
            2020: "子", 2021: "丑", 2022: "寅", 2023: "卯", 2024: "辰", 2025: "巳",
            2026: "午", 2027: "未", 2028: "申", 2029: "酉", 2030: "戌", 2031: "亥",
        }
        for year, branch in cases.items():
            with self.subTest(year=year):
                self.assertEqual(ke.eto(year)[1], branch)

    # {
    #   "責務": {"test_example_2026": "2026 年が丙午になることを確かめる"},
    #   "処理": ["eto・eto_name・zodiac_animal の結果を比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_example_2026(self):
        # 2026 年は丙午で、動物名は うま
        self.assertEqual(ke.eto(2026), ("丙", "午"))
        self.assertEqual(ke.eto_name(2026), "丙午")
        self.assertEqual(ke.zodiac_animal(2026), "うま")

    # {
    #   "責務": {"test_example_1984": "1984 年が甲子になることを確かめる"},
    #   "処理": ["eto・eto_name・zodiac_animal の結果を比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_example_1984(self):
        # 1984 年は甲子で、動物名は ねずみ
        self.assertEqual(ke.eto(1984), ("甲", "子"))
        self.assertEqual(ke.eto_name(1984), "甲子")
        self.assertEqual(ke.zodiac_animal(1984), "ねずみ")

    # {
    #   "責務": {"test_animal_names": "十二支の動物名が 12 通りすべて設計どおりであることを確かめる"},
    #   "処理": ["西暦 mod 12 が 4〜3 の各値に対応する年を選ぶ", "期待する動物名と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_animal_names(self):
        # 十二支の順に動物名を並べた期待値（子から亥まで）
        expected = [
            "ねずみ", "うし", "とら", "うさぎ", "たつ", "へび",
            "うま", "ひつじ", "さる", "とり", "いぬ", "いのしし",
        ]
        # 2020 年（mod 12 = 4 → 子）から 12 年分を順に確かめる
        for i, animal in enumerate(expected):
            year = 2020 + i
            with self.subTest(year=year):
                self.assertEqual(ke.zodiac_animal(year), animal)

    # {
    #   "責務": {"test_first_year": "西暦 1 年が辛酉になることを確かめる"},
    #   "処理": ["西暦 1 年の干支を求める", "辛酉と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_first_year(self):
        # 西暦 1 年は辛酉（最小の受付年）
        self.assertEqual(ke.eto(1), ("辛", "酉"))


# {
#   "責務": {"CycleTests": "60 年周期と eto_name の組み立てを確かめる"},
#   "処理": ["60 年ずらしても同じ干支になることを確かめる", "eto_name が十干と十二支を続けることを確かめる"],
#   "フィールド": {}
# }
class CycleTests(unittest.TestCase):
    # 60 年周期の性質を確かめるテストクラス

    # {
    #   "責務": {"test_sixty_year_cycle": "60 年ずらした年が同じ干支になることを確かめる"},
    #   "処理": ["複数の年について eto と zodiac_animal を 60 年後と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_sixty_year_cycle(self):
        # 周期の確認に使う西暦（境目の付近と大きめの値を含む）
        for year in [1, 3, 4, 59, 60, 1984, 2026, 9999]:
            with self.subTest(year=year):
                self.assertEqual(ke.eto(year), ke.eto(year + 60))
                self.assertEqual(ke.zodiac_animal(year), ke.zodiac_animal(year + 60))

    # {
    #   "責務": {"test_eto_name_is_concatenation": "eto_name が十干と十二支を続けた文字列であることを確かめる"},
    #   "処理": ["複数の年について eto の結果を連結し、eto_name と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_eto_name_is_concatenation(self):
        # 連結を確かめる西暦
        for year in [1, 2000, 2026, 2100]:
            with self.subTest(year=year):
                stem, branch = ke.eto(year)
                self.assertEqual(ke.eto_name(year), stem + branch)


# {
#   "責務": {"InputErrorTests": "不正な入力で TypeError・ValueError が送出されることを確かめる"},
#   "処理": ["0 以下の値で ValueError を確かめる", "bool・小数・文字列で TypeError を確かめる"],
#   "フィールド": {}
# }
class InputErrorTests(unittest.TestCase):
    # 入力の検査を確かめるテストクラス

    # {
    #   "責務": {"test_zero_and_negative_raise_value_error": "0 以下の西暦が ValueError になることを確かめる"},
    #   "処理": ["0 と負の値を 3 つの公開関数に渡す", "ValueError を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_zero_and_negative_raise_value_error(self):
        # 0 以下の西暦
        for year in [0, -1, -2026]:
            for func in (ke.eto, ke.eto_name, ke.zodiac_animal):
                with self.subTest(year=year, func=func.__name__):
                    with self.assertRaises(ValueError):
                        func(year)

    # {
    #   "責務": {"test_bool_raises_type_error": "bool の値が TypeError になることを確かめる"},
    #   "処理": ["True と False を 3 つの公開関数に渡す", "TypeError を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_bool_raises_type_error(self):
        # bool は int の一種だが年としては受け付けない
        for year in [True, False]:
            for func in (ke.eto, ke.eto_name, ke.zodiac_animal):
                with self.subTest(year=year, func=func.__name__):
                    with self.assertRaises(TypeError):
                        func(year)

    # {
    #   "責務": {"test_float_raises_type_error": "小数の値が TypeError になることを確かめる"},
    #   "処理": ["整数の値に見える小数と通常の小数を渡す", "TypeError を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_float_raises_type_error(self):
        # 2026.0 も小数なので受け付けない
        for year in [2026.0, 2026.5]:
            for func in (ke.eto, ke.eto_name, ke.zodiac_animal):
                with self.subTest(year=year, func=func.__name__):
                    with self.assertRaises(TypeError):
                        func(year)

    # {
    #   "責務": {"test_other_types_raise_type_error": "文字列・None が TypeError になることを確かめる"},
    #   "処理": ["文字列と None を公開関数に渡す", "TypeError を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_other_types_raise_type_error(self):
        # 整数以外の型は受け付けない
        for year in ["2026", None]:
            with self.subTest(year=year):
                with self.assertRaises(TypeError):
                    ke.eto(year)


# {
#   "責務": {"JapaneseAliasTests": "日本語の別名が英語名と同じ関数を指すことを確かめる"},
#   "処理": ["別名の関数オブジェクトが同一であることを確かめる", "別名で結果が得られることを確かめる"],
#   "フィールド": {}
# }
class JapaneseAliasTests(unittest.TestCase):
    # 日本語別名の確認をまとめるテストクラス

    # {
    #   "責務": {"test_alias_is_same_function": "日本語別名が英語名と同じ関数オブジェクトであることを確かめる"},
    #   "処理": ["干支・干支名・十二支の動物を英語名と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_alias_is_same_function(self):
        # 別名と英語名の対応
        self.assertIs(alias.干支, ke.eto)
        self.assertIs(alias.干支名, ke.eto_name)
        self.assertIs(alias.十二支の動物, ke.zodiac_animal)

    # {
    #   "責務": {"test_alias_results": "日本語別名で 2026 年の結果が得られることを確かめる"},
    #   "処理": ["干支・干支名・十二支の動物を 2026 年で呼ぶ", "期待値と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_alias_results(self):
        # 2026 年の検算値
        self.assertEqual(alias.干支(2026), ("丙", "午"))
        self.assertEqual(alias.干支名(2026), "丙午")
        self.assertEqual(alias.十二支の動物(2026), "うま")


if __name__ == "__main__":
    unittest.main()
