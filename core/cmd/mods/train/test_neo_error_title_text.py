import unittest

from neo_error_title_text import error_title_text


class ErrorTitleTextTest(unittest.TestCase):
    # 正常系: 5 つのエラーコードがそれぞれの見出しになることを確認する

    def test_known_codes_map_to_titles(self):
        self.assertEqual(error_title_text("not_found"), "見つかりません")
        self.assertEqual(error_title_text("invalid_input"), "入力が正しくありません")
        self.assertEqual(error_title_text("no_memory"), "メモリが足りません")
        self.assertEqual(error_title_text("no_disk"), "空き容量が足りません")
        self.assertEqual(error_title_text("timeout"), "時間切れです")

    # 境界値: 空文字・大文字違いは未知のコードとして「エラー」になることを確認する

    def test_empty_string_returns_default_title(self):
        self.assertEqual(error_title_text(""), "エラー")

    def test_uppercase_code_returns_default_title(self):
        self.assertEqual(error_title_text("NOT_FOUND"), "エラー")

    def test_surrounding_space_returns_default_title(self):
        self.assertEqual(error_title_text("timeout "), "エラー")

    # 値エラー相当: 未知のコードは ValueError にせず「エラー」を返すことを確認する

    def test_unknown_code_returns_default_title_without_exception(self):
        self.assertEqual(error_title_text("unknown_code"), "エラー")

    # 型エラー: str 以外（None・数値・bool）は TypeError にすることを確認する

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            error_title_text(None)
        with self.assertRaises(TypeError):
            error_title_text(404)
        with self.assertRaises(TypeError):
            error_title_text(False)


if __name__ == "__main__":
    unittest.main()
