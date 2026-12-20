"""wire_storage_warning の配信 op の試験です。"""

import unittest

from wire_storage_warning import OP_NAME, run


class WireStorageWarningTest(unittest.TestCase):
    # 試験の共通の前提を確かめる

    def test_op_name(self):
        # 配信 op の名前が仕様どおりか確かめる
        self.assertEqual(OP_NAME, "utility_storage_warning_op")

    def test_insufficient_returns_warning_text(self):
        # 空きが足りなければ警告文を返すか確かめる
        result = run({"free_bytes": 100, "needed_bytes": 100})
        self.assertIsInstance(result["warning"], str)
        self.assertIn("空き 100 バイト", result["warning"])

    def test_sufficient_returns_none(self):
        # 空きが十分なら warning は None になるか確かめる
        self.assertEqual(run({"free_bytes": 1000, "needed_bytes": 100}), {"warning": None})

    def test_equal_to_margin_boundary_returns_none(self):
        # 余裕を含めた量ちょうどなら足りているとみなすか確かめる。
        # 0.25 は二進数で正確に表せるので、100 * 1.25 = 125.0 となり境界が崩れない
        self.assertEqual(
            run({"free_bytes": 125, "needed_bytes": 100, "margin": 0.25}),
            {"warning": None},
        )

    def test_margin_omitted_uses_default(self):
        # margin の省略と既定値 0.1 の指定が同じ結果になるか確かめる
        self.assertEqual(
            run({"free_bytes": 105, "needed_bytes": 100}),
            run({"free_bytes": 105, "needed_bytes": 100, "margin": 0.1}),
        )

    def test_margin_changes_result(self):
        # margin を大きくすると警告になる境界が変わるか確かめる
        self.assertIsNone(run({"free_bytes": 105, "needed_bytes": 100, "margin": 0.0})["warning"])
        self.assertIsNotNone(run({"free_bytes": 105, "needed_bytes": 100, "margin": 0.5})["warning"])

    def test_params_not_dict_raises_type_error(self):
        # params が dict でなければ TypeError にするか確かめる
        with self.assertRaises(TypeError):
            run([("free_bytes", 1000), ("needed_bytes", 100)])

    def test_missing_required_key_raises_value_error(self):
        # 必須キーが無ければ ValueError にするか確かめる
        with self.assertRaises(ValueError):
            run({"needed_bytes": 100})
        with self.assertRaises(ValueError):
            run({"free_bytes": 1000})
        with self.assertRaises(ValueError):
            run({})

    def test_negative_free_bytes_raises_value_error(self):
        # 負の空き容量は公開関数の ValueError をそのまま伝えるか確かめる
        with self.assertRaises(ValueError):
            run({"free_bytes": -1, "needed_bytes": 100})

    def test_invalid_margin_raises_value_error(self):
        # 負の余裕は公開関数の ValueError をそのまま伝えるか確かめる
        with self.assertRaises(ValueError):
            run({"free_bytes": 1000, "needed_bytes": 100, "margin": -0.1})

    def test_bool_value_raises_value_error(self):
        # bool は整数として扱わず ValueError のまま伝えるか確かめる
        with self.assertRaises(ValueError):
            run({"free_bytes": True, "needed_bytes": 100})


if __name__ == "__main__":
    unittest.main()
