import unittest

from neo_data_min_len_check import neo_data_min_len_check


class NeoDataMinLenCheckTest(unittest.TestCase):
    # 正常系: 最小が最大以下なら ok

    def test_ok_when_min_less_than_max(self):
        self.assertEqual(neo_data_min_len_check(1, 10), {"ok": True, "problems": []})

    def test_ok_when_equal(self):
        self.assertTrue(neo_data_min_len_check(5, 5)["ok"])

    # 逆転: problems に入れる

    def test_ng_when_min_greater_than_max(self):
        self.assertEqual(
            neo_data_min_len_check(10, 3),
            {"ok": False, "problems": ["最小の文字数が最大の文字数を超えている"]},
        )

    # 1 未満: problems に入れる（大小は比べない）

    def test_ng_when_min_below_one(self):
        self.assertEqual(
            neo_data_min_len_check(0, 3),
            {"ok": False, "problems": ["最小の文字数は 1 以上ではない"]},
        )

    def test_ng_when_both_below_one(self):
        self.assertEqual(
            neo_data_min_len_check(0, 0),
            {
                "ok": False,
                "problems": ["最小の文字数は 1 以上ではない", "最大の文字数は 1 以上ではない"],
            },
        )

    # 型エラー

    def test_type_error_for_float(self):
        with self.assertRaises(TypeError):
            neo_data_min_len_check(1.0, 3)

    def test_type_error_for_bool(self):
        with self.assertRaises(TypeError):
            neo_data_min_len_check(1, True)


if __name__ == "__main__":
    unittest.main()
