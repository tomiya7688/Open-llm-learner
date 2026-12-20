"""配布の確認 op（wire_license_check）の試験。"""

import unittest

from wire_license_check import OP_NAME, run


# {"責務": "配布の確認 op の入口 run と登録名 OP_NAME の振る舞いを試験する", "処理": "正常系・既定の一覧・不正入力の例外を unittest で確かめる", "引数": "なし（unittest が各メソッドを呼ぶ）", "戻り値": "なし", "エラー": "期待と違う場合は unittest の失敗として報告する", "補足": "外部への通信は無く、手元で完結する"}
class WireLicenseCheckTest(unittest.TestCase):
    # 登録名が仕様どおりであることを確かめる。
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_license_check_op")

    # 許可一覧に入る名前は ok が True になる。
    def test_allowed_name_returns_ok(self):
        result = run({"license_name": "MIT", "allowed": ["MIT", "BSD-3-Clause"]})
        self.assertIs(result["ok"], True)
        self.assertIsInstance(result["message"], str)

    # 戻り値のキーは ok と message の二つだけである。
    def test_result_has_exact_keys(self):
        result = run({"license_name": "MIT"})
        self.assertEqual(set(result.keys()), {"ok", "message"})

    # allowed を省略すると既定の一覧（MIT など）が使われる。
    def test_default_allowed_when_omitted(self):
        result = run({"license_name": "Apache-2.0"})
        self.assertIs(result["ok"], True)

    # allowed に None を渡した時も既定の一覧が使われる。
    def test_default_allowed_when_none(self):
        result = run({"license_name": "CC0-1.0", "allowed": None})
        self.assertIs(result["ok"], True)

    # 一覧に無い名前は ok が False になる。
    def test_unlisted_name_returns_not_ok(self):
        result = run({"license_name": "GPL-3.0", "allowed": ["MIT"]})
        self.assertIs(result["ok"], False)

    # 前後の空白と大文字小文字の違いは無視される。
    def test_name_is_normalized(self):
        result = run({"license_name": "  mit ", "allowed": ["MIT"]})
        self.assertIs(result["ok"], True)

    # 空文字の名前は不合格になる。
    def test_empty_name_returns_not_ok(self):
        result = run({"license_name": "   ", "allowed": ["MIT"]})
        self.assertIs(result["ok"], False)

    # params が dict でない時は TypeError になる。
    def test_params_not_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            run(["MIT"])

    # license_name が無い時は ValueError になる。
    def test_missing_license_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"allowed": ["MIT"]})

    # license_name が str でない時は TypeError がそのまま伝わる。
    def test_non_str_license_name_raises_type_error(self):
        with self.assertRaises(TypeError):
            run({"license_name": 1})

    # allowed が list でない時は TypeError がそのまま伝わる。
    def test_allowed_not_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            run({"license_name": "MIT", "allowed": "MIT"})

    # allowed の要素が str でない時は TypeError がそのまま伝わる。
    def test_allowed_non_str_item_raises_type_error(self):
        with self.assertRaises(TypeError):
            run({"license_name": "MIT", "allowed": ["MIT", 3]})


if __name__ == "__main__":
    unittest.main()
