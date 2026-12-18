# neo_chat_edit_state_check（U9276）の試験。標準ライブラリの unittest だけを使う。
# {"責務":"編集の状態の検査（既定の三種類・型・problems）を試験する"}
import unittest

from neo_chat_edit_state_check import neo_chat_edit_state_check


class NeoChatEditStateCheckTest(unittest.TestCase):
    # {"責務":"NeoChatEditStateCheckTest":"編集の状態の検査結果と拒否する入力を試験する"}

    # 試験名: none・editing・saved は ok になる
    def test_known_states_are_ok(self):
        for state in ("none", "editing", "saved"):
            with self.subTest(state=state):
                self.assertEqual(neo_chat_edit_state_check(state), {"ok": True, "problems": []})

    # 試験名: 既定以外の文字列は problems に入る
    def test_unknown_state_is_problem(self):
        result = neo_chat_edit_state_check("draft")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 試験名: 空文字も既定以外として problems に入る
    def test_empty_string_is_problem(self):
        self.assertFalse(neo_chat_edit_state_check("")["ok"])

    # 試験名: str 以外は TypeError
    def test_non_str_raises_type_error(self):
        for value in (None, 1, ["saved"]):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    neo_chat_edit_state_check(value)


if __name__ == "__main__":
    unittest.main()
