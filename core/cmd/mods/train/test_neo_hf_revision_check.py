# 判断: 純粋関数。副作用なし。
import json
import unittest
from pathlib import Path

from neo_hf_revision_check import neo_hf_revision_check


class NeoHfRevisionCheckTest(unittest.TestCase):
    # 正常系: 許可文字だけの版は ok
    def test_valid_revisions_ok(self):
        self.assertEqual(neo_hf_revision_check("refs/heads/main-1_x.y"), {"ok": True, "problems": []})

    # 境界: 空は不正、100 字はちょうど ok、101 字は不正
    def test_length_boundary(self):
        self.assertFalse(neo_hf_revision_check("")["ok"])
        self.assertTrue(neo_hf_revision_check("v" * 100)["ok"])
        self.assertEqual(neo_hf_revision_check("v" * 101)["problems"], ["版の形式が違う"])

    # 許可外: 空白・記号・日本語は不正
    def test_disallowed_chars(self):
        for rev in ["main branch", "v1@2", "版1"]:
            with self.subTest(rev=rev):
                self.assertFalse(neo_hf_revision_check(rev)["ok"])

    # 型エラー: str 以外は TypeError
    def test_type_errors(self):
        with self.assertRaises(TypeError):
            neo_hf_revision_check(None)
        with self.assertRaises(TypeError):
            neo_hf_revision_check(100)

    # JSON 風コメントは # を外すと json.loads で読めること
    def test_comment_is_json(self):
        lines = Path(__file__).with_name("neo_hf_revision_check.py").read_text(encoding="utf-8").splitlines()
        comments = [line[1:] for line in lines if line.startswith("# {")]
        self.assertGreaterEqual(len(comments), 1)
        for text in comments:
            json.loads(text)


if __name__ == "__main__":
    unittest.main()
