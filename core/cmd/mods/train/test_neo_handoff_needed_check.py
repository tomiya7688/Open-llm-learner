import unittest

from neo_handoff_needed_check import neo_handoff_needed_check


class NeoHandoffNeededCheckTest(unittest.TestCase):
    # 正常系: 基準未満は ok、基準以上は引き継ぎを促すことを確認する

    def test_below_threshold_is_ok(self):
        self.assertEqual(neo_handoff_needed_check(149999), {"ok": True, "problems": []})

    def test_at_or_above_threshold_needs_handoff(self):
        self.assertEqual(
            neo_handoff_needed_check(150000),
            {"ok": False, "problems": ["引き継ぎが必要"]},
        )

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_handoff_needed_check(-1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_handoff_needed_check(True)
        with self.assertRaises(TypeError):
            neo_handoff_needed_check(1.0)


if __name__ == "__main__":
    unittest.main()
