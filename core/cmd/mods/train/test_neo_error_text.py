# neo_error_text.explain の試験。正常・不正・空の入力を確かめる。ネットワークは使わない。

import unittest

from neo_error_text import explain


# {"責務":{"ExplainTest":"explain の既知の code の説明文、未知・空・型違いの扱いを試験する"},
#  "処理":["既知の 7 code の説明文を確かめる","未知・空の code を確かめる","型違いを確かめる"]}
class ExplainTest(unittest.TestCase):

    # {"責務":{"test_known_codes":"7 つの既知の code が仕様どおりの説明文を返すことを確かめる"},
    #  "処理":["各 code で explain を呼ぶ","期待する文と一致するか確かめる"]}
    def test_known_codes(self):
        expected = {
            "composition_empty": "層の並びが空です。",
            "composition_unknown_letter": "層に使えない文字があります（使えるのは M・W・G・S・A です）。",
            "composition_last_not_global": "最後の層は全体注意（G または A）にしてください。",
            "budget_exceeded": "予算を超えています。配置を見直してください。",
            "resume_mismatch": "保存時と組み立てが違うため再開できません。",
            "tier_unknown": "資源の階層が不明です。",
            "method_unverified": "未検証の手法のため既定の組み合わせには入れられません。",
        }
        for code, message in expected.items():
            with self.subTest(code=code):
                self.assertEqual(explain(code), message)

    # {"責務":{"test_unknown_code_raises":"知らない code が ValueError になることを確かめる"},
    #  "処理":["存在しない code で explain を呼ぶ","ValueError が出るか確かめる"]}
    def test_unknown_code_raises(self):
        with self.assertRaises(ValueError):
            explain("no_such_code")

    # {"責務":{"test_empty_code_raises":"空の code が ValueError になることを確かめる"},
    #  "処理":["空の文字列で explain を呼ぶ","ValueError が出るか確かめる"]}
    def test_empty_code_raises(self):
        with self.assertRaises(ValueError):
            explain("")

    # {"責務":{"test_case_sensitive":"大文字小文字を区別し、別表記を既知としないことを確かめる"},
    #  "処理":["大文字の code で explain を呼ぶ","ValueError が出るか確かめる"]}
    def test_case_sensitive(self):
        with self.assertRaises(ValueError):
            explain("BUDGET_EXCEEDED")

    # {"責務":{"test_non_string_raises":"文字列でない code が TypeError になることを確かめる"},
    #  "処理":["None と数値を渡す","TypeError が出るか確かめる"]}
    def test_non_string_raises(self):
        with self.assertRaises(TypeError):
            explain(None)
        with self.assertRaises(TypeError):
            explain(1)


if __name__ == "__main__":
    unittest.main()
