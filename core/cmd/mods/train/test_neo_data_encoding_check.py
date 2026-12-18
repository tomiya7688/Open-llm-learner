# 判断: 純粋関数の試験。副作用なし。

import unittest

from neo_data_encoding_check import neo_data_encoding_check


class TestNeoDataEncodingCheck(unittest.TestCase):
    # 正常系: 対応する文字コードは ok になる
    def test_supported_encodings_are_ok(self):
        for enc in ("utf-8", "utf-8-sig"):
            self.assertEqual(neo_data_encoding_check(enc), {"ok": True, "problems": []})

    # 境界・異常系: 大文字や未対応の名前は問題になる
    def test_unsupported_encoding_reports_problem(self):
        self.assertEqual(
            neo_data_encoding_check("shift_jis"),
            {"ok": False, "problems": ["文字コードが未対応"]},
        )
        self.assertFalse(neo_data_encoding_check("UTF-8")["ok"])
        self.assertFalse(neo_data_encoding_check("")["ok"])

    # 型エラー: str 以外（bool を含む）は TypeError
    def test_non_str_raises_type_error(self):
        for bad in (None, 1, b"utf-8", True, ["utf-8"]):
            with self.assertRaises(TypeError):
                neo_data_encoding_check(bad)


if __name__ == "__main__":
    unittest.main()
