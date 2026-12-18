import unittest

from neo_data_encoding_check_u9350 import neo_data_encoding_check_u9350


class NeoDataEncodingCheckU9350Test(unittest.TestCase):
    # 正常系: 4 種の文字コードは ok
    def test_ok(self):
        for enc in ("utf-8", "utf-16", "shift_jis", "euc_jp"):
            with self.subTest(enc=enc):
                self.assertEqual(neo_data_encoding_check_u9350(enc), {"ok": True, "problems": []})

    # 問題: 対応外の文字コードは「文字コードが未対応」を入れる（大文字は対応外）
    def test_problem(self):
        for enc in ("latin-1", "euc-jp", "UTF-8", ""):
            with self.subTest(enc=enc):
                self.assertEqual(
                    neo_data_encoding_check_u9350(enc),
                    {"ok": False, "problems": ["文字コードが未対応"]},
                )

    # 型エラー: str 以外は TypeError（bool を含む）
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_encoding_check_u9350(None)
        with self.assertRaises(TypeError):
            neo_data_encoding_check_u9350(False)
        with self.assertRaises(TypeError):
            neo_data_encoding_check_u9350(1)


if __name__ == "__main__":
    unittest.main()
