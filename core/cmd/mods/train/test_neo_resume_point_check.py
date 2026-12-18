import unittest

from neo_resume_point_check import neo_resume_point_check


class NeoResumePointCheckTest(unittest.TestCase):
    # 正常系: 再開 step が総 step 未満なら ok
    def test_ok_when_step_before_total(self):
        self.assertEqual(neo_resume_point_check(10, 100), {"ok": True, "problems": []})

    # 境界: step 0 は先頭から再開できるので ok
    def test_ok_at_zero(self):
        self.assertTrue(neo_resume_point_check(0, 1)["ok"])

    # 境界: step が総 step と同じなら問題
    def test_problem_when_step_equals_total(self):
        self.assertEqual(
            neo_resume_point_check(100, 100),
            {"ok": False, "problems": ["再開位置が終わりを超える"]},
        )

    # 境界: step が総 step を超えても問題
    def test_problem_when_step_exceeds_total(self):
        self.assertFalse(neo_resume_point_check(101, 100)["ok"])

    # 型エラー: bool は int として扱わない
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_resume_point_check(True, 10)
        with self.assertRaises(TypeError):
            neo_resume_point_check(0, True)

    # 型エラー: float は TypeError
    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_resume_point_check(1.5, 10)

    # 範囲外: 負の step と 0 の総 step は ValueError
    def test_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_resume_point_check(-1, 10)
        with self.assertRaises(ValueError):
            neo_resume_point_check(0, 0)


if __name__ == "__main__":
    unittest.main()
