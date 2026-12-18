import unittest

from neo_lora_rank_check import neo_lora_rank_check


class NeoLoraRankCheckTest(unittest.TestCase):
    # 正常系: 範囲の両端と中ほどが ok になることを確認する

    def test_ok_at_bounds_and_inside(self):
        self.assertEqual(neo_lora_rank_check(1), {"ok": True, "problems": []})
        self.assertEqual(neo_lora_rank_check(16), {"ok": True, "problems": []})
        self.assertEqual(neo_lora_rank_check(256), {"ok": True, "problems": []})

    # 異常系: 範囲外の問題と、型違いの拒否を確認する

    def test_problem_when_out_of_range(self):
        self.assertEqual(
            neo_lora_rank_check(0), {"ok": False, "problems": ["ランクの範囲外"]}
        )
        self.assertEqual(
            neo_lora_rank_check(257), {"ok": False, "problems": ["ランクの範囲外"]}
        )

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_lora_rank_check(True)
        with self.assertRaises(TypeError):
            neo_lora_rank_check(8.0)


if __name__ == "__main__":
    unittest.main()
