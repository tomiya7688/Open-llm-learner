# check_email_format（R31）の試験。送信や通信は行わず、判定の結果だけを確かめる。
import unittest

from email_format_check import check_email_format


# {"責務":{"EmailFormatCheckTest":"check_email_format の正常系と異常系の判定を確かめる"},
#  "処理":["妥当な形が ok になることを確かめる","@ の個数・空のローカル部・空のドメイン部・ドットなし・空白・型違いを確かめる"],
#  "補足":"各試験は判定の bool と、メッセージが空でないことを確かめる。"}
class EmailFormatCheckTest(unittest.TestCase):
    # 正常な形のアドレスは ok になる
    def test_valid_address_is_ok(self):
        ok, message = check_email_format("user@example.com")
        self.assertIs(ok, True)
        self.assertTrue(message)

    # サブドメインや記号を含むローカル部も、形としては妥当とする
    def test_valid_with_subdomain_and_symbols(self):
        ok, _ = check_email_format("first.last+tag@mail.example.co.jp")
        self.assertIs(ok, True)

    # @ が無い時は不正になる
    def test_missing_at_is_invalid(self):
        ok, message = check_email_format("userexample.com")
        self.assertIs(ok, False)
        self.assertIn("@", message)

    # @ が 2 個以上の時は不正になる
    def test_two_at_signs_is_invalid(self):
        ok, _ = check_email_format("a@b@example.com")
        self.assertIs(ok, False)

    # ローカル部が空の時は不正になる
    def test_empty_local_part_is_invalid(self):
        ok, message = check_email_format("@example.com")
        self.assertIs(ok, False)
        self.assertIn("ローカル部", message)

    # ドメイン部が空の時は不正になる
    def test_empty_domain_part_is_invalid(self):
        ok, message = check_email_format("user@")
        self.assertIs(ok, False)
        self.assertIn("ドメイン部", message)

    # ドメイン部に . が無い時は不正になる
    def test_domain_without_dot_is_invalid(self):
        ok, message = check_email_format("user@localhost")
        self.assertIs(ok, False)
        self.assertIn(".", message)

    # 半角・全角の空白を含む時は不正になる
    def test_whitespace_is_invalid(self):
        self.assertIs(check_email_format("us er@example.com")[0], False)
        self.assertIs(check_email_format("user@example.com ")[0], False)
        self.assertIs(check_email_format("user@ex\u3000ample.com")[0], False)

    # 空文字は @ が無いので不正になる
    def test_empty_string_is_invalid(self):
        ok, _ = check_email_format("")
        self.assertIs(ok, False)

    # 文字列以外（bool を含む）は TypeError になる
    def test_non_str_raises_type_error(self):
        for value in (None, 123, b"user@example.com", True, ["user@example.com"]):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    check_email_format(value)


if __name__ == "__main__":
    unittest.main()
