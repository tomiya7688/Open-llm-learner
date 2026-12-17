import unittest

from neo_quant_name_check import check_quant_name


class QuantNameCheckTest(unittest.TestCase):
    # 正常系: 許可された五つの名前はすべて ok になる

    def test_accepts_each_allowed_name(self):
        for name in ("Q4_K_M", "Q5_K_M", "Q8_0", "F16", "F32"):
            with self.subTest(name=name):
                self.assertEqual(check_quant_name(name), {"ok": True, "problems": []})

    # 境界値: 大文字小文字と空白の違いは許可しない（補正しないため）

    def test_lowercase_is_rejected(self):
        result = check_quant_name("q4_k_m")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_mixed_case_is_rejected(self):
        self.assertFalse(check_quant_name("F16x")["ok"])
        self.assertFalse(check_quant_name("f16")["ok"])

    def test_leading_space_is_rejected(self):
        self.assertFalse(check_quant_name(" F16")["ok"])

    def test_trailing_space_is_rejected(self):
        self.assertFalse(check_quant_name("F16 ")["ok"])

    # 値エラー系: 空文字や未対応の名前は例外ではなく problems で返す

    def test_empty_string_is_reported_as_problem(self):
        result = check_quant_name("")
        self.assertFalse(result["ok"])
        self.assertIn("空", result["problems"][0])

    def test_unknown_name_is_reported_with_name(self):
        result = check_quant_name("Q6_K")
        self.assertFalse(result["ok"])
        self.assertIn("Q6_K", result["problems"][0])

    # 型エラー系: str 以外は TypeError にする

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            check_quant_name(None)

    def test_rejects_number_bool_and_bytes(self):
        for value in (4, True, b"F16"):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    check_quant_name(value)


if __name__ == "__main__":
    unittest.main()
