"""wire_csv_profile の run と OP_NAME を確かめる単体試験。"""

import copy
import unittest

import wire_csv_profile


class WireCsvProfileTest(unittest.TestCase):
    # 操作名が決められた値のままであることを確かめる
    def test_op_name_value(self):
        self.assertEqual(wire_csv_profile.OP_NAME, "utility_csv_profile_op")

    # 小さな CSV を渡すと profile キーを持つ dict が返ることを確かめる
    def test_run_returns_profile_for_small_csv(self):
        result = wire_csv_profile.run({"csv_text": "name,age\nAda,36\nBob,\n"})
        self.assertIsInstance(result, dict)
        self.assertIn("profile", result)
        profile = result["profile"]
        self.assertEqual(profile["rows"], 2)
        self.assertEqual([c["name"] for c in profile["columns"]], ["name", "age"])
        self.assertEqual(profile["columns"][1]["missing"], 1)

    # dict 以外の入力では TypeError になることを確かめる
    def test_non_dict_input_raises_type_error(self):
        for bad in ["a,b\n1,2\n", None, ["csv_text"], 12]:
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    wire_csv_profile.run(bad)

    # csv_text が無い場合は ValueError になることを確かめる
    def test_missing_csv_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_csv_profile.run({})
        with self.assertRaises(ValueError):
            wire_csv_profile.run({"other": "a,b\n1,2\n"})

    # 入力 dict が run の前後で変わらないことを確かめる
    def test_input_dict_is_not_mutated(self):
        params = {"csv_text": "x,y\n1,2\n", "extra": [1, 2]}
        before = copy.deepcopy(params)
        wire_csv_profile.run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
