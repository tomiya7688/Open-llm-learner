"""explain_keep_plan の試験。

正常系（件数・名前の並び）、削除対象が無い場合、plan_checkpoint_keep との連携、
不正入力（TypeError・ValueError）を確かめる。
"""

import unittest

from checkpoint_keep_policy import plan_checkpoint_keep
from keep_plan_explain import explain_keep_plan


class ExplainKeepPlanTest(unittest.TestCase):
    # 残す件数と消す件数、消す対象の名前を含む文になることを確かめる。
    def test_counts_and_names_in_japanese_paragraph(self):
        plan = {
            "keep": ["checkpoint-step9.pt", "checkpoint-step8.pt", "checkpoint-step7.pt"],
            "delete": ["checkpoint-step6.pt", "checkpoint-step5.pt"],
        }
        text = explain_keep_plan(plan)
        self.assertIn("残すチェックポイントは 3 件、削除する対象は 2 件です。", text)
        self.assertIn("checkpoint-step6.pt、checkpoint-step5.pt", text)
        # 一段落なので改行を含まない。
        self.assertNotIn("\n", text)

    # 削除対象が無い場合は、その旨の文になることを確かめる。
    def test_no_delete_targets(self):
        plan = {"keep": ["a.pt"], "delete": []}
        text = explain_keep_plan(plan)
        self.assertIn("残すチェックポイントは 1 件、削除する対象は 0 件です。", text)
        self.assertIn("削除する対象はありません。", text)

    # 両方が空の場合も例外にならず、件数 0 の文になることを確かめる。
    def test_both_empty(self):
        text = explain_keep_plan({"keep": [], "delete": []})
        self.assertIn("残すチェックポイントは 0 件、削除する対象は 0 件です。", text)

    # delete の順序をそのまま使うことを確かめる。
    def test_delete_order_is_kept(self):
        plan = {"keep": [], "delete": ["z.pt", "a.pt"]}
        text = explain_keep_plan(plan)
        self.assertLess(text.index("z.pt"), text.index("a.pt"))

    # 文字列でない名前は str() で文字列にして連ねることを確かめる。
    def test_non_str_names_are_converted(self):
        text = explain_keep_plan({"keep": [], "delete": [1, "b.pt"]})
        self.assertIn("削除する対象は 1、b.pt です。", text)

    # 入力の plan を変更しないことを確かめる。
    def test_plan_is_not_modified(self):
        plan = {"keep": ["a.pt"], "delete": ["b.pt"]}
        explain_keep_plan(plan)
        self.assertEqual(plan, {"keep": ["a.pt"], "delete": ["b.pt"]})

    # plan_checkpoint_keep の戻り値をそのまま説明できることを確かめる。
    def test_works_with_plan_checkpoint_keep(self):
        sizes = {"checkpoint-step1.pt": 10, "checkpoint-step2.pt": 10, "checkpoint-step3.pt": 10}
        plan = plan_checkpoint_keep(sizes, max_count=2, max_bytes=100)
        text = explain_keep_plan(plan)
        self.assertIn("残すチェックポイントは 2 件、削除する対象は 1 件です。", text)
        self.assertIn("checkpoint-step1.pt", text)

    # dict でない plan は TypeError になることを確かめる。
    def test_non_dict_raises_type_error(self):
        for bad in (None, [], ("keep", "delete"), "text"):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    explain_keep_plan(bad)

    # keep または delete が無い plan は ValueError になることを確かめる。
    def test_missing_key_raises_value_error(self):
        for bad in ({"keep": []}, {"delete": []}, {}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    explain_keep_plan(bad)

    # keep または delete が list でない場合は ValueError になることを確かめる。
    def test_non_list_value_raises_value_error(self):
        for bad in ({"keep": None, "delete": []}, {"keep": [], "delete": "a.pt"}, {"keep": ("a",), "delete": []}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    explain_keep_plan(bad)


if __name__ == "__main__":
    unittest.main()
