import unittest

from neo_dtype_fallback_check import dtype_fallback_check


# 試験: CPU での型の検査を確かめる
class TestDtypeFallbackCheck(unittest.TestCase):
    # 正常系: CPU で fp16 以外、または GPU で fp16 は ok
    def test_ok_cases(self):
        self.assertEqual(dtype_fallback_check("fp32", "cpu"), {"ok": True, "problems": []})
        self.assertEqual(dtype_fallback_check("bf16", "cpu"), {"ok": True, "problems": []})
        self.assertEqual(dtype_fallback_check("fp16", "cuda"), {"ok": True, "problems": []})

    # 境界: CPU で fp16 だけが問題になる
    def test_cpu_fp16_is_problem(self):
        result = dtype_fallback_check("fp16", "cpu")
        self.assertEqual(result, {"ok": False, "problems": ["CPU では fp16 を避ける"]})

    # 範囲外: 型の名前が一覧に無ければ ValueError
    def test_unknown_dtype_is_value_error(self):
        with self.assertRaises(ValueError):
            dtype_fallback_check("fp8", "cpu")

    # 型エラー: dtype または device が str でなければ TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            dtype_fallback_check(16, "cpu")
        with self.assertRaises(TypeError):
            dtype_fallback_check("fp16", None)


if __name__ == "__main__":
    unittest.main()
