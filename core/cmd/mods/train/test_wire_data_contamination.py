"""wire_data_contamination.run の振る舞いを確かめる単体試験。"""

import copy
import unittest

import wire_data_contamination


# 試験の対象を OP 名・正常系・異常系・非破壊の 4 観点で確かめるための試験クラス
class TestWireDataContamination(unittest.TestCase):
    # OP 名が運用で決めた値のままであることを確かめる
    def test_op_name(self):
        self.assertEqual(wire_data_contamination.OP_NAME, "utility_data_contamination_op")

    # 同じ文章 2 件を渡すと、duplicates キーに重複の組が入ることを確かめる
    def test_run_returns_duplicates_for_identical_texts(self):
        result = wire_data_contamination.run({"texts": ["hello world", "hello world"]})
        self.assertIsInstance(result, dict)
        self.assertIn("duplicates", result)
        self.assertEqual(result["duplicates"], [[0, 1]])

    # dict 以外の入力では TypeError になることを確かめる
    def test_run_rejects_non_dict(self):
        with self.assertRaises(TypeError):
            wire_data_contamination.run(["texts"])

    # texts キーが無い時に ValueError になることを確かめる
    def test_run_requires_texts_key(self):
        with self.assertRaises(ValueError):
            wire_data_contamination.run({"other": []})

    # run が入力の辞書を変更しないことを確かめる
    def test_run_does_not_mutate_input(self):
        params = {"texts": ["a", "A", "b"]}
        before = copy.deepcopy(params)
        wire_data_contamination.run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
