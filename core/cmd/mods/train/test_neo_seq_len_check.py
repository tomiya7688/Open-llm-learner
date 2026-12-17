import unittest

from neo_seq_len_check import check_seq_len


class CheckSeqLenTest(unittest.TestCase):
    # 正常系: 2 のべき乗と、それ以外の範囲内の値を確認する

    def test_power_of_two_is_ok_without_note(self):
        result = check_seq_len(2048)
        self.assertEqual(result, {"ok": True, "problems": []})

    def test_non_power_of_two_adds_note(self):
        result = check_seq_len(1000)
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])
        self.assertIn("2 のべき乗ではありません", result["note"])

    # 境界値: 下限と上限の扱いを確認する

    def test_boundaries_are_accepted(self):
        self.assertTrue(check_seq_len(1)["ok"])
        self.assertTrue(check_seq_len(1048576)["ok"])

    def test_out_of_range_is_reported_as_problem(self):
        low = check_seq_len(0)
        high = check_seq_len(1048577)
        self.assertFalse(low["ok"])
        self.assertFalse(high["ok"])
        self.assertIn("1 以上", low["problems"][0])
        self.assertIn("1048576 以下", high["problems"][0])
        self.assertNotIn("note", low)

    # 拒否系: 型違いは TypeError にする

    def test_rejects_bool_and_float(self):
        with self.assertRaises(TypeError):
            check_seq_len(True)
        with self.assertRaises(TypeError):
            check_seq_len(8.0)

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            check_seq_len(None)


if __name__ == "__main__":
    unittest.main()
