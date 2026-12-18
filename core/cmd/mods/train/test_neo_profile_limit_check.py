import json
import unittest

from neo_profile_limit_check import neo_profile_limit_check


class TestNeoProfileLimitCheck(unittest.TestCase):
    # 正常系

    def test_ok_件数が零なら通る(self):
        self.assertEqual(neo_profile_limit_check(0, 5), {"ok": True, "problems": []})

    def test_ok_上限より一つ少なければ通る(self):
        self.assertTrue(neo_profile_limit_check(4, 5)["ok"])

    def test_ok_上限が一で件数が零なら通る(self):
        self.assertTrue(neo_profile_limit_check(0, 1)["ok"])

    def test_ok_大きな上限でも件数が少なければ通る(self):
        self.assertTrue(neo_profile_limit_check(10, 1000)["ok"])

    def test_ok_問題の一覧は空になる(self):
        self.assertEqual(neo_profile_limit_check(1, 3)["problems"], [])

    def test_ok_件数が一ならば上限二で通る(self):
        self.assertTrue(neo_profile_limit_check(1, 2)["ok"])

    def test_ok_結果はjsonで表せる(self):
        result = neo_profile_limit_check(2, 3)
        self.assertEqual(json.loads(json.dumps(result)), result)

    def test_ok_件数と上限が同じ大きさでも判定できる(self):
        self.assertTrue(neo_profile_limit_check(99, 100)["ok"])

    # 異常系

    def test_err_件数が上限と同じなら上限に達した(self):
        result = neo_profile_limit_check(5, 5)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["上限に達した"])

    def test_err_件数が上限を超えると上限に達した(self):
        self.assertEqual(neo_profile_limit_check(7, 5)["problems"], ["上限に達した"])

    def test_err_件数が負なら値エラーになる(self):
        with self.assertRaises(ValueError):
            neo_profile_limit_check(-1, 5)

    def test_err_上限が零なら値エラーになる(self):
        with self.assertRaises(ValueError):
            neo_profile_limit_check(0, 0)

    def test_err_上限が負なら値エラーになる(self):
        with self.assertRaises(ValueError):
            neo_profile_limit_check(0, -3)

    def test_err_件数が浮動小数なら型エラーになる(self):
        with self.assertRaises(TypeError):
            neo_profile_limit_check(1.0, 5)

    def test_err_件数が真偽値なら型エラーになる(self):
        with self.assertRaises(TypeError):
            neo_profile_limit_check(True, 5)

    def test_err_上限が真偽値なら型エラーになる(self):
        with self.assertRaises(TypeError):
            neo_profile_limit_check(1, False)

    def test_err_上限が文字列なら型エラーになる(self):
        with self.assertRaises(TypeError):
            neo_profile_limit_check(1, "5")


if __name__ == "__main__":
    unittest.main()
