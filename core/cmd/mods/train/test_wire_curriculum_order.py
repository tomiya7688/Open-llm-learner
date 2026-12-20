# wire_curriculum_order のオペレーション接続を検証する単体試験。
import copy
import unittest

import wire_curriculum_order


class TestWireCurriculumOrder(unittest.TestCase):
    # OP_NAME の値を確かめる。
    def test_op_name_value(self):
        # OP_NAME が想定どおりの文字列であることを確かめる。
        self.assertEqual(wire_curriculum_order.OP_NAME, "utility_curriculum_order_op")

    def test_normal_call_returns_order_key(self):
        # 正常な入力で dict が返り、order キーに文字数順の index が入ることを確かめる。
        result = wire_curriculum_order.run({"texts": ["ccc", "a", "bb"]})
        self.assertIsInstance(result, dict)
        self.assertIn("order", result)
        self.assertEqual(result["order"], [1, 2, 0])

    def test_non_dict_input_raises_type_error(self):
        # dict 以外の入力では TypeError になることを確かめる。
        with self.assertRaises(TypeError):
            wire_curriculum_order.run(["texts"])
        with self.assertRaises(TypeError):
            wire_curriculum_order.run(None)

    def test_missing_texts_raises_value_error(self):
        # texts キーが無い dict では ValueError になることを確かめる。
        with self.assertRaises(ValueError):
            wire_curriculum_order.run({"other": []})

    def test_input_dict_is_not_mutated(self):
        # 実行後も入力 dict の内容が変わっていないことを確かめる。
        params = {"texts": ["xyz", "a"]}
        snapshot = copy.deepcopy(params)
        wire_curriculum_order.run(params)
        self.assertEqual(params, snapshot)


if __name__ == "__main__":
    unittest.main()
