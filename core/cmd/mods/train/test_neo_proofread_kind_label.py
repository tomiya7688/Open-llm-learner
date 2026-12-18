# 判断: 純粋関数。副作用なし。
# neo_proofread_kind_label（U9069）の試験。正常系・境界・型エラーを確かめる。

import unittest

from neo_proofread_kind_label import neo_proofread_kind_label


class TestNeoProofreadKindLabel(unittest.TestCase):
    # 正常系: 3 つの種類がそれぞれの表示名になる
    def test_three_kinds(self):
        self.assertEqual(neo_proofread_kind_label("spelling"), "誤字")
        self.assertEqual(neo_proofread_kind_label("grammar"), "文法")
        self.assertEqual(neo_proofread_kind_label("style"), "文体")

    # 境界: 大文字・前後の空白・空文字は対応表に無いので拒否する
    def test_boundary_unknown_text_rejected(self):
        for bad in ["Spelling", " grammar", "style ", "", "tone"]:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    neo_proofread_kind_label(bad)

    # 型エラー: 文字列以外（bool を含む）は TypeError
    def test_type_error(self):
        for bad in [None, 0, True, False, ["style"], b"style"]:
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    neo_proofread_kind_label(bad)


if __name__ == "__main__":
    unittest.main()
