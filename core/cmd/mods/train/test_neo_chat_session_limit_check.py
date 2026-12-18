# neo_chat_session_limit_check（U9186）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"会話の件数と上限の判定、型・範囲の拒否を試験する"}}
import unittest

from neo_chat_session_limit_check import chat_session_limit_check


class ChatSessionLimitCheckTest(unittest.TestCase):
    # {"責務":{"ChatSessionLimitCheckTest":"chat_session_limit_check の判定と拒否する入力を試験する"}}

    # 試験名: 上限以下なら ok になる
    def test_within_limit_is_ok(self):
        self.assertEqual(chat_session_limit_check(3, 5), {"ok": True, "problems": []})

    # 試験名: 上限ちょうどは ok、一つ超えると問題になる
    def test_boundary_at_limit(self):
        self.assertTrue(chat_session_limit_check(5, 5)["ok"])
        result = chat_session_limit_check(6, 5)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["会話が多すぎる"])

    # 試験名: 件数 0 と上限 1 の最小値を扱える
    def test_minimum_values(self):
        self.assertTrue(chat_session_limit_check(0, 1)["ok"])
        self.assertFalse(chat_session_limit_check(2, 1)["ok"])

    # 試験名: bool と文字列は型エラーになる
    def test_type_errors(self):
        with self.assertRaises(TypeError):
            chat_session_limit_check(True, 5)
        with self.assertRaises(TypeError):
            chat_session_limit_check(1, False)
        with self.assertRaises(TypeError):
            chat_session_limit_check("3", 5)

    # 試験名: 負の件数と 1 未満の上限は値エラーになる
    def test_range_errors(self):
        with self.assertRaises(ValueError):
            chat_session_limit_check(-1, 5)
        with self.assertRaises(ValueError):
            chat_session_limit_check(1, 0)


if __name__ == "__main__":
    unittest.main()
