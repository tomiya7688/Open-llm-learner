# 判断: 純粋関数。副作用なし。
import unittest

from neo_history_limit_check import neo_history_limit_check


class TestNeoHistoryLimitCheck(unittest.TestCase):
    # 正常系: 上限以下なら ok、超えたら問題を1件返す
    def test_normal(self):
        self.assertEqual(neo_history_limit_check(3, 10), {"ok": True, "problems": []})
        self.assertEqual(
            neo_history_limit_check(11, 10),
            {"ok": False, "problems": ["履歴が上限超過"]},
        )

    # 境界: 件数 0 と件数＝上限は ok、件数＝上限+1 は超過
    def test_boundary(self):
        self.assertTrue(neo_history_limit_check(0, 1)["ok"])
        self.assertTrue(neo_history_limit_check(10, 10)["ok"])
        self.assertFalse(neo_history_limit_check(11, 10)["ok"])
        with self.assertRaises(ValueError):
            neo_history_limit_check(-1, 10)
        with self.assertRaises(ValueError):
            neo_history_limit_check(0, 0)

    # 型エラー: 件数・上限のどちらも bool・float・str は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_history_limit_check(True, 10)
        with self.assertRaises(TypeError):
            neo_history_limit_check(1, False)
        with self.assertRaises(TypeError):
            neo_history_limit_check(1.0, 10)
        with self.assertRaises(TypeError):
            neo_history_limit_check(1, "10")


if __name__ == "__main__":
    unittest.main()
