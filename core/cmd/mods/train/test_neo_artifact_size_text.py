import unittest

from neo_artifact_size_text import artifact_size_text


class ArtifactSizeTextTest(unittest.TestCase):
    # 正常系: B の整数表示と各単位の小数 1 桁表示を確認する

    def test_bytes_shown_as_integer(self):
        self.assertEqual(artifact_size_text(512), "約 512 B")
        self.assertEqual(artifact_size_text(0), "約 0 B")

    def test_kilobytes_and_megabytes(self):
        self.assertEqual(artifact_size_text(1536), "約 1.5 KB")
        self.assertEqual(artifact_size_text(1572864), "約 1.5 MB")

    # 境界値: 単位の切り替わりと繰り上げを確認する

    def test_boundary_between_bytes_and_kilobytes(self):
        self.assertEqual(artifact_size_text(1023), "約 1023 B")
        self.assertEqual(artifact_size_text(1024), "約 1.0 KB")

    def test_rounding_carries_to_next_unit(self):
        # 1048575 バイトは 1023.999 KB で、小数 1 桁に丸めると 1024.0 になるため MB に繰り上げる
        self.assertEqual(artifact_size_text(1048575), "約 1.0 MB")

    def test_rounds_half_up(self):
        # 1280 バイトは 1.25 KB で、.5 は切り上げて 1.3 KB になる
        self.assertEqual(artifact_size_text(1280), "約 1.3 KB")

    def test_terabytes_do_not_go_further(self):
        self.assertEqual(artifact_size_text(1024 ** 4), "約 1.0 TB")
        self.assertEqual(artifact_size_text(1024 ** 5), "約 1024.0 TB")

    # 拒否系: 型違いと負の値を確認する

    def test_negative_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            artifact_size_text(-1)

    def test_bool_and_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            artifact_size_text(True)
        with self.assertRaises(TypeError):
            artifact_size_text(1.5)
        with self.assertRaises(TypeError):
            artifact_size_text("1024")


if __name__ == "__main__":
    unittest.main()
