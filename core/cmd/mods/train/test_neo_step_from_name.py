"""neo_step_from_name の試験。"""

import unittest

from neo_step_from_name import step_from_name


# {
#   "責務": "step_from_name の正常系と拒否系を検査する",
#   "処理": "正しい形からの変換、形の違い、型違いを個別に確かめる"
# }
class StepFromNameTest(unittest.TestCase):

    # {"責務": "正しい形から歩数が取り出せることを確かめる"}
    def test_parses_valid_names(self):
        self.assertEqual(step_from_name("step-00000100"), 100)
        self.assertEqual(step_from_name("step-00000000"), 0)
        self.assertEqual(step_from_name("step-12345678"), 12345678)

    # {"責務": "桁数や接頭辞が違う名前を ValueError で拒否することを確かめる"}
    def test_rejects_bad_shape(self):
        for name in ["step-100", "step-0000010a", "STEP-00000100", " step-00000100", "step-000001000"]:
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    step_from_name(name)

    # {"責務": "非 str を TypeError で拒否することを確かめる"}
    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            step_from_name(100)
        with self.assertRaises(TypeError):
            step_from_name(None)


if __name__ == "__main__":
    unittest.main()
