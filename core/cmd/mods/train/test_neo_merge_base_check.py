import unittest

from neo_merge_base_check import neo_merge_base_check


class NeoMergeBaseCheckTest(unittest.TestCase):
    # 正常系: 基底が一致すれば問題なしを確認する

    def test_same_hash_is_ok(self):
        self.assertEqual(
            neo_merge_base_check("abc123", "abc123"),
            {"ok": True, "problems": []},
        )

    # 拒否系: 不一致と型違いを確認する

    def test_different_hash_reports_problem(self):
        self.assertEqual(
            neo_merge_base_check("abc123", "def456"),
            {"ok": False, "problems": ["基底が違う"]},
        )

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_merge_base_check(123, "abc")
        with self.assertRaises(TypeError):
            neo_merge_base_check("abc", None)


if __name__ == "__main__":
    unittest.main()
