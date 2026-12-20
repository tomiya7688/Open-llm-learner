"""model_license_check.check_model_license の単体試験。"""

import unittest

from model_license_check import check_model_license


class CheckModelLicenseTest(unittest.TestCase):
    # 合格: 既定の一覧に含まれる名前は合格し、理由に名前が入る。
    def test_accepts_name_in_default_list(self):
        ok, message = check_model_license("MIT")
        self.assertIs(ok, True)
        self.assertIn("MIT", message)

    # 大文字小文字: 大文字小文字の違いは区別せず合格にする。
    def test_ignores_case_for_lowercase_input(self):
        ok, _ = check_model_license("apache-2.0")
        self.assertIs(ok, True)

    # 大文字小文字: 一覧側が小文字表記の名前でも合格にする。
    def test_ignores_case_for_uppercase_input(self):
        ok, _ = check_model_license("CC-BY-4.0")
        self.assertIs(ok, True)

    # 空文字: 空文字は不合格で、理由に空と書く。
    def test_rejects_empty_string(self):
        ok, message = check_model_license("")
        self.assertIs(ok, False)
        self.assertIn("空", message)

    # 空白のみ: 空白だけの名前も空として不合格にする。
    def test_rejects_whitespace_only_string(self):
        ok, _ = check_model_license("   ")
        self.assertIs(ok, False)

    # 一覧外: 既定の一覧に無い名前は不合格にし、理由を書く。
    def test_rejects_name_not_in_default_list(self):
        ok, message = check_model_license("GPL-3.0")
        self.assertIs(ok, False)
        self.assertIn("GPL-3.0", message)

    # 任意の一覧: allowed を渡したときは既定の一覧ではなく、その一覧で判定する。
    def test_uses_custom_allowed_list(self):
        self.assertIs(check_model_license("BSD-3-Clause", ["BSD-3-Clause"])[0], True)
        self.assertIs(check_model_license("MIT", ["BSD-3-Clause"])[0], False)

    # 入力の不変: 渡した一覧と既定の一覧は変更されない。
    def test_does_not_mutate_allowed_list(self):
        allowed = ["MIT"]
        check_model_license("mit", allowed)
        self.assertEqual(allowed, ["MIT"])
        self.assertIs(check_model_license("CC0-1.0")[0], True)

    # 型エラー: 名前が str でなければ TypeError になる。
    def test_raises_type_error_when_name_is_not_str(self):
        with self.assertRaises(TypeError):
            check_model_license(None)
        with self.assertRaises(TypeError):
            check_model_license(1)

    # 型エラー: allowed がリストでなければ TypeError になる。
    def test_raises_type_error_when_allowed_is_not_list(self):
        with self.assertRaises(TypeError):
            check_model_license("MIT", "MIT")

    # 型エラー: allowed の要素が str でなければ TypeError になる。
    def test_raises_type_error_when_allowed_item_is_not_str(self):
        with self.assertRaises(TypeError):
            check_model_license("MIT", ["MIT", 1])


if __name__ == "__main__":
    unittest.main()
