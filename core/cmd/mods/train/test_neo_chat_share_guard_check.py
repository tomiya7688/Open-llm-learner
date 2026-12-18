# neo_chat_share_guard_check（U9190）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"個人情報の疑いによる問題化、発言数の範囲と型の拒否を試験する"}}
import unittest

from neo_chat_share_guard_check import chat_share_guard_check


class ChatShareGuardCheckTest(unittest.TestCase):
    # {"責務":{"ChatShareGuardCheckTest":"chat_share_guard_check の判定と拒否する入力を試験する"}}

    # 試験名: 個人情報の疑いがなければ ok になる
    def test_no_personal_info_is_ok(self):
        self.assertEqual(chat_share_guard_check(10, False), {"ok": True, "problems": []})

    # 試験名: 個人情報の疑いがあれば問題「個人情報を含むおそれ」になる
    def test_personal_info_is_problem(self):
        result = chat_share_guard_check(10, True)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["個人情報を含むおそれ"])

    # 試験名: 発言 0 件の境界を扱える
    def test_zero_messages_boundary(self):
        self.assertTrue(chat_share_guard_check(0, False)["ok"])
        self.assertFalse(chat_share_guard_check(0, True)["ok"])

    # 試験名: 発言数の bool・非 int は型エラーになる
    def test_message_count_type_errors(self):
        with self.assertRaises(TypeError):
            chat_share_guard_check(True, False)
        with self.assertRaises(TypeError):
            chat_share_guard_check("3", False)

    # 試験名: 個人情報の引数が bool でなければ型エラーになる
    def test_personal_info_type_errors(self):
        with self.assertRaises(TypeError):
            chat_share_guard_check(3, 1)
        with self.assertRaises(TypeError):
            chat_share_guard_check(3, None)

    # 試験名: 負の発言数は値エラーになる
    def test_negative_count_is_value_error(self):
        with self.assertRaises(ValueError):
            chat_share_guard_check(-1, False)


if __name__ == "__main__":
    unittest.main()
