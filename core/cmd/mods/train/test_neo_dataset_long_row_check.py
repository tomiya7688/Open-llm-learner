import unittest

from neo_dataset_long_row_check import neo_dataset_long_row_check


class NeoDatasetLongRowCheckTest(unittest.TestCase):
    # 正常系: 上限以下なら ok、超えたら問題になる
    def test_ok_and_problem(self):
        self.assertEqual(neo_dataset_long_row_check(100, 512), {"ok": True, "problems": []})
        self.assertEqual(neo_dataset_long_row_check(600, 512), {"ok": False, "problems": ["長すぎる行がある"]})

    # 範囲境界: 上限ちょうどは ok、上限 + 1 は問題、負と上限 0 は ValueError
    def test_boundary(self):
        self.assertEqual(neo_dataset_long_row_check(512, 512), {"ok": True, "problems": []})
        self.assertEqual(neo_dataset_long_row_check(513, 512), {"ok": False, "problems": ["長すぎる行がある"]})
        self.assertEqual(neo_dataset_long_row_check(0, 1), {"ok": True, "problems": []})
        with self.assertRaises(ValueError):
            neo_dataset_long_row_check(-1, 512)
        with self.assertRaises(ValueError):
            neo_dataset_long_row_check(10, 0)

    # 型エラー: int 以外と bool は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_dataset_long_row_check(10.0, 512)
        with self.assertRaises(TypeError):
            neo_dataset_long_row_check(10, True)
        with self.assertRaises(TypeError):
            neo_dataset_long_row_check(None, 512)


if __name__ == "__main__":
    unittest.main()
