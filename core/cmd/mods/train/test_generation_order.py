"""checkpoint_retention.check_generation_order の単体試験。

標準ライブラリの unittest だけを使う。
実行: cd core/cmd/mods/train && python3 -m unittest test_generation_order -q
"""

import unittest

import checkpoint_retention as cr


# GenerationOrderTest
# {"責務":"既存の世代名の列の検査が、昇順の正しい列を通し、形式違い・逆順・重複を警告することを確かめる"}
class GenerationOrderTest(unittest.TestCase):
    def test_order_check_accepts_sorted_and_reports_bad_names(self):
        # 正しい列（保存間隔による欠番は許す）は ok
        names = [cr.generation_name(s) for s in (0, 100, 200)]
        self.assertTrue(cr.check_generation_order(names)["ok"])
        # 逆順・重複は警告
        self.assertFalse(cr.check_generation_order([cr.generation_name(5), cr.generation_name(3)])["ok"])
        self.assertFalse(cr.check_generation_order([cr.generation_name(5), cr.generation_name(5)])["ok"])
        # 形式違い（layer_0001 形式など）は警告
        result = cr.check_generation_order(["layer_0001"])
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["errors"]), 1)
        with self.assertRaises(ValueError):
            cr.check_generation_order("checkpoint-step00000001.pt")


if __name__ == "__main__":
    unittest.main()
