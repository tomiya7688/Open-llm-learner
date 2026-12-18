import unittest

from neo_lora_target_label import neo_lora_target_label


class NeoLoraTargetLabelTest(unittest.TestCase):
    # 正常系: 3 つの対象名がそれぞれの表示名になることを確認する

    def test_maps_known_targets(self):
        self.assertEqual(neo_lora_target_label("attn"), "注意機構")
        self.assertEqual(neo_lora_target_label("mlp"), "全結合層")
        self.assertEqual(neo_lora_target_label("all"), "すべて")

    # 拒否系: 表に無い値と型違いを確認する

    def test_rejects_unknown_target(self):
        with self.assertRaises(ValueError):
            neo_lora_target_label("embed")
        with self.assertRaises(ValueError):
            neo_lora_target_label("ATTN")

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_lora_target_label(1)
        with self.assertRaises(TypeError):
            neo_lora_target_label(None)


if __name__ == "__main__":
    unittest.main()
