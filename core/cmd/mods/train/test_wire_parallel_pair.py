"""wire_parallel_pair の配信 op の試験です。"""

import unittest

from wire_parallel_pair import OP_NAME, run


class WireParallelPairTest(unittest.TestCase):
    # 試験の共通の前提を確かめる

    def test_op_name(self):
        # 配信 op の名前が仕様どおりか確かめる
        self.assertEqual(OP_NAME, "utility_parallel_pair_op")

    def test_valid_pairs_have_no_problems(self):
        # 問題のない組では問題の一覧が空になるか確かめる
        result = run({"pairs": [["Hello world", "こんにちは世界"]]})
        self.assertEqual(result, {"problems": []})

    def test_detects_empty_and_duplicate(self):
        # 空の訳文と重複を指摘するか確かめる
        result = run({"pairs": [["cat", "猫"], ["cat", "猫"], ["dog", "  "]]})
        self.assertEqual(
            result,
            {"problems": ["2 件目: 1 件目と同じ組です（重複）", "3 件目: 訳文が空です"]},
        )

    def test_max_ratio_is_applied(self):
        # max_ratio を指定した時にその上限で長さ比を判定するか確かめる
        pairs = [["ab", "abcdef"]]
        self.assertEqual(run({"pairs": pairs}), {"problems": []})
        result = run({"pairs": pairs, "max_ratio": 2.0})
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("長さ比", result["problems"][0])

    def test_missing_required_key_raises_value_error(self):
        # 必須キー pairs が無い時に ValueError になるか確かめる
        with self.assertRaises(ValueError):
            run({"max_ratio": 4.0})

    def test_non_dict_params_raises_type_error(self):
        # params が dict でない時に TypeError になるか確かめる
        for bad in (None, [], "pairs", 1):
            with self.subTest(params=bad):
                with self.assertRaises(TypeError):
                    run(bad)

    def test_invalid_pairs_value_error_passes_through(self):
        # 組の形が誤っている時に check_pairs の ValueError をそのまま伝えるか確かめる
        with self.assertRaises(ValueError):
            run({"pairs": [["only one"]]})


if __name__ == "__main__":
    unittest.main()
