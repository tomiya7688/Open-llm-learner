import unittest

from neo_data_version_check import neo_data_version_check


class NeoDataVersionCheckTest(unittest.TestCase):
    # 正常系: 「v」と 1 以上の整数の形は合格

    def test_v1_is_ok(self):
        self.assertEqual(neo_data_version_check("v1"), {"ok": True, "problems": []})

    def test_v12_is_ok(self):
        self.assertTrue(neo_data_version_check("v12")["ok"])

    def test_multi_digit_is_ok(self):
        self.assertTrue(neo_data_version_check("v1024")["ok"])

    # 異常系: それ以外は問題として返る

    def test_v0_is_not_ok(self):
        self.assertEqual(neo_data_version_check("v0"), {"ok": False, "problems": ["版の形式が不正"]})

    def test_leading_zero_is_not_ok(self):
        self.assertFalse(neo_data_version_check("v01")["ok"])

    def test_uppercase_v_is_not_ok(self):
        self.assertFalse(neo_data_version_check("V12")["ok"])

    def test_no_v_is_not_ok(self):
        self.assertFalse(neo_data_version_check("12")["ok"])

    def test_empty_is_not_ok(self):
        self.assertFalse(neo_data_version_check("")["ok"])

    def test_v_only_is_not_ok(self):
        self.assertFalse(neo_data_version_check("v")["ok"])

    def test_trailing_newline_is_not_ok(self):
        self.assertFalse(neo_data_version_check("v12\n")["ok"])

    def test_decimal_is_not_ok(self):
        self.assertFalse(neo_data_version_check("v1.2")["ok"])

    def test_fullwidth_digit_is_not_ok(self):
        self.assertFalse(neo_data_version_check("v１２")["ok"])

    # 型違いは TypeError

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_version_check(12)

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_version_check(None)


if __name__ == "__main__":
    unittest.main()
