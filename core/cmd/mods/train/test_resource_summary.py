# 資源計画の要約（R08）の試験。正常系・問題の件数・区分と引数の異常系を確かめる。
import unittest

from resource_summary import summarize_resource_plan


# {"責務":{"ResourceSummaryTest":"summarize_resource_plan の正常系と異常系を試験する"},
#  "処理":["区分ごとの正常系を確かめる","問題の有無と件数の文を確かめる","不正な区分・プリセット・型を確かめる"]}
class ResourceSummaryTest(unittest.TestCase):
    # 区分の一覧が仕様どおりに受け付けられることを確かめる
    def test_all_allowed_tiers_are_accepted(self):
        for tier in ("storage_only", "cpu_only", "low_ram", "gaming", "workstation"):
            with self.subTest(tier=tier):
                text = summarize_resource_plan(tier, "small_transformer", [])
                self.assertIn(f"区分は {tier}、", text)

    # 問題が無い時は「契約に問題はありません。」で終わることを確かめる
    def test_no_problems_message(self):
        text = summarize_resource_plan("gaming", "small_transformer", [])
        self.assertEqual(
            text,
            "区分は gaming、プリセットは small_transformer です。契約に問題はありません。",
        )

    # 問題が 2 件の時は件数を文に入れることを確かめる
    def test_two_problems_message(self):
        text = summarize_resource_plan("gaming", "small_transformer", ["VRAM 不足", "RAM 不足"])
        self.assertEqual(
            text,
            "区分は gaming、プリセットは small_transformer です。契約の問題は 2 件あります。",
        )
        self.assertNotIn("問題はありません", text)

    # 問題の内容そのものは文に書かず、件数だけを使うことを確かめる
    def test_problem_text_is_not_copied(self):
        text = summarize_resource_plan("cpu_only", "tiny", ["秘密の詳細"])
        self.assertNotIn("秘密の詳細", text)
        self.assertIn("1 件", text)

    # 前後の空白を除いたプリセット名が使われることを確かめる
    def test_preset_is_stripped(self):
        text = summarize_resource_plan("low_ram", "  tiny  ", [])
        self.assertIn("プリセットは tiny です。", text)

    # 受け付けない区分は ValueError になることを確かめる
    def test_unknown_tier_raises_value_error(self):
        with self.assertRaises(ValueError):
            summarize_resource_plan("laptop", "tiny", [])
        with self.assertRaises(ValueError):
            summarize_resource_plan("GAMING", "tiny", [])

    # 空文字や空白だけのプリセットは ValueError になることを確かめる
    def test_empty_preset_raises_value_error(self):
        with self.assertRaises(ValueError):
            summarize_resource_plan("gaming", "", [])
        with self.assertRaises(ValueError):
            summarize_resource_plan("gaming", "   ", [])

    # 型違いは TypeError になることを確かめる
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            summarize_resource_plan(None, "tiny", [])
        with self.assertRaises(TypeError):
            summarize_resource_plan("gaming", 3, [])
        with self.assertRaises(TypeError):
            summarize_resource_plan("gaming", "tiny", "問題")
        with self.assertRaises(TypeError):
            summarize_resource_plan("gaming", "tiny", ["OK", 1])


if __name__ == "__main__":
    unittest.main()
