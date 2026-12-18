import unittest

from neo_run_id_text import neo_run_id_text


class NeoRunIdTextTest(unittest.TestCase):
    # 正常系: 4 桁ゼロ埋めの表示を確認する

    def test_pads_to_four_digits(self):
        self.assertEqual(neo_run_id_text(1), "run-0001")
        self.assertEqual(neo_run_id_text(42), "run-0042")

    # 境界系: 9999 と 10000（桁が伸びる）を確認する

    def test_boundaries(self):
        self.assertEqual(neo_run_id_text(9999), "run-9999")
        self.assertEqual(neo_run_id_text(10000), "run-10000")

    def test_zero_and_negative_rejected(self):
        with self.assertRaises(ValueError):
            neo_run_id_text(0)
        with self.assertRaises(ValueError):
            neo_run_id_text(-5)

    # 型系: float と bool は TypeError にする

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_run_id_text(True)
        with self.assertRaises(TypeError):
            neo_run_id_text(1.0)


if __name__ == "__main__":
    unittest.main()
