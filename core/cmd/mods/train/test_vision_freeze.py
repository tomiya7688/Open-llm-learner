"""vision_freeze の試験。3 つの学習方法の凍結範囲と未知の方法の扱いを確かめる。"""

import unittest

from vision_freeze import build_freeze_plan


class TestBuildFreezePlan(unittest.TestCase):
    # 責務: 学習方法ごとの凍結と学習対象、未知の方法の例外を確かめる。

    def test_linear_freezes_encoder_and_trains_head_only(self):
        # 処理: linear の結果を取り、エンコーダ凍結と学習対象がヘッドだけであることを確かめる。
        plan = build_freeze_plan("linear")
        self.assertEqual(plan["mode"], "linear")
        self.assertTrue(plan["encoder_frozen"])
        self.assertEqual(plan["trainable"], ("head",))

    def test_lora_freezes_encoder_and_trains_adapter_and_head(self):
        # 処理: lora の結果を取り、エンコーダ凍結と LoRA 層・ヘッドの学習を確かめる。
        plan = build_freeze_plan("lora")
        self.assertEqual(plan["mode"], "lora")
        self.assertTrue(plan["encoder_frozen"])
        self.assertEqual(plan["trainable"], ("lora_adapter", "head"))

    def test_full_trains_encoder_and_head(self):
        # 処理: full の結果を取り、エンコーダを凍結せず全体を学習対象にすることを確かめる。
        plan = build_freeze_plan("full")
        self.assertEqual(plan["mode"], "full")
        self.assertFalse(plan["encoder_frozen"])
        self.assertEqual(plan["trainable"], ("encoder", "head"))

    def test_every_plan_has_japanese_description(self):
        # 処理: 3 方法すべてで説明文が空でないことを確かめる。
        for mode in ("linear", "lora", "full"):
            self.assertTrue(build_freeze_plan(mode)["description"])

    def test_unknown_mode_raises_value_error(self):
        # 処理: 未知の文字列を渡すと ValueError になることを確かめる。
        with self.assertRaises(ValueError):
            build_freeze_plan("adapter")

    def test_non_string_mode_raises_value_error(self):
        # 処理: 文字列でない値（None）でも ValueError になることを確かめる。
        with self.assertRaises(ValueError):
            build_freeze_plan(None)

    def test_returned_trainable_is_tuple_not_shared_list(self):
        # 処理: 返り値を書き換えても次の呼び出しの結果に影響しないことを確かめる。
        plan = build_freeze_plan("linear")
        self.assertIsInstance(plan["trainable"], tuple)
        again = build_freeze_plan("linear")
        self.assertEqual(again["trainable"], ("head",))


if __name__ == "__main__":
    unittest.main()
