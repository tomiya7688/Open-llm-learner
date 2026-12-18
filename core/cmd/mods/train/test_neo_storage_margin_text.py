# 判断: 純粋関数。副作用なし。
import json
import unittest
from pathlib import Path

from neo_storage_margin_text import neo_storage_margin_text


class NeoStorageMarginTextTest(unittest.TestCase):
    # 正常系: 余りと不足の表記を確かめる
    def test_surplus_and_shortage(self):
        self.assertEqual(neo_storage_margin_text(10, 4), "余り 6.0 GB")
        self.assertEqual(neo_storage_margin_text(4, 10), "不足 6.0 GB")

    # 境界: 余りがちょうど 0 の時は「余り」になる
    def test_zero_margin_is_surplus(self):
        self.assertEqual(neo_storage_margin_text(5, 5), "余り 0.0 GB")
        self.assertEqual(neo_storage_margin_text(0, 0), "余り 0.0 GB")

    # 型エラー: float・bool・str は TypeError
    def test_type_errors(self):
        with self.assertRaises(TypeError):
            neo_storage_margin_text(1.5, 2)
        with self.assertRaises(TypeError):
            neo_storage_margin_text(True, 2)
        with self.assertRaises(TypeError):
            neo_storage_margin_text(3, "2")

    # 値エラー: 0 未満は ValueError
    def test_negative_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_storage_margin_text(-1, 0)
        with self.assertRaises(ValueError):
            neo_storage_margin_text(0, -1)

    # JSON 風コメントは # を外すと json.loads で読めること
    def test_comment_is_json(self):
        lines = Path(__file__).with_name("neo_storage_margin_text.py").read_text(encoding="utf-8").splitlines()
        comments = [line[1:] for line in lines if line.startswith("# {")]
        self.assertGreaterEqual(len(comments), 2)
        for text in comments:
            json.loads(text)


if __name__ == "__main__":
    unittest.main()
