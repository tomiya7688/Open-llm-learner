"""assist_ops_issue_n.py の単体試験。"""

import unittest

from assist_ops_issue_n import OPS, run_space_count, run_space_mix


class OpsTableTest(unittest.TestCase):
    # 対応表に2つの操作名が登録されている
    def test_ops_keys(self):
        self.assertEqual(set(OPS), {"utility_space_count", "utility_space_mix"})

    # 対応表の値は実行関数そのものである
    def test_ops_values(self):
        self.assertIs(OPS["utility_space_count"], run_space_count)
        self.assertIs(OPS["utility_space_mix"], run_space_mix)


class RunSpaceCountTest(unittest.TestCase):
    # 種別2・幅2・深さ3の総数は 64
    def test_count(self):
        result = run_space_count({"kinds": ["attention", "ssm"], "depth": 3, "widths": [16, 32]})
        self.assertEqual(result, {"count": 64})

    # 必須キーが不足していれば ValueError になり、不足キー名を含む
    def test_missing_key(self):
        with self.assertRaises(ValueError) as ctx:
            run_space_count({"kinds": ["mlp"], "widths": [8]})
        self.assertIn("depth", str(ctx.exception))

    # params が辞書でなければ TypeError
    def test_non_dict_params(self):
        with self.assertRaises(TypeError):
            run_space_count(["kinds", "depth", "widths"])


class RunSpaceMixTest(unittest.TestCase):
    # 正しいブロック列から混合比を返す
    def test_mix(self):
        params = {
            "architecture": [
                {"kind": "attention", "width": 8},
                {"kind": "attention", "width": 8},
                {"kind": "ssm", "width": 8},
            ]
        }
        self.assertEqual(run_space_mix(params), {"mix": {"attention": 2, "ssm": 1}})

    # architecture キーがなければ ValueError
    def test_missing_architecture(self):
        with self.assertRaises(ValueError):
            run_space_mix({})

    # 不正なブロックが含まれれば ValueError
    def test_invalid_block(self):
        with self.assertRaises(ValueError):
            run_space_mix({"architecture": [{"kind": "mlp", "width": 0}]})

    # architecture が空なら ValueError
    def test_empty_architecture(self):
        with self.assertRaises(ValueError):
            run_space_mix({"architecture": []})

    # params が辞書でなければ TypeError
    def test_non_dict_params(self):
        with self.assertRaises(TypeError):
            run_space_mix([])


if __name__ == "__main__":
    unittest.main()
