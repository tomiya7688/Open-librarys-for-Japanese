"""jp_prefecture の単体テスト（unittest）。

期待値は、設計書（docs/libraries/jp-prefecture.md）の規則と JIS X 0401 の表から書いた値だけを使う。
"""

import dataclasses
import re
import unittest

from jp_prefecture import Prefecture, all_prefectures, from_code, from_name, region_of
import 日本語

# 地方区分の 9 区分（設計書の通り）
REGIONS = ("北海道", "東北", "関東", "中部", "近畿", "中国", "四国", "九州", "沖縄")


class TestFromCode(unittest.TestCase):
    """from_code（JIS コードから都道府県を引く）のテスト。"""

    def test_representative_codes(self):
        # 01 は北海道、13 は東京都、47 は沖縄県
        self.assertEqual(from_code(1).name, "北海道")
        self.assertEqual(from_code(13).name, "東京都")
        self.assertEqual(from_code(47).name, "沖縄県")

    def test_boundary_codes(self):
        # 境目の 1 と 47 は範囲に入る。2 と 46 の隣も正しい
        self.assertEqual(from_code(1).code, 1)
        self.assertEqual(from_code(2).name, "青森県")
        self.assertEqual(from_code(46).name, "鹿児島県")
        self.assertEqual(from_code(47).code, 47)

    def test_two_digit_strings(self):
        # 2 桁の数字文字列も同じ都道府県になる
        self.assertEqual(from_code("01").name, "北海道")
        self.assertEqual(from_code("13").name, "東京都")
        self.assertEqual(from_code("47").name, "沖縄県")
        self.assertEqual(from_code("01"), from_code(1))

    def test_full_width_digits_are_normalized(self):
        # 全角数字は NFKC で半角になり、同じ都道府県になる
        self.assertEqual(from_code("１３").name, "東京都")

    def test_out_of_range_integers_raise_value_error(self):
        # 0 と 48 は範囲外
        with self.assertRaises(ValueError):
            from_code(0)
        with self.assertRaises(ValueError):
            from_code(48)
        with self.assertRaises(ValueError):
            from_code(-1)

    def test_invalid_strings_raise_value_error(self):
        # "00" "48" は 2 桁だが範囲外
        with self.assertRaises(ValueError):
            from_code("00")
        with self.assertRaises(ValueError):
            from_code("48")
        # 1 桁・3 桁・空・数字でない文字列は 2 桁の数字ではない
        for text in ("1", "001", "", "ab", "0１ ", " 01", "01 ", "1.0"):
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    from_code(text)

    def test_wrong_types_raise_type_error(self):
        # 小数・None・リストなどは型が違う
        for value in (1.0, None, [1], (13,), b"01"):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    from_code(value)

    def test_bool_raises_type_error(self):
        # bool は int の一種だが、コードとしては受け付けない
        with self.assertRaises(TypeError):
            from_code(True)
        with self.assertRaises(TypeError):
            from_code(False)


class TestFromName(unittest.TestCase):
    """from_name（都道府県名から都道府県を引く）のテスト。"""

    def test_tokyo_spellings_are_the_same(self):
        # 「東京」「東京都」「とうきょう」「トウキョウ」は同じ都道府県（13）
        for text in ("東京", "東京都", "とうきょう", "トウキョウ", "とうきょうと"):
            with self.subTest(text=text):
                self.assertEqual(from_name(text).code, 13)

    def test_suffix_is_optional_for_other_prefectures(self):
        # 「都」「府」「県」の有無は区別しない
        self.assertEqual(from_name("京都").code, 26)
        self.assertEqual(from_name("京都府").code, 26)
        self.assertEqual(from_name("きょうと").code, 26)
        self.assertEqual(from_name("大阪").code, 27)
        self.assertEqual(from_name("大阪府").code, 27)
        self.assertEqual(from_name("愛知県").code, 23)
        self.assertEqual(from_name("愛知").code, 23)
        self.assertEqual(from_name("あいち").code, 23)

    def test_full_names_and_short_names_for_all(self):
        # 全 47 件について、都道府県名・短い名前・ふりがなのどれでも同じ都道府県になる
        for p in all_prefectures():
            with self.subTest(code=p.code):
                self.assertEqual(from_name(p.name), p)
                self.assertEqual(from_name(p.short_name), p)
                self.assertEqual(from_name(p.kana), p)

    def test_hokkaido_accepts_only_its_name(self):
        # 北海道は「北海道」「ほっかいどう」だけを受け付ける
        self.assertEqual(from_name("北海道").code, 1)
        self.assertEqual(from_name("ほっかいどう").code, 1)
        # 「北海」など語の一部は北海道にならない
        for text in ("北海", "北", "道", "北海道府", "ほっかいど"):
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    from_name(text)

    def test_katakana_reading_is_accepted(self):
        # カタカナ入力は平仮名に直して比べる
        self.assertEqual(from_name("トウキョウ").code, 13)
        self.assertEqual(from_name("オオサカ").code, 27)
        self.assertEqual(from_name("ホッカイドウ").code, 1)
        self.assertEqual(from_name("オキナワケン").code, 47)

    def test_half_width_katakana_is_normalized(self):
        # 半角カナは NFKC で全角になり、同じ都道府県になる
        self.assertEqual(from_name("ﾄｳｷｮｳ").code, 13)

    def test_full_width_spaces_and_spaces_are_stripped(self):
        # 前後の空白（半角・全角）は取り除いてから比べる
        self.assertEqual(from_name("  東京都  ").code, 13)
        self.assertEqual(from_name("\u3000東京\u3000").code, 13)
        self.assertEqual(from_name(" とうきょう ").code, 13)

    def test_unknown_names_raise_value_error(self):
        # 存在しない名前・空・空白だけは ValueError
        for text in ("", "   ", "\u3000", "東京市", "不明", "アメリカ", "東京都区"):
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    from_name(text)

    def test_non_string_raises_type_error(self):
        # 文字列以外は TypeError
        for value in (13, None, ["東京"], b"tokyo", 1.5):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    from_name(value)


class TestAllPrefectures(unittest.TestCase):
    """all_prefectures（全 47 件のリスト）のテスト。"""

    def test_returns_47_items(self):
        # 47 件で、すべて Prefecture
        prefectures = all_prefectures()
        self.assertEqual(len(prefectures), 47)
        for p in prefectures:
            self.assertIsInstance(p, Prefecture)

    def test_codes_are_1_to_47_in_order_without_duplicates(self):
        # コードは 1〜47 の順で、重複がない
        codes = [p.code for p in all_prefectures()]
        self.assertEqual(codes, list(range(1, 48)))
        self.assertEqual(len(set(codes)), 47)

    def test_names_are_unique(self):
        # 都道府県名・短い名前・ふりがなは、それぞれ重複しない
        prefectures = all_prefectures()
        self.assertEqual(len({p.name for p in prefectures}), 47)
        self.assertEqual(len({p.short_name for p in prefectures}), 47)
        self.assertEqual(len({p.kana for p in prefectures}), 47)

    def test_returned_list_is_a_copy(self):
        # 返したリストを変えても、次の呼び出しの結果は変わらない
        prefectures = all_prefectures()
        prefectures.clear()
        self.assertEqual(len(all_prefectures()), 47)

    def test_kana_is_hiragana_only(self):
        # ふりがなは平仮名（と小さい文字など、カタカナ以外の範囲）だけで書く
        for p in all_prefectures():
            with self.subTest(code=p.code):
                self.assertTrue(re.fullmatch(r"[\u3041-\u3096]+", p.kana), p.kana)

    def test_known_entries(self):
        # 代表的な行の中身を確かめる（JIS コード・名称・短い名前・ふりがな・地方区分）
        p = from_code(13)
        self.assertEqual(p.name, "東京都")
        self.assertEqual(p.short_name, "東京")
        self.assertEqual(p.kana, "とうきょうと")
        self.assertEqual(p.region, "関東")
        p = from_code(26)
        self.assertEqual((p.name, p.short_name, p.kana), ("京都府", "京都", "きょうとふ"))
        p = from_code(1)
        self.assertEqual((p.name, p.short_name, p.kana), ("北海道", "北海道", "ほっかいどう"))


class TestRegionOf(unittest.TestCase):
    """region_of（地方区分）のテスト。"""

    def test_nine_regions_are_used(self):
        # 地方区分は設計書の 9 区分だけを使い、すべて使われる
        used = {region_of(p) for p in all_prefectures()}
        self.assertEqual(used, set(REGIONS))

    def test_region_of_samples(self):
        # 北海道は単独の区分。境目の県も正しい区分になる
        self.assertEqual(region_of(from_code(1)), "北海道")
        self.assertEqual(region_of(from_name("青森")), "東北")
        self.assertEqual(region_of(from_name("福島")), "東北")
        self.assertEqual(region_of(from_name("茨城")), "関東")
        self.assertEqual(region_of(from_name("神奈川")), "関東")
        self.assertEqual(region_of(from_name("新潟")), "中部")
        self.assertEqual(region_of(from_name("愛知")), "中部")
        self.assertEqual(region_of(from_name("三重")), "近畿")
        self.assertEqual(region_of(from_name("和歌山")), "近畿")
        self.assertEqual(region_of(from_name("鳥取")), "中国")
        self.assertEqual(region_of(from_name("山口")), "中国")
        self.assertEqual(region_of(from_name("徳島")), "四国")
        self.assertEqual(region_of(from_name("高知")), "四国")
        self.assertEqual(region_of(from_name("福岡")), "九州")
        self.assertEqual(region_of(from_name("鹿児島")), "九州")
        self.assertEqual(region_of(from_name("沖縄")), "沖縄")

    def test_region_counts(self):
        # 地方ごとの件数（北海道 1・東北 6・関東 7・中部 9・近畿 7・中国 5・四国 4・九州 7・沖縄 1）
        counts = {}
        for p in all_prefectures():
            counts[p.region] = counts.get(p.region, 0) + 1
        self.assertEqual(
            counts,
            {"北海道": 1, "東北": 6, "関東": 7, "中部": 9, "近畿": 7,
             "中国": 5, "四国": 4, "九州": 7, "沖縄": 1},
        )

    def test_non_prefecture_raises_type_error(self):
        # Prefecture 以外は TypeError
        with self.assertRaises(TypeError):
            region_of("東京都")
        with self.assertRaises(TypeError):
            region_of(13)


class TestPrefectureDataclass(unittest.TestCase):
    """Prefecture（frozen の dataclass）のテスト。"""

    def test_fields(self):
        # フィールドは code・name・short_name・kana・region の 5 つ
        names = [f.name for f in dataclasses.fields(Prefecture)]
        self.assertEqual(names, ["code", "name", "short_name", "kana", "region"])

    def test_is_frozen(self):
        # 生成後に値を変えられない
        p = from_code(13)
        with self.assertRaises(dataclasses.FrozenInstanceError):
            p.name = "大阪府"

    def test_equality_by_value(self):
        # 同じ値なら等しい
        self.assertEqual(from_code(13), from_name("東京"))


class TestJapaneseAliases(unittest.TestCase):
    """日本語.py の別名が英語名と同じ関数を指すことのテスト。"""

    def test_aliases_point_to_same_functions(self):
        # 4 つの別名は、英語名と同じ関数オブジェクト
        self.assertIs(日本語.コードから, from_code)
        self.assertIs(日本語.名前から, from_name)
        self.assertIs(日本語.全都道府県, all_prefectures)
        self.assertIs(日本語.地方区分, region_of)

    def test_aliases_work(self):
        # 別名での呼び出し結果が英語名と同じ
        self.assertEqual(日本語.コードから(13), from_code(13))
        self.assertEqual(日本語.名前から("東京"), from_name("東京"))
        self.assertEqual(日本語.全都道府県(), all_prefectures())
        self.assertEqual(日本語.地方区分(from_code(1)), "北海道")


if __name__ == "__main__":
    unittest.main()
