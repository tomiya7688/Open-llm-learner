# neo_checkpoint_name の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"0 埋め 8 桁の名前・境界値・負の値・bool・8 桁を超える値を試験する"}}
import unittest

from neo_checkpoint_name import checkpoint_name


class CheckpointNameTest(unittest.TestCase):
    # {"責務":{"CheckpointNameTest":"checkpoint_name の名前と拒否する入力を試験する"}}

    # 試験名: 歩数は 0 埋め 8 桁の名前になる
    def test_pads_step_to_eight_digits(self):
        self.assertEqual(checkpoint_name(100), "step-00000100")

    # 試験名: 0 歩と上限の歩数も名前になる
    def test_zero_and_max_step(self):
        self.assertEqual(checkpoint_name(0), "step-00000000")
        self.assertEqual(checkpoint_name(99999999), "step-99999999")

    # 試験名: 負の歩数は ValueError になる
    def test_negative_step_raises_value_error(self):
        with self.assertRaises(ValueError):
            checkpoint_name(-1)

    # 試験名: 8 桁を超える歩数は ValueError になる
    def test_step_over_eight_digits_raises_value_error(self):
        with self.assertRaises(ValueError):
            checkpoint_name(100000000)

    # 試験名: bool と float は TypeError になる
    def test_bool_and_float_raise_type_error(self):
        with self.assertRaises(TypeError):
            checkpoint_name(True)
        with self.assertRaises(TypeError):
            checkpoint_name(3.0)


if __name__ == "__main__":
    unittest.main()
