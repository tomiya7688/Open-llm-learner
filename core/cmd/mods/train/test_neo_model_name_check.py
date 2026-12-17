"""neo_model_name_check の試験。"""

import unittest

from neo_model_name_check import check_model_name


# {
#   "責務": "check_model_name の正常系と拒否系を検査する",
#   "処理": "許可された名前の合格、空・長すぎ・許可外文字の不合格、非 str の TypeError を個別に確かめる"
# }
class CheckModelNameTest(unittest.TestCase):

    # {"責務": "許可された名前が ok になることを確かめる"}
    def test_accepts_valid_names(self):
        self.assertEqual(check_model_name("model-1_a"), {"ok": True, "problems": []})
        self.assertEqual(check_model_name("a" * 20), {"ok": True, "problems": []})

    # {"責務": "空・20文字超・許可外文字を problems に入れ ok を false にすることを確かめる"}
    def test_reports_problems_without_raising(self):
        self.assertFalse(check_model_name("")["ok"])
        self.assertEqual(len(check_model_name("")["problems"]), 1)

        too_long = check_model_name("a" * 21)
        self.assertFalse(too_long["ok"])
        self.assertEqual(too_long["problems"], ["20 文字を超えています"])

        bad_char = check_model_name("a b")
        self.assertFalse(bad_char["ok"])
        self.assertEqual(bad_char["problems"], ["英数字、-、_ 以外の文字が含まれています"])

    # {"責務": "非 str を TypeError で拒否することを確かめる"}
    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            check_model_name(None)
        with self.assertRaises(TypeError):
            check_model_name(123)


if __name__ == "__main__":
    unittest.main()
