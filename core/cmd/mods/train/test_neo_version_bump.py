# neo_version_bump の試験。正常系と拒否系を unittest で確かめる。
import unittest

from neo_version_bump import bump_version


class BumpVersionTest(unittest.TestCase):
    # 正常系: 区分ごとに一つ上げ、下の番号を 0 に戻すこと

    def test_major_resets_minor_and_patch(self):
        # 『1.2.3』の major は『2.0.0』
        self.assertEqual(bump_version("1.2.3", "major"), "2.0.0")

    def test_minor_resets_patch(self):
        # 『1.2.3』の minor は『1.3.0』
        self.assertEqual(bump_version("1.2.3", "minor"), "1.3.0")

    def test_patch_increments_last_part(self):
        # 『1.2.3』の patch は『1.2.4』
        self.assertEqual(bump_version("1.2.3", "patch"), "1.2.4")

    # 拒否系: 形違い・未知の区分・型違いを拒否すること

    def test_rejects_wrong_shape(self):
        # 数字が二つしかない形、改行の付いた形は ValueError
        with self.assertRaises(ValueError):
            bump_version("1.2", "patch")
        with self.assertRaises(ValueError):
            bump_version("1.2.3\n", "patch")

    def test_rejects_unknown_part(self):
        # 未知の区分は ValueError
        with self.assertRaises(ValueError):
            bump_version("1.2.3", "build")

    def test_rejects_non_string(self):
        # 数値の version は TypeError
        with self.assertRaises(TypeError):
            bump_version(123, "patch")


if __name__ == "__main__":
    unittest.main()
