# neo_cmd_plan の試験。段階の件数と層の一行、欠けや型違いの拒否を確かめる。標準ライブラリ unittest のみ。ネットワークとファイル I/O は使わない。

import unittest

from neo_cmd_plan import plan_line


# {"責務":{"PlanLineTest":"plan_line の一行の内容と、不正な計画の拒否を確かめる"},
#  "処理":["段階の件数と層が「段階 N 件・層 XXX」の形になることを確かめる","stages や layers の欠け・型違い・空の層が例外になることを確かめる"]}
class PlanLineTest(unittest.TestCase):
    # 正常: 段階 3 件と層 MMMG の一行になる
    def test_plan_line(self):
        self.assertEqual(plan_line({"stages": [1, 2, 3], "layers": "MMMG"}), "段階 3 件・層 MMMG")

    # 正常: 段階が空のリストなら件数 0 として扱う
    def test_empty_stages(self):
        self.assertEqual(plan_line({"stages": [], "layers": "G"}), "段階 0 件・層 G")

    # 拒否: stages や layers が無いと ValueError になる
    def test_missing_keys_are_rejected(self):
        with self.assertRaises(ValueError):
            plan_line({"layers": "MMMG"})
        with self.assertRaises(ValueError):
            plan_line({"stages": []})

    # 拒否: stages がリストでない、layers が str でない時は TypeError になる
    def test_wrong_types_are_rejected(self):
        with self.assertRaises(TypeError):
            plan_line({"stages": "123", "layers": "MMMG"})
        with self.assertRaises(TypeError):
            plan_line({"stages": [], "layers": 4})

    # 拒否: layers が空白だけの時は ValueError になる
    def test_blank_layers_is_rejected(self):
        with self.assertRaises(ValueError):
            plan_line({"stages": [], "layers": "  "})


if __name__ == "__main__":
    unittest.main()
