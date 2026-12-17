import unittest

from neo_msg_count_text import msg_count_text


class MsgCountTextTest(unittest.TestCase):
    # 正常系: 件数の表示と 0 件の文言を確認する

    def test_shows_count_with_suffix(self):
        self.assertEqual(msg_count_text(12), "12 件の発話")

    def test_zero_is_no_messages(self):
        self.assertEqual(msg_count_text(0), "発話なし")

    def test_one_message(self):
        self.assertEqual(msg_count_text(1), "1 件の発話")

    def test_large_count(self):
        self.assertEqual(msg_count_text(10000), "10000 件の発話")

    # 拒否系: 負の値と型違いを確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            msg_count_text(-1)

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            msg_count_text(True)
        with self.assertRaises(TypeError):
            msg_count_text(False)

    def test_rejects_float_and_str(self):
        with self.assertRaises(TypeError):
            msg_count_text(3.0)
        with self.assertRaises(TypeError):
            msg_count_text("3")


    def test_two_messages(self):
        self.assertEqual(msg_count_text(2), "2 件の発話")

    def test_nine_messages(self):
        self.assertEqual(msg_count_text(9), "9 件の発話")

    def test_ten_messages(self):
        self.assertEqual(msg_count_text(10), "10 件の発話")

    def test_hundred_messages(self):
        self.assertEqual(msg_count_text(100), "100 件の発話")

    def test_rejects_large_negative(self):
        with self.assertRaises(ValueError):
            msg_count_text(-100)

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            msg_count_text(None)

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            msg_count_text([1, 2])

    def test_rejects_nan_float(self):
        with self.assertRaises(TypeError):
            msg_count_text(float("nan"))

    def test_rejects_negative_float(self):
        with self.assertRaises(TypeError):
            msg_count_text(-1.0)


if __name__ == "__main__":
    unittest.main()
