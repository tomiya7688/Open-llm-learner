import unittest

from neo_dataset_split_names_check import neo_dataset_split_names_check


class NeoDatasetSplitNamesCheckTest(unittest.TestCase):
    # 正常系: 3 つ揃えば ok、余分な名前があっても ok になることを確認する

    def test_all_three_present_is_ok(self):
        self.assertEqual(
            neo_dataset_split_names_check(["test", "train", "valid"]),
            {"ok": True, "problems": []},
        )
        self.assertTrue(neo_dataset_split_names_check(["train", "valid", "test", "extra"])["ok"])

    # 範囲境界: 足りないものを名前順に problems へ入れることを確認する

    def test_missing_names_are_listed_in_name_order(self):
        self.assertEqual(
            neo_dataset_split_names_check(["valid"]),
            {"ok": False, "problems": ["test", "train"]},
        )
        self.assertEqual(
            neo_dataset_split_names_check([]),
            {"ok": False, "problems": ["test", "train", "valid"]},
        )

    # 型エラー: list でない、または要素が str でないものを拒否することを確認する

    def test_rejects_non_list_and_non_str_items(self):
        with self.assertRaises(TypeError):
            neo_dataset_split_names_check("train")
        with self.assertRaises(TypeError):
            neo_dataset_split_names_check(["train", 1])
