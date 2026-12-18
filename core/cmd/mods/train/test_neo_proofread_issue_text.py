# 判断: 純粋関数。副作用なし。
# neo_proofread_issue_text（U9068）の試験。正常系・境界・型エラーを確かめる。

import unittest

from neo_proofread_issue_text import neo_proofread_issue_text


class TestNeoProofreadIssueText(unittest.TestCase):
    # 正常系: 1 件以上は「指摘 N 件」
    def test_positive_count(self):
        self.assertEqual(neo_proofread_issue_text(1), "指摘 1 件")
        self.assertEqual(neo_proofread_issue_text(12), "指摘 12 件")

    # 境界: 0 件は「指摘なし」、0 の次は「指摘 1 件」
    def test_boundary_zero_and_one(self):
        self.assertEqual(neo_proofread_issue_text(0), "指摘なし")
        self.assertEqual(neo_proofread_issue_text(1), "指摘 1 件")

    # 範囲外: 負の件数は ValueError
    def test_negative_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_proofread_issue_text(-1)

    # 型エラー: int 以外、bool を含む
    def test_type_error(self):
        for bad in [True, False, 1.0, "3", None, [1]]:
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    neo_proofread_issue_text(bad)


if __name__ == "__main__":
    unittest.main()
