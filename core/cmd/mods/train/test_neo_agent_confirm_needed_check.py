# neo_agent_confirm_needed_check（U9197）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"取り消せない操作の承認判定と、bool 以外の型の拒否を試験する"}}
import unittest

from neo_agent_confirm_needed_check import neo_agent_confirm_needed_check


class NeoAgentConfirmNeededCheckTest(unittest.TestCase):
    # 正常系: 取り消せず未承認の時だけ承認が必要になる

    def test_irreversible_unapproved_needs_approval(self):
        self.assertEqual(
            neo_agent_confirm_needed_check(True, False),
            {"ok": False, "problems": ["承認が必要"]},
        )

    def test_irreversible_approved_is_ok(self):
        self.assertEqual(
            neo_agent_confirm_needed_check(True, True),
            {"ok": True, "problems": []},
        )

    def test_reversible_unapproved_is_ok(self):
        self.assertEqual(
            neo_agent_confirm_needed_check(False, False),
            {"ok": True, "problems": []},
        )

    def test_reversible_approved_is_ok(self):
        self.assertTrue(neo_agent_confirm_needed_check(False, True)["ok"])

    # 型エラー: bool 以外は TypeError（int の 0 や 1 も拒否する）

    def test_int_irreversible_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_confirm_needed_check(1, False)

    def test_int_approved_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_confirm_needed_check(True, 0)

    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_confirm_needed_check("yes", True)


if __name__ == "__main__":
    unittest.main()
