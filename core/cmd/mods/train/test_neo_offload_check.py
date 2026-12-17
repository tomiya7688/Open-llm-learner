# test_neo_offload_check の試験。正常系と拒否系を確かめる。標準ライブラリ unittest のみ。ネットワークとファイル I/O は使わない。

import unittest

from neo_offload_check import check_offload


# {"責務": {"CheckOffloadTest": "check_offload の合計判定、超過分、型違い、範囲外を確かめる"},
#  "処理": ["合計が上限以下で ok になることを確かめる", "上限ちょうどは ok になることを確かめる", "超過時に超過分が入ることを確かめる", "型違い・範囲外・必須キー欠落が拒否されることを確かめる"]}
class CheckOffloadTest(unittest.TestCase):
    # 正常: 合計が上限以下なら ok で、合計が入る
    def test_within_limit_is_ok(self):
        result = check_offload([{"name": "a", "vram_mb": 300}, {"name": "b", "vram_mb": 200}], 600)
        self.assertEqual(result, {"ok": True, "total_mb": 500})

    # 正常: 合計がちょうど上限なら ok。空の予定は合計 0 で ok
    def test_equal_limit_and_empty_plan(self):
        self.assertEqual(
            check_offload([{"name": "a", "vram_mb": 500}], 500),
            {"ok": True, "total_mb": 500},
        )
        self.assertEqual(check_offload([], 1), {"ok": True, "total_mb": 0})

    # 正常: 合計が上限を超えると ok は False で、超過分が入る
    def test_over_limit_reports_excess(self):
        result = check_offload([{"name": "a", "vram_mb": 700}], 500)
        self.assertEqual(result, {"ok": False, "total_mb": 700, "over_mb": 200})

    # 拒否: 上限が bool や 0 だと TypeError・ValueError、plan が tuple だと TypeError
    def test_bad_limit_and_plan(self):
        with self.assertRaises(TypeError):
            check_offload([], True)
        with self.assertRaises(ValueError):
            check_offload([], 0)
        with self.assertRaises(TypeError):
            check_offload(({"name": "a", "vram_mb": 1},), 10)

    # 拒否: 負の vram_mb・空の name は ValueError、vram_mb の型違いは TypeError
    def test_bad_items(self):
        with self.assertRaises(ValueError):
            check_offload([{"name": "a", "vram_mb": -1}], 10)
        with self.assertRaises(ValueError):
            check_offload([{"name": "", "vram_mb": 1}], 10)
        with self.assertRaises(TypeError):
            check_offload([{"name": "a", "vram_mb": 1.5}], 10)


if __name__ == "__main__":
    unittest.main()
