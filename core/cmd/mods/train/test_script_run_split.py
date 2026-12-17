# script_run_split の試験。正常な例・壊れた例・空の入力の 3 点と、戻り値の型と文字種名を確かめる。
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import script_run_split as m  # noqa: E402


# {
#   "責務": {"ScriptRunSplitTest": "文字種の区間分けと拒否を確かめる"},
#   "処理": ["日本語と英語の混在を区間に分ける", "同じ文字種は一区間にまとめる", "非文字列を拒否する", "空の入力と戻り値の型を確かめる"],
#   "引数": {},
#   "戻り値": {},
#   "副作用": {}
# }
class ScriptRunSplitTest(unittest.TestCase):
    # 正常な例: 漢字・ひらがな・ラテン文字・数字・記号の切れ目で区間が分かれる
    def test_mixed_text_is_split(self):
        out = m.script_run_split("日本語のabc123!")
        self.assertEqual(out, {"runs": [
            {"script": "kanji", "text": "日本語"},
            {"script": "hiragana", "text": "の"},
            {"script": "latin", "text": "abc"},
            {"script": "digit", "text": "123"},
            {"script": "symbol", "text": "!"},
        ]})

    # 正常な例: カタカナと長音記号は同じ区間にまとまる
    def test_katakana_run(self):
        out = m.script_run_split("コーヒー")
        self.assertEqual(out, {"runs": [{"script": "katakana", "text": "コーヒー"}]})

    # 壊れた例: 文字列でない入力は TypeError で拒否する
    def test_non_string_is_refused(self):
        with self.assertRaises(TypeError):
            m.script_run_split(b"abc")

    # 空の入力: 空の文字列は区間の列が空になる
    def test_empty_input(self):
        self.assertEqual(m.script_run_split(""), {"runs": []})

    # 戻り値の型と文字種名を確かめる
    def test_return_type_and_script_names(self):
        out = m.script_run_split("a 1")
        self.assertIsInstance(out, dict)
        self.assertIsInstance(out["runs"], list)
        self.assertEqual([r["script"] for r in out["runs"]], ["latin", "space", "digit"])
        self.assertTrue(all(isinstance(r["text"], str) for r in out["runs"]))


if __name__ == "__main__":
    unittest.main()
