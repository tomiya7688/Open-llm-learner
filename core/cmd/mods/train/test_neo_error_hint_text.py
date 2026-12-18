import unittest

from neo_error_hint_text import neo_error_hint_text


class NeoErrorHintTextTest(unittest.TestCase):
    # 正常系: 4 種のエラーを説明文にする

    def test_maps_each_kind(self):
        self.assertEqual(neo_error_hint_text("memory"), "メモリ不足")
        self.assertEqual(neo_error_hint_text("disk"), "空き容量不足")
        self.assertEqual(neo_error_hint_text("network"), "通信エラー")
        self.assertEqual(neo_error_hint_text("gpu"), "GPU エラー")

    # 境界: 大文字や空文字は別の値として拒否する

    def test_case_and_empty_are_not_normalized(self):
        with self.assertRaises(ValueError):
            neo_error_hint_text("GPU")
        with self.assertRaises(ValueError):
            neo_error_hint_text("")

    # 拒否系: 未知の種類は ValueError、型違い（bool を含む）は TypeError

    def test_rejects_unknown_kind(self):
        with self.assertRaises(ValueError):
            neo_error_hint_text("cpu")

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_error_hint_text(True)
        with self.assertRaises(TypeError):
            neo_error_hint_text(None)
        with self.assertRaises(TypeError):
            neo_error_hint_text(3)


if __name__ == "__main__":
    unittest.main()
