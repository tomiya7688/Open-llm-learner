import unittest

from neo_throttle_label_text import neo_throttle_label_text


class ThrottleLabelTextTest(unittest.TestCase):
    # 正常系: 各段階の表示名を確認する

    def test_off_label(self):
        self.assertEqual(neo_throttle_label_text("off"), "絞らない")

    def test_light_label(self):
        self.assertEqual(neo_throttle_label_text("light"), "軽く絞る")

    def test_strong_label(self):
        self.assertEqual(neo_throttle_label_text("strong"), "強く絞る")

    def test_returns_str(self):
        self.assertIsInstance(neo_throttle_label_text("off"), str)

    def test_labels_are_distinct(self):
        labels = {neo_throttle_label_text(s) for s in ("off", "light", "strong")}
        self.assertEqual(len(labels), 3)

    def test_light_is_not_strong(self):
        self.assertNotEqual(
            neo_throttle_label_text("light"), neo_throttle_label_text("strong")
        )

    def test_off_is_not_light(self):
        self.assertNotEqual(
            neo_throttle_label_text("off"), neo_throttle_label_text("light")
        )

    def test_label_is_not_empty(self):
        self.assertTrue(neo_throttle_label_text("strong"))

    # 異常系: 未知の段階と型違いを確認する

    def test_unknown_level_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_throttle_label_text("medium")

    def test_empty_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_throttle_label_text("")

    def test_uppercase_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_throttle_label_text("OFF")

    def test_whitespace_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_throttle_label_text(" off")

    def test_japanese_label_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_throttle_label_text("絞らない")

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_throttle_label_text(0)

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_throttle_label_text(None)

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_throttle_label_text(b"off")


if __name__ == "__main__":
    unittest.main()
