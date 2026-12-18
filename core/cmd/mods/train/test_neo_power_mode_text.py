import unittest

from neo_power_mode_text import neo_power_mode_text


class NeoPowerModeTextTest(unittest.TestCase):
    # 正常系: 三つの電力モードの表示名を確認する

    def test_eco_label(self):
        self.assertEqual(neo_power_mode_text("eco"), "省電力")

    def test_balanced_label(self):
        self.assertEqual(neo_power_mode_text("balanced"), "標準")

    def test_max_label(self):
        self.assertEqual(neo_power_mode_text("max"), "最大")

    def test_labels_are_distinct(self):
        labels = {neo_power_mode_text(m) for m in ("eco", "balanced", "max")}
        self.assertEqual(len(labels), 3)

    def test_returns_str(self):
        self.assertIsInstance(neo_power_mode_text("eco"), str)

    def test_same_input_same_output(self):
        self.assertEqual(neo_power_mode_text("max"), neo_power_mode_text("max"))

    def test_eco_is_not_max(self):
        self.assertNotEqual(neo_power_mode_text("eco"), neo_power_mode_text("max"))

    def test_balanced_is_not_eco(self):
        self.assertNotEqual(neo_power_mode_text("balanced"), neo_power_mode_text("eco"))

    # 異常系: 未知の値と型違いを確認する

    def test_rejects_uppercase(self):
        with self.assertRaises(ValueError):
            neo_power_mode_text("ECO")

    def test_rejects_empty_string(self):
        with self.assertRaises(ValueError):
            neo_power_mode_text("")

    def test_rejects_unknown_mode(self):
        with self.assertRaises(ValueError):
            neo_power_mode_text("turbo")

    def test_rejects_surrounding_space(self):
        with self.assertRaises(ValueError):
            neo_power_mode_text(" eco")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_power_mode_text(None)

    def test_rejects_int(self):
        with self.assertRaises(TypeError):
            neo_power_mode_text(1)

    def test_rejects_bytes(self):
        with self.assertRaises(TypeError):
            neo_power_mode_text(b"eco")

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            neo_power_mode_text(["eco"])


if __name__ == "__main__":
    unittest.main()
