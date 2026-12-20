"""wire_date_format_ja の単体試験。"""

import unittest

from wire_date_format_ja import OP_NAME, run


class WireDateFormatJaTest(unittest.TestCase):
    """run と OP_NAME の振る舞いを確かめる試験。"""

    def test_op_name(self):
        # 操作の名前が規定の値であることを確かめる。
        self.assertEqual(OP_NAME, "utility_date_format_ja_op")

    def test_normal_call_returns_text(self):
        # 正常な入力では text キーの str を含む辞書が返ることを確かめる。
        result = run({"year": 2026, "month": 12, "day": 20})
        self.assertIsInstance(result, dict)
        self.assertIn("text", result)
        self.assertIsInstance(result["text"], str)
        self.assertEqual(result["text"], "2026年12月20日")

    def test_non_dict_raises_type_error(self):
        # dict 以外の入力では TypeError になることを確かめる。
        with self.assertRaises(TypeError):
            run([2026, 12, 20])

    def test_missing_day_raises_value_error(self):
        # day が欠けている時は ValueError になることを確かめる。
        with self.assertRaises(ValueError):
            run({"year": 2026, "month": 12})

    def test_invalid_month_raises_value_error(self):
        # 月が 13 の時は format_date_ja の ValueError が伝わることを確かめる。
        with self.assertRaises(ValueError):
            run({"year": 2026, "month": 13, "day": 1})

    def test_input_dict_is_not_mutated(self):
        # 入力の辞書が呼び出し後も同じ内容のままであることを確かめる。
        params = {"year": 2026, "month": 12, "day": 20}
        before = dict(params)
        run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
