# 判断: 純粋関数。副作用なし。
import unittest

from neo_model_size_class_label import neo_model_size_class_label


class TestNeoModelSizeClassLabel(unittest.TestCase):
    # 正常系: 四つの識別子がそれぞれの日本語になる

    def test_labels(self):
        self.assertEqual(neo_model_size_class_label("tiny"), "極小")
        self.assertEqual(neo_model_size_class_label("small"), "小")
        self.assertEqual(neo_model_size_class_label("medium"), "中")
        self.assertEqual(neo_model_size_class_label("large"), "大")

    # 範囲境界: 表に無い値（大文字や空文字を含む）は ValueError

    def test_unknown_value_raises_value_error(self):
        for value in ("", "XL", "Tiny", "huge"):
            with self.assertRaises(ValueError):
                neo_model_size_class_label(value)

    # 型エラー: 文字列でない値は TypeError

    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_model_size_class_label(None)
        with self.assertRaises(TypeError):
            neo_model_size_class_label(1)


if __name__ == "__main__":
    unittest.main()
