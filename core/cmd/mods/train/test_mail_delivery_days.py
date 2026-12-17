# mail_delivery_days（U5322）の試験。表の値・表にない入力・表示の形を確かめる。
import unittest

from mail_delivery_days import format_days, mail_delivery_days


class MailDeliveryDaysTest(unittest.TestCase):
    # 表の値（普通・速達）を確かめる
    def test_table_values(self):
        self.assertEqual(mail_delivery_days("同じ県", "普通"), 1)
        self.assertEqual(mail_delivery_days("隣の県", "普通"), 2)
        self.assertEqual(mail_delivery_days("遠方", "普通"), 3)
        # 速達は普通より 1 日短い
        self.assertEqual(mail_delivery_days("隣の県", "速達"), 1)
        self.assertEqual(mail_delivery_days("遠方", "速達"), 2)
        # 同じ県の速達は 0 日にせず、最低 1 日
        self.assertEqual(mail_delivery_days("同じ県", "速達"), 1)

    # 表にない区分・種別や型違いは ValueError
    def test_unknown_or_wrong_type_raises(self):
        for area, kind in [("海外", "普通"), ("同じ県", "書留"), ("", "速達"), ("遠方", "")]:
            with self.subTest(area=area, kind=kind):
                with self.assertRaises(ValueError):
                    mail_delivery_days(area, kind)
        for area, kind in [(None, "普通"), (["遠方"], "速達"), ("遠方", None)]:
            with self.subTest(area=area, kind=kind):
                with self.assertRaises(ValueError):
                    mail_delivery_days(area, kind)

    # 結果は整数で、表示は「日」を付けた文字列になる
    def test_result_type_and_display(self):
        days = mail_delivery_days("遠方", "普通")
        self.assertIsInstance(days, int)
        self.assertEqual(format_days(days), "3日")
        with self.assertRaises(ValueError):
            format_days("3")


if __name__ == "__main__":
    unittest.main()
