"""wire_bilingual_pair の単体試験。"""

import copy
import unittest

import wire_bilingual_pair


class WireBilingualPairTest(unittest.TestCase):
    # 操作名の値が固定の文字列であることを確認する
    def test_op_name_value(self):
        self.assertEqual(wire_bilingual_pair.OP_NAME, "utility_bilingual_pair_op")

    # 正しい組を1つ渡すと problems キーを持つ dict が返ることを確認する
    def test_normal_call_returns_problems_key(self):
        result = wire_bilingual_pair.run({"pairs": [("こんにちは", "Hello")]})
        self.assertIsInstance(result, dict)
        self.assertIn("problems", result)

    # dict 以外の入力で TypeError になることを確認する
    def test_non_dict_input_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_bilingual_pair.run(["pairs"])

    # pairs キーがない場合に ValueError になることを確認する
    def test_missing_pairs_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_bilingual_pair.run({})

    # 入力 dict が呼び出し後も変わらないことを確認する
    def test_input_dict_not_mutated(self):
        params = {"pairs": [("こんにちは", "Hello"), ("", "")]}
        snapshot = copy.deepcopy(params)
        wire_bilingual_pair.run(params)
        self.assertEqual(params, snapshot)


if __name__ == "__main__":
    unittest.main()
