import unittest

from neo_resume_offset_check import neo_resume_offset_check


class NeoResumeOffsetCheckTest(unittest.TestCase):
    # 正常系: 範囲内と境界の値を確認する

    def test_accepts_offset_within_size(self):
        self.assertEqual(neo_resume_offset_check(0, 0), {"ok": True, "problems": []})
        self.assertEqual(neo_resume_offset_check(100, 100), {"ok": True, "problems": []})

    # 拒否系: 範囲外と型違いを確認する

    def test_reports_offset_beyond_size(self):
        self.assertEqual(neo_resume_offset_check(101, 100), {"ok": False, "problems": ["再開位置が範囲外"]})

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_resume_offset_check(-1, 100)
        with self.assertRaises(ValueError):
            neo_resume_offset_check(0, -1)

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            neo_resume_offset_check(True, 100)
        with self.assertRaises(TypeError):
            neo_resume_offset_check(1, 1.0)


if __name__ == "__main__":
    unittest.main()
