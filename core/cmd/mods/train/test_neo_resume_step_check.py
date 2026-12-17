import unittest

from neo_resume_step_check import resume_step_check


class ResumeStepCheckTest(unittest.TestCase):
    # {"責務": {"ResumeStepCheckTest": "resume_step_check の範囲判定と拒否する入力を試験する"}}

    # 正常系: 範囲内（両端を含む）は ok になることを確認する

    def test_zero_is_in_range(self):
        self.assertEqual(resume_step_check(0, 10), {"ok": True, "problems": []})

    def test_total_is_in_range(self):
        self.assertEqual(resume_step_check(10, 10), {"ok": True, "problems": []})

    def test_middle_is_in_range(self):
        self.assertEqual(resume_step_check(5, 10), {"ok": True, "problems": []})

    def test_total_one_zero_is_in_range(self):
        self.assertEqual(resume_step_check(0, 1), {"ok": True, "problems": []})

    def test_total_one_one_is_in_range(self):
        self.assertEqual(resume_step_check(1, 1), {"ok": True, "problems": []})

    def test_large_values_in_range(self):
        self.assertEqual(resume_step_check(1000000, 1000000), {"ok": True, "problems": []})

    def test_result_has_ok_and_problems_keys(self):
        self.assertEqual(set(resume_step_check(3, 5).keys()), {"ok", "problems"})

    def test_problems_is_empty_list_when_ok(self):
        self.assertEqual(resume_step_check(2, 5)["problems"], [])

    # 異常系: 範囲外は ok false、総ステップ不正は ValueError、型違いは TypeError

    def test_negative_step_is_out_of_range(self):
        self.assertEqual(
            resume_step_check(-1, 10), {"ok": False, "problems": ["再開位置が範囲外"]}
        )

    def test_step_above_total_is_out_of_range(self):
        self.assertEqual(
            resume_step_check(11, 10), {"ok": False, "problems": ["再開位置が範囲外"]}
        )

    def test_total_zero_is_rejected(self):
        with self.assertRaises(ValueError):
            resume_step_check(0, 0)

    def test_total_negative_is_rejected(self):
        with self.assertRaises(ValueError):
            resume_step_check(0, -1)

    def test_bool_step_is_rejected(self):
        with self.assertRaises(TypeError):
            resume_step_check(True, 10)

    def test_bool_total_is_rejected(self):
        with self.assertRaises(TypeError):
            resume_step_check(1, True)

    def test_float_step_is_rejected(self):
        with self.assertRaises(TypeError):
            resume_step_check(1.0, 10)

    def test_str_and_none_are_rejected(self):
        with self.assertRaises(TypeError):
            resume_step_check("5", 10)
        with self.assertRaises(TypeError):
            resume_step_check(5, None)


if __name__ == "__main__":
    unittest.main()
