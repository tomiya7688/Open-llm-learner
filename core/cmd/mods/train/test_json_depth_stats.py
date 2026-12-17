# json_depth_stats の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"JSON の値の深さと要素数の計算を、正常・壊れた・空の入力で試験する"}}
import unittest

from json_depth_stats import json_depth_stats


class JsonDepthStatsTest(unittest.TestCase):
    # {"責務":{"JsonDepthStatsTest":"json_depth_stats の深さ・要素数・拒否する入力を試験する"}}

    # 試験名: 入れ子の配列とオブジェクトの深さと要素数が正しく数えられる
    def test_nested_value_counts_depth_and_elements(self):
        # {"a": [1, [2]]} は、オブジェクト（深さ 1）、配列（深さ 2）、配列（深さ 3）
        result = json_depth_stats({"a": [1, [2]]})
        self.assertIsInstance(result, dict)
        self.assertEqual(result, {"最大の深さ": 3, "要素数": 4})

    # 試験名: 空の配列とオブジェクトは深さ 1 として数える
    def test_empty_containers_count_as_depth_one(self):
        self.assertEqual(json_depth_stats([]), {"最大の深さ": 1, "要素数": 0})
        self.assertEqual(json_depth_stats({}), {"最大の深さ": 1, "要素数": 0})

    # 試験名: 壊れた入力（キーが文字列でない、NaN、扱えない型）は ValueError になる
    def test_broken_input_raises_value_error(self):
        with self.assertRaises(ValueError):
            json_depth_stats({1: "a"})
        with self.assertRaises(ValueError):
            json_depth_stats([float("nan")])
        with self.assertRaises(ValueError):
            json_depth_stats([{1, 2}])

    # 試験名: 空の入力（スカラーの根）は深さ 0、要素数 0 になる
    def test_scalar_root_has_depth_zero(self):
        self.assertEqual(json_depth_stats(None), {"最大の深さ": 0, "要素数": 0})
        self.assertEqual(json_depth_stats(True), {"最大の深さ": 0, "要素数": 0})


if __name__ == "__main__":
    unittest.main()
