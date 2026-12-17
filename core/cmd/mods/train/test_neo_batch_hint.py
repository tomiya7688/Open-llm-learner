# neo_batch_hint の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"空き VRAM から件数を切り捨てて求めること、最低 1 件、不正な値の拒否を試験する"}}
import unittest

from neo_batch_hint import batch_size_hint


class BatchSizeHintTest(unittest.TestCase):
    # {"責務":{"BatchSizeHintTest":"batch_size_hint の切り捨てと最低 1 件、拒否する入力を試験する"}}

    # 試験名: 空き VRAM を一件の使用量で割り、切り捨てた件数を返す
    def test_floor_division(self):
        # 1000 ÷ 300 は 3.33 なので 3 件
        self.assertEqual(batch_size_hint(1000, 300), 3)
        # 空きと使用量が同じなら 1 件
        self.assertEqual(batch_size_hint(300, 300), 1)

    # 試験名: 空きが一件分に足りない時も最低 1 件を返す
    def test_minimum_is_one(self):
        # 100 ÷ 300 は 0 になるが、最低 1 件
        self.assertEqual(batch_size_hint(100, 300), 1)
        # 空きが 0 でも最低 1 件
        self.assertEqual(batch_size_hint(0, 300), 1)

    # 試験名: 使用量が 1 未満、空きが負は ValueError にする
    def test_rejects_out_of_range(self):
        # 一件の使用量は 1 以上が必要
        with self.assertRaises(ValueError):
            batch_size_hint(1000, 0)
        # 空き VRAM は負にできない
        with self.assertRaises(ValueError):
            batch_size_hint(-1, 300)

    # 試験名: 整数でない値と bool は TypeError にする
    def test_rejects_wrong_type(self):
        # float と bool は整数として扱わない
        with self.assertRaises(TypeError):
            batch_size_hint(1000.0, 300)
        with self.assertRaises(TypeError):
            batch_size_hint(1000, True)


if __name__ == "__main__":
    unittest.main()
