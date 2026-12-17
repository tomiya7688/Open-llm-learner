# structure_vocab_list の試験。正常な例・壊れた例・空の入力の 3 点と、戻り値の型を確かめる。
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import structure_vocab_list as m  # noqa: E402


# {
#   "責務": {"StructureVocabListTest": "形式名から構造記号の一覧と拒否を確かめる"},
#   "処理": ["json の並びの順番を確かめる", "plain は空の列を返す", "未知の形式名と空の入力を拒否する", "戻り値の型を確かめる"],
#   "引数": {},
#   "戻り値": {},
#   "副作用": {}
# }
class StructureVocabListTest(unittest.TestCase):
    # 正常な例: json の構造記号が決まった順番で返る
    def test_json_order(self):
        out = m.structure_vocab_list("json")
        self.assertEqual(out, {"format": "json", "tokens": ["{", "}", "[", "]", ":", ","]})

    # 正常な例: plain は構造記号を持たず、空の列になる
    def test_plain_is_empty(self):
        self.assertEqual(m.structure_vocab_list("plain"), {"format": "plain", "tokens": []})

    # 壊れた例: 未知の形式名は ValueError
    def test_unknown_format_is_refused(self):
        with self.assertRaises(ValueError):
            m.structure_vocab_list("yaml")

    # 空の入力: 空の文字列は ValueError
    def test_empty_input_is_refused(self):
        with self.assertRaises(ValueError):
            m.structure_vocab_list("")

    # 戻り値は呼び出しごとに新しいリストで、表の内容が変わらない
    def test_returned_list_is_a_copy(self):
        m.structure_vocab_list("csv")["tokens"].append("x")
        self.assertEqual(m.structure_vocab_list("csv")["tokens"], [",", "\n"])

    # 戻り値の型を確かめる
    def test_return_type(self):
        out = m.structure_vocab_list("xml")
        self.assertIsInstance(out, dict)
        self.assertIsInstance(out["tokens"], list)
        self.assertTrue(all(isinstance(t, str) for t in out["tokens"]))

    # 型の誤りは TypeError
    def test_non_string_is_refused(self):
        with self.assertRaises(TypeError):
            m.structure_vocab_list(None)


if __name__ == "__main__":
    unittest.main()
