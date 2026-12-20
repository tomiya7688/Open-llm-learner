import copy
import unittest

from wire_dedupe_check import OP_NAME, run


# run の入出力と、入力を変更しないことを確かめる試験
class TestWireDedupeCheck(unittest.TestCase):
    # OP_NAME の値が決めた名前と一致することを確かめる
    def test_op_name_value(self):
        self.assertEqual(OP_NAME, "utility_dedupe_check_op")

    # 同じ文の二つを渡すと、duplicates キーを持つ辞書が返ることを確かめる
    def test_normal_call_returns_duplicates_key(self):
        result = run({"texts": ["同じ文です", "同じ文です"]})
        self.assertIsInstance(result, dict)
        self.assertIn("duplicates", result)
        self.assertEqual(len(result["duplicates"]), 1)

    # dict 以外の入力では TypeError になることを確かめる
    def test_non_dict_input_raises_type_error(self):
        with self.assertRaises(TypeError):
            run(["texts"])

    # texts が無い時は ValueError になることを確かめる
    def test_missing_texts_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"threshold": 0.5})

    # threshold を渡した時に結果が変わることで、引数が渡っていることを確かめる
    def test_threshold_is_passed_through(self):
        texts = ["abcdefgh", "abcdefxy"]
        loose = run({"texts": texts, "threshold": 0.0})
        strict = run({"texts": texts, "threshold": 1.0})
        self.assertEqual(len(loose["duplicates"]), 1)
        self.assertEqual(strict["duplicates"], [])

    # run の後も入力の辞書の内容が変わらないことを確かめる
    def test_input_dict_is_not_mutated(self):
        params = {"texts": ["同じ文です", "同じ文です"], "threshold": 0.9}
        before = copy.deepcopy(params)
        run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
