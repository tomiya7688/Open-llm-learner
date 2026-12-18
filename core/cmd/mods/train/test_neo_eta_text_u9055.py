import unittest

from neo_eta_text_u9055 import neo_eta_text_u9055


class NeoEtaTextU9055Test(unittest.TestCase):
    # 正常系: 分と、時間と分の表示

    def test_minutes(self):
        self.assertEqual(neo_eta_text_u9055(300), "約 5 分")

    def test_hours_and_minutes(self):
        self.assertEqual(neo_eta_text_u9055(3900), "約 1 時間 5 分")

    # 境界: 60 秒未満、切り捨て、1 時間の境界

    def test_under_one_minute(self):
        self.assertEqual(neo_eta_text_u9055(0), "1 分未満")
        self.assertEqual(neo_eta_text_u9055(59), "1 分未満")

    def test_one_minute_boundary(self):
        self.assertEqual(neo_eta_text_u9055(60), "約 1 分")

    def test_floors_partial_minute(self):
        self.assertEqual(neo_eta_text_u9055(119), "約 1 分")

    def test_one_hour_boundary(self):
        self.assertEqual(neo_eta_text_u9055(3599), "約 59 分")
        self.assertEqual(neo_eta_text_u9055(3600), "約 1 時間 0 分")

    # 拒否系: 負の秒は ValueError

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_eta_text_u9055(-1)

    # 型エラー: int 以外（bool を含む）は TypeError

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            neo_eta_text_u9055(1.5)
        with self.assertRaises(TypeError):
            neo_eta_text_u9055("60")
        with self.assertRaises(TypeError):
            neo_eta_text_u9055(True)


if __name__ == "__main__":
    unittest.main()
