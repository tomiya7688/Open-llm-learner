import unittest

from neo_semver_check import check_semver


class CheckSemverTest(unittest.TestCase):
    # 正常系: 仕様どおりの形が ok になることを確認する

    def test_accepts_plain_version(self):
        self.assertEqual(check_semver("1.2.3"), {"ok": True, "problems": []})

    def test_accepts_rc_version(self):
        self.assertEqual(check_semver("1.2.3-rc.1"), {"ok": True, "problems": []})

    # 境界値: 0 と大きな数字の扱いを確認する

    def test_accepts_zero_and_large_numbers(self):
        self.assertTrue(check_semver("0.0.0")["ok"])
        self.assertTrue(check_semver("10.20.300")["ok"])
        self.assertTrue(check_semver("1.2.3-rc.0")["ok"])

    def test_rejects_leading_zero_in_each_part(self):
        # 先頭 0 は major・patch・rc それぞれで問題になる
        self.assertFalse(check_semver("01.2.3")["ok"])
        self.assertFalse(check_semver("1.2.03")["ok"])
        self.assertFalse(check_semver("1.2.3-rc.01")["ok"])
        self.assertIn("patch", check_semver("1.2.03")["problems"][0])

    # 値エラー（problems）: 形式違いは ok=False で返す

    def test_rejects_wrong_shape(self):
        for bad in ["1.2", "1.2.3.4", "v1.2.3", "1.2.3-beta.1", "", "1.2.3\n", "１.2.3"]:
            with self.subTest(bad=bad):
                result = check_semver(bad)
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    def test_problem_message_names_the_bad_part(self):
        # 問題の文に、どの部分（major）が悪いかが含まれることを確認する
        result = check_semver("01.2.3")
        self.assertIn("major", result["problems"][0])

    def test_problems_is_list_of_strings(self):
        result = check_semver("")
        self.assertIsInstance(result["problems"], list)
        self.assertTrue(all(isinstance(p, str) for p in result["problems"]))

    # 型エラー: str 以外は TypeError にする

    def test_rejects_non_string(self):
        for bad in [None, 123, 1.2, b"1.2.3"]:
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    check_semver(bad)


if __name__ == "__main__":
    unittest.main()
