import unittest

from neo_agent_result_format_label import neo_agent_result_format_label


class NeoAgentResultFormatLabelTest(unittest.TestCase):
    # text・json・list をそれぞれの表示名に変えることを確かめる
    def test_maps_each_format_to_label(self):
        self.assertEqual(neo_agent_result_format_label("text"), "テキスト")
        self.assertEqual(neo_agent_result_format_label("json"), "JSON")
        self.assertEqual(neo_agent_result_format_label("list"), "リスト")

    def test_unknown_format_is_value_error(self):
        for bad in ("xml", "", "TEXT"):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    neo_agent_result_format_label(bad)

    def test_non_str_is_type_error(self):
        for bad in (1, None, b"text"):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    neo_agent_result_format_label(bad)


if __name__ == "__main__":
    unittest.main()
