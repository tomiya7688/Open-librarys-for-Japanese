"""jp_csv_encoding の unittest。文字コードの判定、読み込み、入力の検査を確かめる。

ファイルは tempfile の一時フォルダに作り、リポジトリ内には残さない。
"""

import pathlib
import tempfile
import unittest

import jp_csv_encoding as jce
import 日本語 as alias

# 判定に使う先頭のバイト数（1 MiB）
LIMIT = 1048576

# UTF-8 の BOM
BOM = b"\xef\xbb\xbf"


# {
#   "責務": {"EncodingTestBase": "一時フォルダにテスト用ファイルを作る共通の処理を提供する"},
#   "フィールド": {"tmp_dir": "テスト用の一時フォルダ（テストごとに作り直す）"},
#   "処理": ["一時フォルダを作る", "テスト後に一時フォルダを削除する", "バイト列をファイルとして書く補助を提供する"]
# }
class EncodingTestBase(unittest.TestCase):
    # ファイルを作るテストの土台

    # {
    #   "責務": {"setUp": "テストごとに一時フォルダを作る"},
    #   "処理": ["TemporaryDirectory を作る", "フォルダのパスを保持する"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def setUp(self):
        # 各テストで独立したフォルダを使う
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp_dir = pathlib.Path(self._tmp.name)

    # {
    #   "責務": {"tearDown": "テスト後に一時フォルダを削除する"},
    #   "処理": ["TemporaryDirectory を閉じて削除する"],
    #   "引数": {},
    #   "戻り値": [],
    #   "副作用": {"一時フォルダ": "中身ごと削除する"}
    # }
    def tearDown(self):
        # 作ったファイルを残さないため、フォルダごと消す
        self._tmp.cleanup()

    # {
    #   "責務": {"write": "バイト列を一時フォルダのファイルに書き、そのパスを返す"},
    #   "処理": ["ファイルのパスを組み立てる", "バイト列をバイナリで書く", "パスを返す"],
    #   "引数": {
    #     "name": "ファイル名",
    #     "data": "書き込むバイト列"
    #   },
    #   "戻り値": {"path": "書いたファイルのパス（pathlib.Path）"},
    #   "副作用": {"一時フォルダ": "ファイルを 1 つ作る"}
    # }
    def write(self, name, data):
        # テスト用のファイルを作る
        path = self.tmp_dir / name
        path.write_bytes(data)
        return path


# {
#   "責務": {"DetectEncodingTests": "detect_encoding の判定規則を確かめる"},
#   "処理": ["BOM・UTF-8・CP932 を判定する", "先頭 1 MiB の範囲を確かめる", "判定できない入力と型の誤りを確かめる"],
#   "フィールド": {}
# }
class DetectEncodingTests(unittest.TestCase):
    # 判定関数のテストをまとめる

    # {
    #   "責務": {"test_utf8_bom_is_utf8_sig": "BOM 付き UTF-8 を utf-8-sig と判定することを確かめる"},
    #   "処理": ["BOM と UTF-8 の本文を作る", "detect_encoding の結果を期待値と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_utf8_bom_is_utf8_sig(self):
        data = BOM + "名前,値\nソフト～,ABC\n".encode("utf-8")
        self.assertEqual(jce.detect_encoding(data), "utf-8-sig")

    # {
    #   "責務": {"test_utf8_without_bom_is_utf8": "BOM の無い UTF-8 を utf-8 と判定することを確かめる"},
    #   "処理": ["UTF-8 の本文（日本語と ASCII）を作る", "detect_encoding の結果を期待値と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_utf8_without_bom_is_utf8(self):
        data = "名前,値\nソフト～,ABC\n".encode("utf-8")
        self.assertEqual(jce.detect_encoding(data), "utf-8")

    # {
    #   "責務": {"test_ascii_is_utf8": "ASCII だけの入力と空の入力を utf-8 と判定することを確かめる"},
    #   "処理": ["ASCII のバイト列と空のバイト列を判定する", "どちらも utf-8 になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_ascii_is_utf8(self):
        self.assertEqual(jce.detect_encoding(b"a,b,c\n1,2,3\n"), "utf-8")
        self.assertEqual(jce.detect_encoding(b""), "utf-8")

    # {
    #   "責務": {"test_cp932_is_cp932": "CP932 の日本語を cp932 と判定することを確かめる"},
    #   "処理": ["CP932 の本文を作る", "detect_encoding の結果を期待値と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_cp932_is_cp932(self):
        data = "名前,住所\n山田,東京\n".encode("cp932")
        self.assertEqual(jce.detect_encoding(data), "cp932")

    # {
    #   "責務": {"test_cp932_special_chars_is_cp932": "「ソフト」「～」を含む CP932 を cp932 と判定することを確かめる"},
    #   "処理": ["「ソフト」「～」を含む CP932 のバイト列を作る", "detect_encoding の結果を期待値と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_cp932_special_chars_is_cp932(self):
        data = "「ソフト」～\n".encode("cp932")
        self.assertEqual(jce.detect_encoding(data), "cp932")

    # {
    #   "責務": {"test_only_first_mib_is_checked": "判定は先頭 1 MiB だけを見ることを確かめる"},
    #   "処理": ["先頭 1 MiB を ASCII で埋め、その後ろに CP932 にも UTF-8 にもならないバイトを置く", "utf-8 と判定されることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_only_first_mib_is_checked(self):
        data = b"a" * LIMIT + b"\x81\x20"
        self.assertEqual(jce.detect_encoding(data), "utf-8")

    # {
    #   "責務": {"test_truncated_utf8_at_limit_is_accepted": "先頭 1 MiB の末尾で UTF-8 の文字が切れていても utf-8 と判定することを確かめる"},
    #   "処理": ["ASCII の後に「あ」の先頭 1 バイトが来るように、1 MiB ちょうどで切る", "utf-8 と判定されることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_truncated_utf8_at_limit_is_accepted(self):
        data = (b"a" * (LIMIT - 1) + "あ".encode("utf-8"))[:LIMIT]
        self.assertEqual(jce.detect_encoding(data), "utf-8")

    # {
    #   "責務": {"test_invalid_bytes_raise_value_error": "UTF-8 にも CP932 にも復号できないバイト列で ValueError になることを確かめる"},
    #   "処理": ["0x81 の後に空白が続くバイト列を作る", "detect_encoding が ValueError を送出することを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_invalid_bytes_raise_value_error(self):
        with self.assertRaises(ValueError):
            jce.detect_encoding(b"\x81\x20")

    # {
    #   "責務": {"test_non_bytes_raise_type_error": "bytes 以外の入力で TypeError になることを確かめる"},
    #   "処理": ["str・bytearray・None を渡す", "どれも TypeError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_non_bytes_raise_type_error(self):
        for value in ("abc", bytearray(b"abc"), None):
            with self.subTest(value=type(value).__name__):
                with self.assertRaises(TypeError):
                    jce.detect_encoding(value)


# {
#   "責務": {"ReadCsvTextTests": "read_csv_text の読み込みと入力の検査を確かめる"},
#   "処理": ["各文字コードのファイルを読む", "パスの型と存在しないファイルを確かめる"],
#   "フィールド": {}
# }
class ReadCsvTextTests(EncodingTestBase):
    # ファイル全体の読み込みのテストをまとめる

    # {
    #   "責務": {"test_read_utf8_bom": "BOM 付き UTF-8 を読み、BOM を含まない文字列にすることを確かめる"},
    #   "処理": ["BOM 付きの一時ファイルを作る", "read_csv_text で読む", "本文と先頭の BOM の有無を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_read_utf8_bom(self):
        path = self.write("bom.csv", BOM + "名前,値\n".encode("utf-8"))
        text = jce.read_csv_text(path)
        self.assertEqual(text, "名前,値\n")
        self.assertFalse(text.startswith("\ufeff"))

    # {
    #   "責務": {"test_read_utf8_without_bom": "BOM の無い UTF-8 を読むことを確かめる"},
    #   "処理": ["BOM の無い一時ファイルを作る", "read_csv_text で読む", "本文が一致することを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_read_utf8_without_bom(self):
        path = self.write("utf8.csv", "名前,値\nソフト～,ABC\n".encode("utf-8"))
        self.assertEqual(jce.read_csv_text(path), "名前,値\nソフト～,ABC\n")

    # {
    #   "責務": {"test_read_cp932": "CP932 のファイルを読み、「ソフト」「～」が正しく読めることを確かめる"},
    #   "処理": ["CP932 の一時ファイルを作る", "read_csv_text で読む", "「ソフト」と「～」を含む本文が一致することを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_read_cp932(self):
        text = "名前,メモ\n「ソフト」,～\n"
        path = self.write("cp932.csv", text.encode("cp932"))
        self.assertEqual(jce.read_csv_text(path), text)

    # {
    #   "責務": {"test_read_accepts_pathlib_path": "os.PathLike（pathlib.Path）を受け付けることを確かめる"},
    #   "処理": ["pathlib.Path で読む", "本文が一致することを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_read_accepts_pathlib_path(self):
        path = self.write("pathlike.csv", "abc\n".encode("utf-8"))
        self.assertEqual(jce.read_csv_text(path), "abc\n")

    # {
    #   "責務": {"test_read_invalid_raises_value_error": "判定できないバイト列のファイルで ValueError になることを確かめる"},
    #   "処理": ["読めないバイト列の一時ファイルを作る", "read_csv_text が ValueError を送出することを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_read_invalid_raises_value_error(self):
        path = self.write("bad.csv", b"\x81\x20")
        with self.assertRaises(ValueError):
            jce.read_csv_text(path)

    # {
    #   "責務": {"test_read_wrong_type_raises_type_error": "str でも os.PathLike でもないパスで TypeError になることを確かめる"},
    #   "処理": ["整数・None・bytes のパスを渡す", "どれも TypeError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_read_wrong_type_raises_type_error(self):
        for value in (123, None, b"abc.csv"):
            with self.subTest(value=repr(value)):
                with self.assertRaises(TypeError):
                    jce.read_csv_text(value)

    # {
    #   "責務": {"test_read_missing_file_raises_file_not_found": "存在しないファイルで FileNotFoundError になることを確かめる"},
    #   "処理": ["一時フォルダに無いファイルのパスを渡す", "FileNotFoundError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_read_missing_file_raises_file_not_found(self):
        with self.assertRaises(FileNotFoundError):
            jce.read_csv_text(self.tmp_dir / "missing.csv")


# {
#   "責務": {"ReadCsvRowsTests": "read_csv_rows の行の分け方と入力の検査を確かめる"},
#   "処理": ["UTF-8 と CP932 の行を読む", "引用符の中の改行を確かめる", "型の誤りと存在しないファイルを確かめる"],
#   "フィールド": {}
# }
class ReadCsvRowsTests(EncodingTestBase):
    # 行のリストを返す読み込みのテストをまとめる

    # {
    #   "責務": {"test_rows_utf8_bom": "BOM 付き UTF-8 の行を読み、先頭セルに BOM が残らないことを確かめる"},
    #   "処理": ["BOM 付きの一時ファイルを作る", "read_csv_rows で読む", "行の内容を期待値と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_rows_utf8_bom(self):
        path = self.write("bom.csv", BOM + "名前,値\r\nソフト,1\r\n".encode("utf-8"))
        rows = jce.read_csv_rows(path)
        self.assertEqual(rows, [["名前", "値"], ["ソフト", "1"]])

    # {
    #   "責務": {"test_rows_cp932_with_quoted_newline": "CP932 の行を読み、引用符の中の改行を 1 つのフィールドとして扱うことを確かめる"},
    #   "処理": ["引用符の中に改行を含む CP932 の一時ファイルを作る", "read_csv_rows で読む", "行の内容を期待値と比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_rows_cp932_with_quoted_newline(self):
        text = '名前,メモ\r\n"山田","「ソフト」\n～"\r\n'
        path = self.write("cp932.csv", text.encode("cp932"))
        rows = jce.read_csv_rows(path)
        self.assertEqual(rows, [["名前", "メモ"], ["山田", "「ソフト」\n～"]])

    # {
    #   "責務": {"test_rows_invalid_raises_value_error": "判定できないバイト列のファイルで ValueError になることを確かめる"},
    #   "処理": ["読めないバイト列の一時ファイルを作る", "read_csv_rows が ValueError を送出することを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_rows_invalid_raises_value_error(self):
        path = self.write("bad.csv", b"\x81\x20")
        with self.assertRaises(ValueError):
            jce.read_csv_rows(path)

    # {
    #   "責務": {"test_rows_wrong_type_raises_type_error": "str でも os.PathLike でもないパスで TypeError になることを確かめる"},
    #   "処理": ["整数・None・bytes のパスを渡す", "どれも TypeError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_rows_wrong_type_raises_type_error(self):
        for value in (123, None, b"abc.csv"):
            with self.subTest(value=repr(value)):
                with self.assertRaises(TypeError):
                    jce.read_csv_rows(value)

    # {
    #   "責務": {"test_rows_missing_file_raises_file_not_found": "存在しないファイルで FileNotFoundError になることを確かめる"},
    #   "処理": ["一時フォルダに無いファイルのパスを渡す", "FileNotFoundError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_rows_missing_file_raises_file_not_found(self):
        with self.assertRaises(FileNotFoundError):
            jce.read_csv_rows(self.tmp_dir / "missing.csv")


# {
#   "責務": {"AliasTests": "日本語の別名が公開関数と同じ関数を指すことを確かめる"},
#   "処理": ["日本語の別名を参照する", "英語名の関数と同じオブジェクトか比べる"],
#   "フィールド": {}
# }
class AliasTests(unittest.TestCase):
    # 日本語の別名のテストをまとめる

    # {
    #   "責務": {"test_aliases_are_same_functions": "日本語の別名が英語名と同じ関数オブジェクトであることを確かめる"},
    #   "処理": ["3 つの別名と英語名を比べる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_aliases_are_same_functions(self):
        self.assertIs(alias.文字コードを判定, jce.detect_encoding)
        self.assertIs(alias.CSVを読む, jce.read_csv_text)
        self.assertIs(alias.CSVの行を読む, jce.read_csv_rows)


if __name__ == "__main__":
    unittest.main()
