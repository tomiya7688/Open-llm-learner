import unittest

from neo_version_bump_text import bump_version_text


class VersionBumpTextTest(unittest.TestCase):
    # 正常系: 部位ごとに一つ上がり、下位が 0 に戻ることを確認する

    def test_default_bumps_patch(self):
        self.assertEqual(bump_version_text("1.2.3"), "1.2.4")

    def test_explicit_patch(self):
        self.assertEqual(bump_version_text("1.2.3", "patch"), "1.2.4")

    def test_minor_resets_patch(self):
        self.assertEqual(bump_version_text("1.2.3", "minor"), "1.3.0")

    def test_major_resets_minor_and_patch(self):
        self.assertEqual(bump_version_text("1.2.3", "major"), "2.0.0")

    def test_zero_version_patch(self):
        self.assertEqual(bump_version_text("0.0.0"), "0.0.1")

    def test_multi_digit_minor_carries_text_correctly(self):
        self.assertEqual(bump_version_text("10.9.9", "minor"), "10.10.0")

    def test_major_with_nines(self):
        self.assertEqual(bump_version_text("9.9.9", "major"), "10.0.0")

    def test_major_on_zero_minor_and_patch(self):
        self.assertEqual(bump_version_text("1.0.0", "major"), "2.0.0")

    # 拒否系: 形式違い・未知の部位・型違いを確認する

    def test_rejects_two_parts(self):
        with self.assertRaises(ValueError):
            bump_version_text("1.2")

    def test_rejects_four_parts(self):
        with self.assertRaises(ValueError):
            bump_version_text("1.2.3.4")

    def test_rejects_v_prefix(self):
        with self.assertRaises(ValueError):
            bump_version_text("v1.2.3")

    def test_rejects_surrounding_space(self):
        with self.assertRaises(ValueError):
            bump_version_text(" 1.2.3")

    def test_rejects_non_numeric_part(self):
        with self.assertRaises(ValueError):
            bump_version_text("1.2.x")

    def test_rejects_suffix(self):
        with self.assertRaises(ValueError):
            bump_version_text("1.2.3-beta")

    def test_rejects_unknown_part(self):
        with self.assertRaises(ValueError):
            bump_version_text("1.2.3", "build")

    def test_rejects_non_string_version_and_part(self):
        with self.assertRaises(TypeError):
            bump_version_text(123)
        with self.assertRaises(TypeError):
            bump_version_text("1.2.3", True)


if __name__ == "__main__":
    unittest.main()
