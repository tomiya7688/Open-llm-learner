import unittest

from neo_run_id_parse import neo_run_id_parse


class NeoRunIdParseTest(unittest.TestCase):
    # 正常系: run-番号の形から整数を取り出す

    def test_parses_padded_and_plain_numbers(self):
        self.assertEqual(neo_run_id_parse("run-0012"), 12)
        self.assertEqual(neo_run_id_parse("run-7"), 7)

    # 境界系: 桁数の上下限（1 桁と 9 桁）を確認する

    def test_digit_count_boundaries(self):
        self.assertEqual(neo_run_id_parse("run-9"), 9)
        self.assertEqual(neo_run_id_parse("run-999999999"), 999999999)

    def test_rejects_too_many_digits_or_no_digits(self):
        with self.assertRaises(ValueError):
            neo_run_id_parse("run-1234567890")
        with self.assertRaises(ValueError):
            neo_run_id_parse("run-")

    def test_rejects_wrong_shape(self):
        with self.assertRaises(ValueError):
            neo_run_id_parse("run-12\n")
        with self.assertRaises(ValueError):
            neo_run_id_parse("job-0012")
        with self.assertRaises(ValueError):
            neo_run_id_parse("run-1a")

    # 型系: str 以外は TypeError にする

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_run_id_parse(12)
        with self.assertRaises(TypeError):
            neo_run_id_parse(None)


if __name__ == "__main__":
    unittest.main()
