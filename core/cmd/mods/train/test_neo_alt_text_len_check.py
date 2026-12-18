import unittest

from neo_alt_text_len_check import neo_alt_text_len_check


class NeoAltTextLenCheckTest(unittest.TestCase):
    # 正常系: 境界値（1 文字・125 文字）は ok になる

    def test_accepts_boundary_lengths(self):
        self.assertEqual(neo_alt_text_len_check("a"), {"ok": True, "problems": []})
        self.assertEqual(
            neo_alt_text_len_check("a" * 125), {"ok": True, "problems": []}
        )

    # 拒否系: 範囲外は problems に理由を入れ、型違いは TypeError にする

    def test_reports_empty_and_too_long(self):
        self.assertEqual(
            neo_alt_text_len_check(""),
            {"ok": False, "problems": ["代替文の長さ"]},
        )
        self.assertEqual(
            neo_alt_text_len_check("a" * 126),
            {"ok": False, "problems": ["代替文の長さ"]},
        )

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_alt_text_len_check(None)


if __name__ == "__main__":
    unittest.main()
