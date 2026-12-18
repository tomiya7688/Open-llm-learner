import unittest

from neo_chat_history_trim_check import chat_history_trim_check


class ChatHistoryTrimCheckTest(unittest.TestCase):
    # 正常系: 上限より少なければ ok
    def test_normal_ok(self):
        self.assertEqual(chat_history_trim_check(2, 5), {"ok": True, "problems": []})

    # 範囲境界: 件数が上限と同じなら ok、1 つ超えると問題
    def test_boundary(self):
        self.assertTrue(chat_history_trim_check(5, 5)["ok"])
        result = chat_history_trim_check(6, 5)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["履歴を切り詰める必要あり"])

    # 範囲境界: 件数 0 と上限 1 は有効
    def test_minimum_values(self):
        self.assertTrue(chat_history_trim_check(0, 1)["ok"])

    # 型エラー: int 以外と bool は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            chat_history_trim_check("2", 5)
        with self.assertRaises(TypeError):
            chat_history_trim_check(2, True)
        with self.assertRaises(TypeError):
            chat_history_trim_check(2.0, 5)

    # 範囲エラー: 件数が負、上限が 0 は ValueError
    def test_range_error(self):
        with self.assertRaises(ValueError):
            chat_history_trim_check(-1, 5)
        with self.assertRaises(ValueError):
            chat_history_trim_check(2, 0)


if __name__ == "__main__":
    unittest.main()
