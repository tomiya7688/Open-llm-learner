import unittest

import dataset_normalize as dn


class NormalizeTest(unittest.TestCase):
    def test_whitespace_and_newline(self):
        out, st = dn.normalize_text("a  b\r\n　c\td \r\n")
        self.assertEqual(out, "a b\nc d\n")
        self.assertEqual(st["kept"], 2)

    def test_dedupe_keeps_first_order(self):
        out, st = dn.normalize_lines(["x", "y", "x ", "z", "y"])
        self.assertEqual(out, ["x", "y", "z"])
        self.assertEqual(st["duplicates"], 2)

    def test_no_dedupe(self):
        out, _ = dn.normalize_lines(["x", "x"], dedupe=False)
        self.assertEqual(out, ["x", "x"])

    def test_invalid(self):
        out, st = dn.normalize_lines(["", "a\x00b", "ok", "z" * 5], max_chars=4)
        self.assertEqual(out, ["ok"])
        self.assertEqual(st["invalid"], {"empty": 1, "control": 1, "too_long": 1})

    def test_no_collapse(self):
        out, _ = dn.normalize_lines(["a  b"], collapse=False)
        self.assertEqual(out, ["a  b"])

    def test_nfc(self):
        out, _ = dn.normalize_lines(["é"])
        self.assertEqual(out, ["é"])

    def test_empty(self):
        self.assertEqual(dn.normalize_text(""), ("", {"total": 1, "kept": 0, "duplicates": 0, "invalid": {"empty": 1, "control": 0, "too_long": 0}}))


if __name__ == "__main__":
    unittest.main()
