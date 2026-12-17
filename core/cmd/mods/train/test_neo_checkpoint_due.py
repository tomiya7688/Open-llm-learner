# neo_checkpoint_due の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"倍数の判定、step 0 の除外、不正な値の拒否を試験する"}}
import unittest

from neo_checkpoint_due import is_checkpoint_due


class IsCheckpointDueTest(unittest.TestCase):
    # {"責務":{"IsCheckpointDueTest":"is_checkpoint_due の倍数判定と、拒否する入力を試験する"}}

    # 試験名: step が every の倍数なら保存する時と判定する
    def test_multiple_is_due(self):
        # 200 は 100 の倍数なので True、150 は倍数でないので False
        self.assertTrue(is_checkpoint_due(200, 100))
        self.assertFalse(is_checkpoint_due(150, 100))

    # 試験名: step が 0 のときは倍数でも保存しない
    def test_zero_step_is_not_due(self):
        # 0 は初期状態とみなし、False
        self.assertFalse(is_checkpoint_due(0, 100))

    # 試験名: every が 1 未満、step が負は ValueError にする
    def test_rejects_out_of_range(self):
        # every は 1 以上が必要
        with self.assertRaises(ValueError):
            is_checkpoint_due(100, 0)
        # step は負にできない
        with self.assertRaises(ValueError):
            is_checkpoint_due(-1, 100)

    # 試験名: 整数でない値と bool は TypeError にする
    def test_rejects_wrong_type(self):
        # float の every は受け付けない
        with self.assertRaises(TypeError):
            is_checkpoint_due(100, 10.0)
        # bool の step は整数として扱わない
        with self.assertRaises(TypeError):
            is_checkpoint_due(True, 1)


if __name__ == "__main__":
    unittest.main()
