import unittest

from neo_prompt_template_check import neo_prompt_template_check


class NeoPromptTemplateCheckTest(unittest.TestCase):
    # 正常系: 差し込み位置がある例を確認する

    def test_plain_template_is_ok(self):
        self.assertEqual(neo_prompt_template_check("質問: {input}"), {"ok": True, "problems": []})

    def test_placeholder_only_is_ok(self):
        self.assertTrue(neo_prompt_template_check("{input}")["ok"])

    def test_two_placeholders_is_ok(self):
        self.assertTrue(neo_prompt_template_check("{input} と {input}")["ok"])

    def test_placeholder_at_end_is_ok(self):
        self.assertTrue(neo_prompt_template_check("要約してください: {input}")["ok"])

    def test_multiline_template_is_ok(self):
        self.assertTrue(neo_prompt_template_check("A\nB\n{input}\n")["ok"])

    def test_other_placeholder_with_input_is_ok(self):
        self.assertTrue(neo_prompt_template_check("{name} {input}")["ok"])

    def test_ok_result_has_empty_problems(self):
        self.assertEqual(neo_prompt_template_check("{input}")["problems"], [])

    def test_failure_message_is_fixed(self):
        self.assertEqual(neo_prompt_template_check("なし")["problems"], ["{input} がない"])

    # 拒否系: 差し込み位置がない例と型違いを確認する

    def test_empty_template_is_not_ok(self):
        self.assertFalse(neo_prompt_template_check("")["ok"])

    def test_no_placeholder_is_not_ok(self):
        self.assertFalse(neo_prompt_template_check("質問してください")["ok"])

    def test_other_placeholder_only_is_not_ok(self):
        self.assertFalse(neo_prompt_template_check("{name}")["ok"])

    def test_input_without_braces_is_not_ok(self):
        self.assertFalse(neo_prompt_template_check("input")["ok"])

    def test_single_brace_is_not_ok(self):
        self.assertFalse(neo_prompt_template_check("{input")["ok"])

    def test_uppercase_key_is_not_ok(self):
        self.assertFalse(neo_prompt_template_check("{INPUT}")["ok"])

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_prompt_template_check(None)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_prompt_template_check(False)


if __name__ == "__main__":
    unittest.main()
