"""neo_keep_oldest の試験。"""

import unittest

from neo_keep_oldest import names_to_delete


# {
#   "責務": "names_to_delete の正常系と拒否系を検査する",
#   "処理": "古い順の削除、保持数以内の空結果、型違い、形の違い、保持数の不正を個別に確かめる"
# }
class NamesToDeleteTest(unittest.TestCase):

    # {"責務": "保持数を超える分を歩数の昇順で返すことを確かめる"}
    def test_returns_oldest_excess_in_ascending_order(self):
        names = ["step-00000300", "step-00000100", "step-00000200", "step-00000400"]
        self.assertEqual(
            names_to_delete(names, 2),
            ["step-00000100", "step-00000200"],
        )

    # {"責務": "保持数以内なら空リストを返すことを確かめる"}
    def test_returns_empty_when_within_keep(self):
        self.assertEqual(names_to_delete(["step-00000001"], 1), [])
        self.assertEqual(names_to_delete([], 3), [])

    # {"責務": "形の違う名前を ValueError で拒否することを確かめる"}
    def test_rejects_bad_name_shape(self):
        with self.assertRaises(ValueError):
            names_to_delete(["step-100", "step-00000200"], 1)

    # {"責務": "型違いと保持数の不正を拒否することを確かめる"}
    def test_rejects_wrong_types_and_bad_keep(self):
        with self.assertRaises(TypeError):
            names_to_delete(("step-00000001",), 1)
        with self.assertRaises(TypeError):
            names_to_delete(["step-00000001"], True)
        with self.assertRaises(ValueError):
            names_to_delete(["step-00000001"], 0)


if __name__ == "__main__":
    unittest.main()
