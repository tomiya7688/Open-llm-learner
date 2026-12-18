import json
import unittest

from neo_profile_name_text import neo_profile_name_text


class TestNeoProfileNameText(unittest.TestCase):
    # 正常系

    def test_ok_一文字の名前は通る(self):
        self.assertEqual(neo_profile_name_text("a"), {"ok": True, "problems": []})

    def test_ok_三十二文字の名前は通る(self):
        self.assertTrue(neo_profile_name_text("a" * 32)["ok"])

    def test_ok_三十一文字の名前は通る(self):
        self.assertTrue(neo_profile_name_text("a" * 31)["ok"])

    def test_ok_日本語の名前は通る(self):
        self.assertTrue(neo_profile_name_text("プロフィール")["ok"])

    def test_ok_空白を含む名前は通る(self):
        self.assertTrue(neo_profile_name_text("田中 太郎")["ok"])

    def test_ok_記号を含む名前は通る(self):
        self.assertTrue(neo_profile_name_text("work-profile_1")["ok"])

    def test_ok_問題の一覧は空になる(self):
        self.assertEqual(neo_profile_name_text("ab")["problems"], [])

    def test_ok_結果はjsonで表せる(self):
        result = neo_profile_name_text("ab")
        self.assertEqual(json.loads(json.dumps(result)), result)

    # 異常系

    def test_err_空文字は問題になる(self):
        result = neo_profile_name_text("")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_err_三十三文字は問題になる(self):
        self.assertFalse(neo_profile_name_text("a" * 33)["ok"])

    def test_err_スラッシュを含むと問題になる(self):
        self.assertFalse(neo_profile_name_text("a/b")["ok"])

    def test_err_スラッシュだけは問題になる(self):
        self.assertFalse(neo_profile_name_text("/")["ok"])

    def test_err_長さとスラッシュの両方が問題になる(self):
        result = neo_profile_name_text("a" * 33 + "/")
        self.assertEqual(len(result["problems"]), 2)

    def test_err_Noneは型エラーになる(self):
        with self.assertRaises(TypeError):
            neo_profile_name_text(None)

    def test_err_整数は型エラーになる(self):
        with self.assertRaises(TypeError):
            neo_profile_name_text(1)

    def test_err_バイト列は型エラーになる(self):
        with self.assertRaises(TypeError):
            neo_profile_name_text(b"abc")


if __name__ == "__main__":
    unittest.main()
