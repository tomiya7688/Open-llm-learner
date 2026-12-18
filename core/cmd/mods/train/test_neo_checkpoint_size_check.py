# neo_checkpoint_size_check（U9108）の試験。標準ライブラリの unittest だけを使う。
import unittest

from neo_checkpoint_size_check import check_checkpoint_size


class CheckCheckpointSizeTest(unittest.TestCase):
    # 合計の検査、境界、範囲外と型違いの拒否を試験する

    # 試験名: 合計が上限以下なら ok になる
    def test_total_within_limit_is_ok(self):
        self.assertEqual(check_checkpoint_size(100, 3, 500), {"ok": True, "problems": []})

    # 試験名: 合計が上限ちょうどなら ok になる
    def test_total_equal_to_limit_is_ok(self):
        self.assertTrue(check_checkpoint_size(2, 3, 6)["ok"])

    # 試験名: 合計が上限を超えたら問題を記録する
    def test_total_over_limit_is_not_ok(self):
        result = check_checkpoint_size(2, 3, 5)
        self.assertIs(result["ok"], False)
        self.assertEqual(result["problems"], ["保存の合計が上限を超える"])

    # 試験名: 大きさ 0 と上限 0 の境界は ok になる
    def test_zero_size_and_zero_limit_is_ok(self):
        self.assertTrue(check_checkpoint_size(0, 1, 0)["ok"])

    # 試験名: 範囲外の値は ValueError になる
    def test_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            check_checkpoint_size(-1, 1, 10)
        with self.assertRaises(ValueError):
            check_checkpoint_size(1, 0, 10)
        with self.assertRaises(ValueError):
            check_checkpoint_size(1, 1, -1)

    # 試験名: bool・小数・文字列は TypeError になる
    def test_wrong_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_checkpoint_size(True, 1, 10)
        with self.assertRaises(TypeError):
            check_checkpoint_size(1.0, 1, 10)
        with self.assertRaises(TypeError):
            check_checkpoint_size(1, 1, "10")


if __name__ == "__main__":
    unittest.main()
