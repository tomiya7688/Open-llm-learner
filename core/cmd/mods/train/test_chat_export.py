# chat_export.to_markdown の試験（U1919）。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"会話の Markdown 書き出しの正しさと、不正な入力の拒否を確かめる"},
#  "処理":["基本の書き出し・見出し・未知の役割の拒否・タイトルの改行の除去・空の一覧・文字列以外の拒否を試験する"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
import unittest

from chat_export import to_markdown


# {"責務":{"ChatExportTest":"to_markdown の振る舞いを試験する"},
#  "処理":["正常な入力の出力を完全一致で比べる","不正な入力が ValueError になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
class ChatExportTest(unittest.TestCase):

    # {"責務":{"test_basic_export":"役割の見出しと本文を含む基本の書き出しを確かめる"},"引数":{},"戻り値":{"型":"なし"},"副作用":{"ファイル":"なし"}}
    def test_basic_export(self):
        messages = [
            {"role": "user", "text": "こんにちは"},
            {"role": "assistant", "text": "はい、こんにちは。"},
        ]
        got = to_markdown(messages, "挨拶")
        expected = "# 挨拶\n\n## あなた\n\nこんにちは\n\n## アシスタント\n\nはい、こんにちは。\n"
        self.assertEqual(got, expected)

    # {"責務":{"test_role_headings":"user と assistant の見出しが正しく付くことを確かめる"},"引数":{},"戻り値":{"型":"なし"},"副作用":{"ファイル":"なし"}}
    def test_role_headings(self):
        got = to_markdown([{"role": "user", "text": "a"}], "t")
        self.assertIn("## あなた\n\na", got)
        self.assertNotIn("## アシスタント", got)
        got = to_markdown([{"role": "assistant", "text": "b"}], "t")
        self.assertIn("## アシスタント\n\nb", got)
        self.assertNotIn("## あなた", got)

    # {"責務":{"test_unknown_role_rejected":"未知の役割と、役割・本文の欠けた項目が ValueError になることを確かめる"},"引数":{},"戻り値":{"型":"なし"},"副作用":{"ファイル":"なし"}}
    def test_unknown_role_rejected(self):
        bad_items = [
            {"role": "system", "text": "x"},
            {"role": "tool", "text": "x"},
            {"role": "User", "text": "x"},
            {"text": "x"},
            {"role": "user"},
        ]
        for item in bad_items:
            with self.subTest(item=item):
                with self.assertRaises(ValueError):
                    to_markdown([item], "t")

    # {"責務":{"test_title_newlines_removed":"タイトルの改行が空白に置き換わることを確かめる"},"引数":{},"戻り値":{"型":"なし"},"副作用":{"ファイル":"なし"}}
    def test_title_newlines_removed(self):
        got = to_markdown([], "一行目\n二行目\r\n三行目\r四行目")
        self.assertEqual(got.split("\n")[0], "# 一行目 二行目 三行目 四行目")
        self.assertEqual(got, "# 一行目 二行目 三行目 四行目\n")

    # {"責務":{"test_empty_messages":"空の一覧ではタイトルだけの Markdown になることを確かめる"},"引数":{},"戻り値":{"型":"なし"},"副作用":{"ファイル":"なし"}}
    def test_empty_messages(self):
        self.assertEqual(to_markdown([], "空"), "# 空\n")
        self.assertEqual(to_markdown((), "空"), "# 空\n")

    # {"責務":{"test_non_string_rejected":"文字列以外の役割・本文・タイトル・一覧が ValueError になることを確かめる"},"引数":{},"戻り値":{"型":"なし"},"副作用":{"ファイル":"なし"}}
    def test_non_string_rejected(self):
        with self.subTest("text が文字列でない"):
            with self.assertRaises(ValueError):
                to_markdown([{"role": "user", "text": 1}], "t")
        with self.subTest("role が文字列でない"):
            with self.assertRaises(ValueError):
                to_markdown([{"role": None, "text": "x"}], "t")
        with self.subTest("title が文字列でない"):
            with self.assertRaises(ValueError):
                to_markdown([], None)
        with self.subTest("messages が一覧でない"):
            with self.assertRaises(ValueError):
                to_markdown("abc", "t")


if __name__ == "__main__":
    unittest.main()
