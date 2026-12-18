# 判断: 純粋関数。副作用なし。
# neo_download_resume_check（U9125）の試験。

import unittest

from neo_download_resume_check import neo_download_resume_check


class TestNeoDownloadResumeCheck(unittest.TestCase):
    # 正常系: 途中まで受信済みなら再開できる
    def test_partial_is_resumable(self):
        self.assertEqual(neo_download_resume_check(10, 100), {"ok": True, "problems": []})

    # 境界: 受信 0 は再開可、受信 = 全体 - 1 も再開可、受信 = 全体 は不可
    def test_boundaries(self):
        self.assertTrue(neo_download_resume_check(0, 1)["ok"])
        self.assertTrue(neo_download_resume_check(99, 100)["ok"])
        self.assertFalse(neo_download_resume_check(100, 100)["ok"])

    # 異常系: 全部受信済みなら問題として返す
    def test_complete_returns_problem(self):
        self.assertEqual(
            neo_download_resume_check(200, 100),
            {"ok": False, "problems": ["既に全部受信済み"]},
        )

    # エラー: 受信が負、全体が 0 は ValueError
    def test_value_errors(self):
        with self.assertRaises(ValueError):
            neo_download_resume_check(-1, 100)
        with self.assertRaises(ValueError):
            neo_download_resume_check(0, 0)

    # 型エラー: int 以外と bool は TypeError
    def test_type_errors(self):
        with self.assertRaises(TypeError):
            neo_download_resume_check(1.5, 100)
        with self.assertRaises(TypeError):
            neo_download_resume_check(0, True)


if __name__ == "__main__":
    unittest.main()
