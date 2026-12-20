"""wire_document_structure_summary.run と OP_NAME の単体試験。"""

import copy
import unittest

from wire_document_structure_summary import OP_NAME, run


class WireDocumentStructureSummaryTest(unittest.TestCase):
    # OP_NAME は固定のオペレーション名と一致する。
    def test_op_name_value(self):
        self.assertEqual(OP_NAME, "utility_document_structure_summary_op")

    # 正常系: Markdown の見出しを含む文字列で summary キーを持つ辞書が返る。
    def test_normal_call_with_markdown_heading_returns_summary_key(self):
        result = run({"text": "# 見出し\n本文です\n"})
        self.assertIsInstance(result, dict)
        self.assertIn("summary", result)
        self.assertEqual(result["summary"]["lines"], 2)

    # 異常系: dict 以外の入力は TypeError になる。
    def test_non_dict_input_raises_type_error(self):
        with self.assertRaises(TypeError):
            run("# 見出し")
        with self.assertRaises(TypeError):
            run(None)

    # 異常系: text キーが無ければ ValueError になる。
    def test_missing_text_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # 副作用: 入力辞書は呼び出し前後で変わらない。
    def test_input_dict_is_not_mutated(self):
        params = {"text": "# 見出し\n本文\n", "extra": 1}
        before = copy.deepcopy(params)
        run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
