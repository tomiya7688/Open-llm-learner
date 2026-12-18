# 判断: 純粋関数。副作用なし。
import json
import unittest
from pathlib import Path

from neo_hf_repo_id_check import neo_hf_repo_id_check


class NeoHfRepoIdCheckTest(unittest.TestCase):
    # 正常系: 所有者/名前の形で、許可文字だけなら ok
    def test_valid_repo_ids(self):
        self.assertEqual(neo_hf_repo_id_check("org-1/model_v2.0"), {"ok": True, "problems": []})

    # 境界: 区切りが無い・多い・どちらかの部が空なら不正
    def test_shape_boundaries(self):
        for repo_id in ["model", "a/b/c", "/name", "owner/", "/"]:
            with self.subTest(repo_id=repo_id):
                self.assertEqual(neo_hf_repo_id_check(repo_id)["problems"], ["リポジトリ ID の形式が違う"])

    # 許可外: スラッシュ以外の記号や空白は不正
    def test_disallowed_chars(self):
        for repo_id in ["own er/name", "owner/na#me", "オーナー/name"]:
            with self.subTest(repo_id=repo_id):
                self.assertFalse(neo_hf_repo_id_check(repo_id)["ok"])

    # 型エラー: str 以外は TypeError
    def test_type_errors(self):
        with self.assertRaises(TypeError):
            neo_hf_repo_id_check(None)
        with self.assertRaises(TypeError):
            neo_hf_repo_id_check(1)

    # JSON 風コメントは # を外すと json.loads で読めること
    def test_comment_is_json(self):
        lines = Path(__file__).with_name("neo_hf_repo_id_check.py").read_text(encoding="utf-8").splitlines()
        comments = [line[1:] for line in lines if line.startswith("# {")]
        self.assertGreaterEqual(len(comments), 1)
        for text in comments:
            json.loads(text)


if __name__ == "__main__":
    unittest.main()
