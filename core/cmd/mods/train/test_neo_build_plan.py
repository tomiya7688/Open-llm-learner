# neo_build_plan の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_build_plan import build_plan


# {"責務":{"BuildPlanTest":"build_plan の正常な計画、問題の報告、不正・空の入力を確かめる"},
#  "処理":["正常な入力で ok と配置が出ることを確かめる","層構成や層の数の問題で ok が False・placement が None になることを確かめる","不正な区分・型・容量が例外になることを確かめる"]}
class BuildPlanTest(unittest.TestCase):
    # 正常: 層構成と層の数が合えば、配置を含む計画が ok になる
    def test_valid_input_gives_placement(self):
        result = build_plan("gpu_low", "M W G", 120, 60, [100, 50, 80], [0, 1, 2])
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])
        self.assertEqual(result["tier"], "gpu_low")
        self.assertEqual(result["layers"], "M W G")
        self.assertEqual(result["placement"], {"vram": [0], "ram": [1], "storage": [2]})

    # 正常: 4 種の区分はどれも受け付ける
    def test_all_tiers_are_accepted(self):
        for tier in ("cpu_only", "gpu_low", "gpu_mid", "gpu_high"):
            self.assertTrue(build_plan(tier, "G", 10, 10, [1], [0])["ok"])

    # 問題: 層構成に未知の文字があれば ok が False で、配置は None
    def test_bad_composition_reports_problem(self):
        result = build_plan("gpu_mid", "M X G", 10, 10, [1, 1, 1], [0, 1, 2])
        self.assertFalse(result["ok"])
        self.assertIsNone(result["placement"])
        self.assertTrue(any("X" in problem for problem in result["problems"]))

    # 問題: 最後の層が G か A でなければ、その問題を報告する
    def test_last_layer_must_be_final(self):
        result = build_plan("gpu_mid", "G M", 10, 10, [1, 1], [0, 1])
        self.assertFalse(result["ok"])
        self.assertIsNone(result["placement"])

    # 問題: 層の数と layer_bytes の長さが違えば問題を入れ、配置は None
    def test_layer_count_mismatch_reports_problem(self):
        result = build_plan("cpu_only", "M W G", 10, 10, [1, 1], [0, 1])
        self.assertFalse(result["ok"])
        self.assertIsNone(result["placement"])
        self.assertEqual(len(result["problems"]), 1)

    # 問題: 層構成の問題と層の数の問題は、両方とも問題に入る
    def test_both_problems_are_reported(self):
        result = build_plan("cpu_only", "M X", 10, 10, [1], [0])
        self.assertFalse(result["ok"])
        self.assertGreaterEqual(len(result["problems"]), 2)

    # 空: 層構成が空文字なら、層が無いという問題になる
    def test_empty_layers_is_a_problem(self):
        result = build_plan("cpu_only", "", 10, 10, [], [])
        self.assertFalse(result["ok"])
        self.assertIsNone(result["placement"])

    # 不正: 区分が 4 種以外なら ValueError
    def test_unknown_tier_raises_value_error(self):
        with self.assertRaises(ValueError):
            build_plan("gpu_ultra", "G", 10, 10, [1], [0])

    # 不正: 区分・層構成が文字列でない、または容量が整数でなければ TypeError
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            build_plan(1, "G", 10, 10, [1], [0])
        with self.assertRaises(TypeError):
            build_plan("cpu_only", 5, 10, 10, [1], [0])
        with self.assertRaises(TypeError):
            build_plan("cpu_only", "G", 10.0, 10, [1], [0])

    # 不正: 使う順が添字の並べ替えでなければ、place_layers の ValueError が出る
    def test_invalid_use_order_raises_value_error(self):
        with self.assertRaises(ValueError):
            build_plan("cpu_only", "G", 10, 10, [1], [0, 0])


if __name__ == "__main__":
    unittest.main()
