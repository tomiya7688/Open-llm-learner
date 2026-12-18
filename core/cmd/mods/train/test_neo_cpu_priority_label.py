import unittest

from neo_cpu_priority_label import neo_cpu_priority_label


class NeoCpuPriorityLabelTest(unittest.TestCase):
    # 正常系: 3 つの優先度がそれぞれの表示名になることを確認する

    def test_labels(self):
        self.assertEqual(neo_cpu_priority_label("low"), "低")
        self.assertEqual(neo_cpu_priority_label("normal"), "通常")
        self.assertEqual(neo_cpu_priority_label("high"), "高")

    # 境界: 大文字や前後の空白は対応表に無いので ValueError になる

    def test_case_and_space_are_rejected(self):
        for value in ("LOW", " high", "high "):
            with self.assertRaises(ValueError):
                neo_cpu_priority_label(value)

    def test_empty_string_is_rejected(self):
        with self.assertRaises(ValueError):
            neo_cpu_priority_label("")

    # 拒否系: 型違いは TypeError、未知の値は ValueError

    def test_non_str_raises_type_error(self):
        for value in (None, 1, 1.0, b"low", ["low"]):
            with self.assertRaises(TypeError):
                neo_cpu_priority_label(value)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_cpu_priority_label(True)

    def test_unknown_value_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_cpu_priority_label("urgent")


if __name__ == "__main__":
    unittest.main()
