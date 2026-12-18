# neo_checkpoint_keep_policy_label（U9110）の試験。標準ライブラリの unittest だけを使う。
import unittest

from neo_checkpoint_keep_policy_label import checkpoint_keep_policy_label


class CheckpointKeepPolicyLabelTest(unittest.TestCase):
    # 三つの方針の表示名、表にない値の拒否、型違いの拒否を試験する

    # 試験名: 三つの方針が対応する表示名になる
    def test_known_policies_map_to_labels(self):
        self.assertEqual(checkpoint_keep_policy_label("latest"), "最新のみ")
        self.assertEqual(checkpoint_keep_policy_label("best"), "最良のみ")
        self.assertEqual(checkpoint_keep_policy_label("every"), "定期的に")

    # 試験名: 表にない値や大文字は ValueError になる
    def test_unknown_policy_raises_value_error(self):
        with self.assertRaises(ValueError):
            checkpoint_keep_policy_label("")
        with self.assertRaises(ValueError):
            checkpoint_keep_policy_label("LATEST")
        with self.assertRaises(ValueError):
            checkpoint_keep_policy_label("all")

    # 試験名: 文字列以外は TypeError になる
    def test_wrong_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            checkpoint_keep_policy_label(None)
        with self.assertRaises(TypeError):
            checkpoint_keep_policy_label(1)


if __name__ == "__main__":
    unittest.main()
