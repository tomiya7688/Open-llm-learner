import unittest

from neo_cli_bool_text import cli_bool_text


class CliBoolTextTest(unittest.TestCase):
    # 正常系: 真なら引数を返し、偽なら空文字を返すことを確認する

    def test_true_returns_long_option(self):
        self.assertEqual(cli_bool_text("verbose", True), "--verbose")

    def test_false_returns_empty_string(self):
        self.assertEqual(cli_bool_text("verbose", False), "")

    def test_hyphenated_name_is_kept(self):
        self.assertEqual(cli_bool_text("dry-run", True), "--dry-run")

    # 境界値: 一文字の名前や、ハイフンを含む名前の扱いを確認する

    def test_single_letter_name_is_valid(self):
        self.assertEqual(cli_bool_text("a", True), "--a")

    def test_name_is_checked_even_when_disabled(self):
        # 偽でも名前が不正なら例外にする（呼び出し側の誤りを早く見つけるため）
        with self.assertRaises(ValueError):
            cli_bool_text("Bad", False)

    # 値エラー: 形式が不正なフラグ名を拒否することを確認する

    def test_rejects_invalid_names(self):
        for name in ["", "Verbose", "1flag", "a_b", "x y", "x\n", "-x"]:
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    cli_bool_text(name, True)

    # 型エラー: str 以外の名前、bool 以外の真偽値を拒否することを確認する

    def test_rejects_non_str_name(self):
        for name in [None, 1, b"verbose"]:
            with self.subTest(name=name):
                with self.assertRaises(TypeError):
                    cli_bool_text(name, True)

    def test_rejects_non_bool_enabled(self):
        # 1 や 0 は数値として真偽に見えるが、bool ではないので TypeError にする
        for enabled in [1, 0, "yes", None]:
            with self.subTest(enabled=enabled):
                with self.assertRaises(TypeError):
                    cli_bool_text("verbose", enabled)


if __name__ == "__main__":
    unittest.main()
