import unittest

from neo_seq_len_check_u8916 import neo_seq_len_check_u8916


class NeoSeqLenCheckU8916Test(unittest.TestCase):
    # 正常系: 上限以下なら ok になることを確認する

    def test_ok_when_under_limit(self):
        self.assertEqual(neo_seq_len_check_u8916(10, 20), {"ok": True, "problems": []})

    # 範囲境界: 上限ちょうどは ok、上限 +1 は問題になることを確認する

    def test_boundary_at_limit(self):
        self.assertEqual(neo_seq_len_check_u8916(20, 20), {"ok": True, "problems": []})
        self.assertEqual(
            neo_seq_len_check_u8916(21, 20),
            {"ok": False, "problems": ["系列長が上限超過"]},
        )

    def test_minimum_value_one(self):
        self.assertEqual(neo_seq_len_check_u8916(1, 1), {"ok": True, "problems": []})

    def test_rejects_values_below_one(self):
        with self.assertRaises(ValueError):
            neo_seq_len_check_u8916(0, 10)
        with self.assertRaises(ValueError):
            neo_seq_len_check_u8916(10, 0)

    # 型エラー: 数値でない・bool・float を拒否することを確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_seq_len_check_u8916(True, 10)
        with self.assertRaises(TypeError):
            neo_seq_len_check_u8916(10, False)
        with self.assertRaises(TypeError):
            neo_seq_len_check_u8916(10.0, 20)


if __name__ == "__main__":
    unittest.main()
