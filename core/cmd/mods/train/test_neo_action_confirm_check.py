import unittest

from neo_action_confirm_check import neo_action_confirm_check


class NeoActionConfirmCheckTest(unittest.TestCase):
    # 正常系: 確認不要の操作は ok になることを確認する

    def test_read_and_write_are_ok(self):
        self.assertEqual(neo_action_confirm_check("read"), {"ok": True, "problems": []})
        self.assertEqual(neo_action_confirm_check("write"), {"ok": True, "problems": []})

    # 確認系: 確認が必要な操作は problems に入ることを確認する

    def test_delete_and_network_need_confirmation(self):
        self.assertEqual(
            neo_action_confirm_check("delete"),
            {"ok": False, "problems": ["確認が必要"]},
        )
        self.assertEqual(
            neo_action_confirm_check("network"),
            {"ok": False, "problems": ["確認が必要"]},
        )

    # 拒否系: 未知の操作と型違いを確認する

    def test_rejects_unknown_action(self):
        with self.assertRaises(ValueError):
            neo_action_confirm_check("execute")
        with self.assertRaises(ValueError):
            neo_action_confirm_check("")

    def test_rejects_non_string(self):
        with self.assertRaises(TypeError):
            neo_action_confirm_check(None)
        with self.assertRaises(TypeError):
            neo_action_confirm_check(1)


if __name__ == "__main__":
    unittest.main()
