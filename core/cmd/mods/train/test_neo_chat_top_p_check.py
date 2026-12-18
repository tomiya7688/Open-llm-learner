import unittest

from neo_chat_top_p_check import neo_chat_top_p_check


class NeoChatTopPCheckTest(unittest.TestCase):
    # 正常系: 範囲内の代表値は ok になる

    def test_typical_value_is_ok(self):
        self.assertEqual(neo_chat_top_p_check(0.9), {"ok": True, "problems": []})

    # 境界値: 0 は含まず、1 は含む

    def test_upper_bound_is_ok(self):
        self.assertEqual(neo_chat_top_p_check(1.0), {"ok": True, "problems": []})
        self.assertEqual(neo_chat_top_p_check(1), {"ok": True, "problems": []})

    def test_zero_is_not_ok(self):
        result = neo_chat_top_p_check(0.0)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["top_p が範囲外"])

    def test_small_positive_is_ok(self):
        self.assertTrue(neo_chat_top_p_check(0.0001)["ok"])

    def test_above_one_is_not_ok(self):
        result = neo_chat_top_p_check(1.01)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["top_p が範囲外"])

    def test_negative_is_not_ok(self):
        self.assertFalse(neo_chat_top_p_check(-0.5)["ok"])

    # 型エラー: str・None・bool は TypeError

    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_top_p_check("0.9")
        with self.assertRaises(TypeError):
            neo_chat_top_p_check(None)
        with self.assertRaises(TypeError):
            neo_chat_top_p_check(True)


if __name__ == "__main__":
    unittest.main()
