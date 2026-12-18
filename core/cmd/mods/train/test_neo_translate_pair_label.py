# 判断: 純粋関数。副作用なし。
# neo_translate_pair_label（U9066）の試験。正常系・境界・型エラーを確かめる。

import unittest

from neo_translate_pair_label import neo_translate_pair_label


class TestNeoTranslatePairLabel(unittest.TestCase):
    # 正常系: 2 つの組がそれぞれの表示名になることを確かめる
    def test_ja_en(self):
        self.assertEqual(neo_translate_pair_label("ja-en"), "日本語→英語")

    def test_en_ja(self):
        self.assertEqual(neo_translate_pair_label("en-ja"), "英語→日本語")

    # 境界: 大文字・前後の空白などは対応表に無いので拒否する
    def test_boundary_case_and_space_rejected(self):
        for bad in ["JA-EN", " ja-en", "ja-en ", "ja_en", ""]:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    neo_translate_pair_label(bad)

    # 型エラー: 文字列以外（bool を含む）は TypeError
    def test_type_error(self):
        for bad in [None, 1, 0, True, False, ["ja-en"], b"ja-en"]:
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    neo_translate_pair_label(bad)


if __name__ == "__main__":
    unittest.main()
