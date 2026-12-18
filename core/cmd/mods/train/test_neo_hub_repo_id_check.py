import unittest

from neo_hub_repo_id_check import neo_hub_repo_id_check


# 正常系の試験
class TestNeoHubRepoIdCheck(unittest.TestCase):
    # 基本の owner/name は ok
    def test_basic_ok(self):
        self.assertEqual(neo_hub_repo_id_check("owner/name"), {"ok": True, "problems": []})

    # ハイフン・アンダースコア・ドットを含んでも ok
    def test_allowed_symbols_ok(self):
        self.assertTrue(neo_hub_repo_id_check("my-org/my_repo.v2")["ok"])

    # 大文字と数字を含んでも ok
    def test_uppercase_and_digits_ok(self):
        self.assertTrue(neo_hub_repo_id_check("User123/ABC")["ok"])

    # 1 文字ずつの owner と name も ok
    def test_single_char_parts_ok(self):
        self.assertTrue(neo_hub_repo_id_check("a/b")["ok"])

    # ドットを含む owner も ok
    def test_dot_in_owner_ok(self):
        self.assertTrue(neo_hub_repo_id_check("org.name/repo-name")["ok"])

    # ok のとき problems は空リスト
    def test_ok_has_empty_problems(self):
        self.assertEqual(neo_hub_repo_id_check("x/y")["problems"], [])

    # 結果は必ず ok と problems の 2 つのキーを持つ
    def test_result_keys(self):
        self.assertEqual(set(neo_hub_repo_id_check("x/y").keys()), {"ok", "problems"})

    # 同じ入力には同じ結果を返す
    def test_deterministic(self):
        self.assertEqual(neo_hub_repo_id_check("a/b"), neo_hub_repo_id_check("a/b"))


# 異常系の試験
class TestNeoHubRepoIdCheckErrors(unittest.TestCase):
    # 空文字はスラッシュがないので ok でない
    def test_empty_not_ok(self):
        self.assertFalse(neo_hub_repo_id_check("")["ok"])

    # スラッシュがない形は ok でない
    def test_no_slash_not_ok(self):
        self.assertFalse(neo_hub_repo_id_check("owner")["ok"])

    # スラッシュが 2 つ以上は ok でない
    def test_two_slashes_not_ok(self):
        self.assertFalse(neo_hub_repo_id_check("owner/name/extra")["ok"])

    # owner が空は ok でない
    def test_empty_owner_not_ok(self):
        self.assertFalse(neo_hub_repo_id_check("/name")["ok"])

    # name が空は ok でない
    def test_empty_name_not_ok(self):
        self.assertFalse(neo_hub_repo_id_check("owner/")["ok"])

    # 空白を含むと ok でない
    def test_space_not_ok(self):
        self.assertFalse(neo_hub_repo_id_check("own er/name")["ok"])

    # 記号 # を含むと ok でない
    def test_hash_not_ok(self):
        self.assertFalse(neo_hub_repo_id_check("owner/na#me")["ok"])

    # 日本語を含むと ok でなく、問題が 1 件以上入る
    def test_non_ascii_not_ok_with_problem(self):
        result = neo_hub_repo_id_check("owner/名前")
        self.assertFalse(result["ok"])
        self.assertTrue(len(result["problems"]) >= 1)

    # None は TypeError
    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_hub_repo_id_check(None)


if __name__ == "__main__":
    unittest.main()
