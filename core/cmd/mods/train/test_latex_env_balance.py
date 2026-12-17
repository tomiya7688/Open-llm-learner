# latex_env_balance の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"LaTeX の環境の対応検査を、正常・壊れた・空の入力で試験する"}}
import unittest

from latex_env_balance import latex_env_balance


class LatexEnvBalanceTest(unittest.TestCase):
    # {"責務":{"LatexEnvBalanceTest":"latex_env_balance の判定・戻り値の型・表示を試験する"}}

    # 試験名: 正しく入れ子になった環境は balanced になる
    def test_nested_environments_are_balanced(self):
        # itemize の中に enumerate を入れた正しい例
        text = "\\begin{itemize}\\begin{enumerate}\\item a\\end{enumerate}\\end{itemize}"
        result = latex_env_balance(text)
        self.assertIsInstance(result, dict)
        self.assertEqual(result["判定"], "balanced")
        self.assertIsNone(result["最初の不一致"])
        self.assertEqual(result["未終了の環境"], [])
        self.assertEqual(result["文言"], "環境の対応は正しいです")

    # 試験名: 閉じていない環境は unclosed になり、名前が残る
    def test_unclosed_environment_is_reported(self):
        result = latex_env_balance("\\begin{document}\\begin{table}")
        self.assertEqual(result["判定"], "unclosed")
        self.assertIsNone(result["最初の不一致"])
        self.assertEqual(result["未終了の環境"], ["document", "table"])
        self.assertEqual(result["文言"], "閉じていない環境があります")

    # 試験名: 名前の違う end は mismatch になり、位置と環境名が分かる
    def test_mismatched_end_is_reported_with_position(self):
        text = "\\begin{itemize}\\end{enumerate}"
        result = latex_env_balance(text)
        self.assertEqual(result["判定"], "mismatch")
        # \begin{itemize} は 15 文字なので、\end の位置は 15
        self.assertEqual(result["最初の不一致"]["位置"], 15)
        self.assertEqual(result["最初の不一致"]["環境名"], "enumerate")
        self.assertIn("itemize", result["最初の不一致"]["理由"])
        self.assertEqual(result["文言"], "環境の対応が壊れています")

    # 試験名: 対応する begin の無い end は mismatch になる
    def test_stray_end_is_mismatch(self):
        result = latex_env_balance("\\end{document}")
        self.assertEqual(result["判定"], "mismatch")
        self.assertEqual(result["最初の不一致"]["位置"], 0)

    # 試験名: コメントの中の環境は数えない
    def test_commented_environment_is_ignored(self):
        result = latex_env_balance("% \\begin{table}\n\\begin{a}\\end{a}")
        self.assertEqual(result["判定"], "balanced")

    # 試験名: 空の文字列は balanced になる
    def test_empty_string_is_balanced(self):
        result = latex_env_balance("")
        self.assertEqual(result["判定"], "balanced")
        self.assertEqual(result["未終了の環境"], [])

    # 試験名: 文字列以外は ValueError になる
    def test_non_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            latex_env_balance(None)


if __name__ == "__main__":
    unittest.main()
