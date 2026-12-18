import unittest

from neo_schedule_label_text import neo_schedule_label_text


class NeoScheduleLabelTextTest(unittest.TestCase):
    # 正常系: HH:MM を「毎日 HH:MM」にする

    def test_formats_daily_label(self):
        self.assertEqual(neo_schedule_label_text("09:30"), "毎日 09:30")
        self.assertEqual(neo_schedule_label_text("00:00"), "毎日 00:00")
        self.assertEqual(neo_schedule_label_text("23:59"), "毎日 23:59")

    # 拒否系: 形式違いや範囲外は ValueError になる

    def test_rejects_bad_format_or_range(self):
        for value in ["9:30", "24:00", "12:60", "12-30", "1230", "", "１２:３０"]:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    neo_schedule_label_text(value)

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            neo_schedule_label_text(930)


if __name__ == "__main__":
    unittest.main()
