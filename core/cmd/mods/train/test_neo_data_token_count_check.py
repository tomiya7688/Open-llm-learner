import unittest

from neo_data_token_count_check import neo_data_token_count_check


class NeoDataTokenCountCheckTest(unittest.TestCase):
    # 正常系: 0 以上 10^12 以下は ok

    def test_ok_for_zero(self):
        self.assertEqual(neo_data_token_count_check(0), {"ok": True, "problems": []})

    def test_ok_for_max(self):
        self.assertTrue(neo_data_token_count_check(10**12)["ok"])

    # 範囲外: problems に入れる

    def test_ng_for_negative(self):
        self.assertEqual(
            neo_data_token_count_check(-1),
            {"ok": False, "problems": ["トークンの数が 0 以上 10^12 以下ではない"]},
        )

    def test_ng_just_over_max(self):
        self.assertFalse(neo_data_token_count_check(10**12 + 1)["ok"])

    # 型エラー

    def test_type_error_for_str(self):
        with self.assertRaises(TypeError):
            neo_data_token_count_check("10")

    def test_type_error_for_bool(self):
        with self.assertRaises(TypeError):
            neo_data_token_count_check(False)


if __name__ == "__main__":
    unittest.main()
