# doc_search の試験。標準ライブラリの unittest だけを使い、文書は試験の中で作る。
# {"責務":{"module":"search の一致・全語一致・大文字小文字・空の query・一致なし・前後の一行と、不正な入力を確かめる"},
#  "補足":"一時ファイルは使わず、docs は辞書の一覧として直接渡す。"}
import unittest

import doc_search


# {"責務":{"DocSearchTest":"search の振る舞いを確かめる試験の集まり"}}
class DocSearchTest(unittest.TestCase):
    # {"責務":{"setUp":"試験で共通に使う文書の一覧を作る"},
    #  "副作用":"self.docs を設定する"}
    def setUp(self):
        self.docs = [
            {"name": "規程.txt", "text": "経費の申請は月末までに行う\n交通費は実費とする\n\n領収書を保管する"},
            {"name": "手順.md", "text": "Deploy the App\nrun tests before deploy\nDone"},
        ]

    # 一つの語を含む行が一致し、件名・行番号・行が返ることを確かめる
    def test_single_term_match(self):
        hits = doc_search.search(self.docs, "経費")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["name"], "規程.txt")
        self.assertEqual(hits[0]["line_no"], 1)
        self.assertEqual(hits[0]["line"], "経費の申請は月末までに行う")

    # 空白で区切った語の全部を含む行だけが一致することを確かめる
    def test_all_terms_must_match(self):
        hits = doc_search.search(self.docs, "deploy tests")
        self.assertEqual([h["line_no"] for h in hits], [2])
        self.assertEqual(hits[0]["name"], "手順.md")
        # 語の一つだけを含む行は一致しない
        self.assertEqual(doc_search.search(self.docs, "deploy missing"), [])

    # 大文字小文字を区別せずに一致することを確かめる
    def test_case_insensitive(self):
        hits = doc_search.search(self.docs, "DEPLOY APP")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["line"], "Deploy the App")

    # 空の query と空白だけの query は ValueError になることを確かめる
    def test_empty_query_raises(self):
        with self.assertRaises(ValueError):
            doc_search.search(self.docs, "")
        with self.assertRaises(ValueError):
            doc_search.search(self.docs, "   ")

    # 一致する行が無い時は空の一覧を返すことを確かめる
    def test_no_match_returns_empty_list(self):
        self.assertEqual(doc_search.search(self.docs, "存在しない語"), [])

    # 一致行の前後の一行が context に入り、先頭と末尾では空文字になることを確かめる
    def test_context_has_neighbor_lines(self):
        hits = doc_search.search(self.docs, "交通費")
        self.assertEqual(hits[0]["line_no"], 2)
        self.assertEqual(hits[0]["context"], {
            "before": "経費の申請は月末までに行う",
            "after": "",
        })
        # 先頭の行は前の行が無いので空文字になる
        head = doc_search.search(self.docs, "経費")
        self.assertEqual(head[0]["context"]["before"], "")
        self.assertEqual(head[0]["context"]["after"], "交通費は実費とする")

    # 空行も行として数え、前後の一行に含まれることを確かめる
    def test_blank_line_counts_as_line(self):
        hits = doc_search.search(self.docs, "領収書")
        self.assertEqual(hits[0]["line_no"], 4)
        self.assertEqual(hits[0]["context"]["before"], "")

    # 文書の順と行の順が保たれ、入力の一覧が書き換わらないことを確かめる
    def test_order_and_input_unchanged(self):
        snapshot = [dict(d) for d in self.docs]
        hits = doc_search.search(self.docs, "run")
        self.assertEqual([h["line_no"] for h in hits], [2])
        self.assertEqual(self.docs, snapshot)

    # docs が一覧でない、または要素の形が違う時は TypeError になることを確かめる
    def test_invalid_docs_raises_type_error(self):
        with self.assertRaises(TypeError):
            doc_search.search("経費", "経費")
        with self.assertRaises(TypeError):
            doc_search.search([("規程", "経費")], "経費")
        with self.assertRaises(TypeError):
            doc_search.search([{"name": "規程"}], "経費")
        with self.assertRaises(TypeError):
            doc_search.search([{"name": 1, "text": "経費"}], "経費")

    # query が文字列でない時は TypeError になることを確かめる
    def test_non_string_query_raises_type_error(self):
        with self.assertRaises(TypeError):
            doc_search.search(self.docs, None)


if __name__ == "__main__":
    unittest.main()
