# 判断: 純粋関数の試験。副作用なし。

import unittest

from neo_data_lang_label import neo_data_lang_label


class TestNeoDataLangLabel(unittest.TestCase):
    # 正常系: 3つの符号が表示名になる
    def test_known_codes_map_to_labels(self):
        self.assertEqual(neo_data_lang_label("ja"), "日本語")
        self.assertEqual(neo_data_lang_label("en"), "英語")
        self.assertEqual(neo_data_lang_label("mixed"), "混在")

    # 境界: 大文字や前後空白は対応しないので ValueError
    def test_unknown_code_raises_value_error(self):
        for bad in ("JA", " ja", "fr", ""):
            with self.assertRaises(ValueError):
                neo_data_lang_label(bad)

    # 型エラー: str 以外（bool を含む）は TypeError
    def test_non_str_raises_type_error(self):
        for bad in (None, 1, True, ["ja"]):
            with self.assertRaises(TypeError):
                neo_data_lang_label(bad)


if __name__ == "__main__":
    unittest.main()
