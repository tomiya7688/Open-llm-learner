import unittest

from neo_yes_no_text import enabled_word


class EnabledWordTest(unittest.TestCase):
    # 正常系: 真は有効、偽は無効
    def test_正常系_真は有効(self):
        self.assertEqual(enabled_word(True), "有効")

    def test_正常系_偽は無効(self):
        self.assertEqual(enabled_word(False), "無効")

    # 拒否系: 整数の 1 と 0 は bool ではないので TypeError
    def test_拒否_整数の1(self):
        with self.assertRaises(TypeError):
            enabled_word(1)

    def test_拒否_整数の0(self):
        with self.assertRaises(TypeError):
            enabled_word(0)


if __name__ == "__main__":
    unittest.main()
