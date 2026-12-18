import unittest

from neo_data_seed_check import neo_data_seed_check


class NeoDataSeedCheckTest(unittest.TestCase):
    # 正常系: 範囲内の種は ok

    def test_ok_for_zero(self):
        self.assertEqual(neo_data_seed_check(0), {"ok": True, "problems": []})

    def test_ok_for_max(self):
        self.assertTrue(neo_data_seed_check(2**32 - 1)["ok"])

    # 範囲外: problems に入れる

    def test_ng_for_negative(self):
        self.assertEqual(
            neo_data_seed_check(-1),
            {"ok": False, "problems": ["種が 0 以上 2^32 − 1 以下ではない"]},
        )

    def test_ng_for_over_max(self):
        self.assertFalse(neo_data_seed_check(2**32)["ok"])

    # 型エラー

    def test_type_error_for_float(self):
        with self.assertRaises(TypeError):
            neo_data_seed_check(1.0)

    def test_type_error_for_bool(self):
        with self.assertRaises(TypeError):
            neo_data_seed_check(True)


if __name__ == "__main__":
    unittest.main()
