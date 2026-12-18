import unittest

from neo_image_size_text import image_size_text


class TestImageSizeText(unittest.TestCase):
    # 正常系: 1 以上の int は「W×H」になる

    def test_1x1は1x1になる(self):
        self.assertEqual(image_size_text(1, 1), "1×1")

    def test_1024x768は1024x768になる(self):
        self.assertEqual(image_size_text(1024, 768), "1024×768")

    def test_幅と高さの順序を保つ(self):
        self.assertEqual(image_size_text(768, 1024), "768×1024")

    def test_同じ値は同じ形になる(self):
        self.assertEqual(image_size_text(512, 512), "512×512")

    def test_大きな値も連結する(self):
        self.assertEqual(image_size_text(10000, 20000), "10000×20000")

    def test_幅1高さ100(self):
        self.assertEqual(image_size_text(1, 100), "1×100")

    def test_乗算記号を使う(self):
        self.assertIn("×", image_size_text(2, 3))

    def test_区切りはx文字ではない(self):
        self.assertNotIn("x", image_size_text(2, 3))

    # 異常系: 型違い・範囲外

    def test_幅が_bool_は_TypeError(self):
        with self.assertRaises(TypeError):
            image_size_text(True, 10)

    def test_高さが_bool_は_TypeError(self):
        with self.assertRaises(TypeError):
            image_size_text(10, False)

    def test_幅が_float_は_TypeError(self):
        with self.assertRaises(TypeError):
            image_size_text(10.0, 10)

    def test_高さが文字列は_TypeError(self):
        with self.assertRaises(TypeError):
            image_size_text(10, "10")

    def test_幅0は_ValueError(self):
        with self.assertRaises(ValueError):
            image_size_text(0, 10)

    def test_高さ負は_ValueError(self):
        with self.assertRaises(ValueError):
            image_size_text(10, -1)

    def test_幅負は_ValueError(self):
        with self.assertRaises(ValueError):
            image_size_text(-5, 10)

    def test_高さ0は_ValueError(self):
        with self.assertRaises(ValueError):
            image_size_text(10, 0)


if __name__ == "__main__":
    unittest.main()
