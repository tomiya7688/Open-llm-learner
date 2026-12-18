# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_mode_cores_check import neo_chat_mode_cores_check


class TestNeoChatModeCoresCheck(unittest.TestCase):
    # 正常系: 各方式の範囲内なら ok になる
    def test_normal(self):
        self.assertEqual(neo_chat_mode_cores_check("light", 2, 8), {"ok": True, "problems": []})
        self.assertEqual(neo_chat_mode_cores_check("balanced", 4, 8), {"ok": True, "problems": []})
        self.assertEqual(neo_chat_mode_cores_check("full", 8, 8), {"ok": True, "problems": []})

    # 境界: light は 2 で ok、3 で外れる。balanced は全体の半分で ok、超えると外れる。full は全体で ok、超えると外れる
    def test_boundary(self):
        self.assertTrue(neo_chat_mode_cores_check("light", 2, 8)["ok"])
        self.assertFalse(neo_chat_mode_cores_check("light", 3, 8)["ok"])
        self.assertTrue(neo_chat_mode_cores_check("balanced", 4, 8)["ok"])
        self.assertFalse(neo_chat_mode_cores_check("balanced", 5, 8)["ok"])
        self.assertTrue(neo_chat_mode_cores_check("full", 8, 8)["ok"])
        self.assertFalse(neo_chat_mode_cores_check("full", 9, 8)["ok"])

    # 異常系: 外れた時は問題の理由が入り、不正な値は例外になる
    def test_problem_and_errors(self):
        self.assertEqual(len(neo_chat_mode_cores_check("light", 3, 8)["problems"]), 1)
        with self.assertRaises(ValueError):
            neo_chat_mode_cores_check("turbo", 2, 8)
        with self.assertRaises(ValueError):
            neo_chat_mode_cores_check("full", 0, 8)
        with self.assertRaises(TypeError):
            neo_chat_mode_cores_check("full", True, 8)
        with self.assertRaises(TypeError):
            neo_chat_mode_cores_check("full", 4.0, 8)


if __name__ == "__main__":
    unittest.main()
