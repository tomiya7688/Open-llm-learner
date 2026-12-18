# neo_chat_draft_save_check（U9237）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"下書きの文字数と保存上限の比較、範囲外と型違いの拒否を試験する"}}
import unittest

from neo_chat_draft_save_check import neo_chat_draft_save_check


class NeoChatDraftSaveCheckTest(unittest.TestCase):
    # {"責務":{"NeoChatDraftSaveCheckTest":"下書きの保存可否の判定と拒否する入力を試験する"}}

    # 試験名: 上限以下（上限と同じを含む）は ok になる
    def test_within_limit_is_ok(self):
        self.assertEqual(neo_chat_draft_save_check(0, 1), {"ok": True, "problems": []})
        self.assertEqual(neo_chat_draft_save_check(100, 100), {"ok": True, "problems": []})

    # 試験名: 上限を超えると problems に入る
    def test_over_limit_adds_problem(self):
        result = neo_chat_draft_save_check(101, 100)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 試験名: 文字数が負、上限が 1 未満は ValueError
    def test_out_of_spec_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_draft_save_check(-1, 10)
        with self.assertRaises(ValueError):
            neo_chat_draft_save_check(0, 0)

    # 試験名: bool・小数などの型違いは TypeError
    def test_wrong_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_draft_save_check(True, 10)
        with self.assertRaises(TypeError):
            neo_chat_draft_save_check(5.0, 10)
        with self.assertRaises(TypeError):
            neo_chat_draft_save_check(5, "10")


if __name__ == "__main__":
    unittest.main()
