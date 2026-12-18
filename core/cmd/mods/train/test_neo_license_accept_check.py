import unittest

from neo_license_accept_check import neo_license_accept_check


class NeoLicenseAcceptCheckTest(unittest.TestCase):
    # 正常系: 同意済みなら ok になることを確認する

    def test_ok_when_accepted(self):
        self.assertEqual(neo_license_accept_check(True), {"ok": True, "problems": []})

    # 異常系: 未同意の問題と、bool 以外の型の拒否を確認する

    def test_problem_when_not_accepted(self):
        self.assertEqual(
            neo_license_accept_check(False),
            {"ok": False, "problems": ["利用条件への同意が必要"]},
        )

    def test_rejects_non_bool(self):
        with self.assertRaises(TypeError):
            neo_license_accept_check(1)
        with self.assertRaises(TypeError):
            neo_license_accept_check("yes")
        with self.assertRaises(TypeError):
            neo_license_accept_check(None)


if __name__ == "__main__":
    unittest.main()
