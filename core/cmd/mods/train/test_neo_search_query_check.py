# 判断: 純粋関数。副作用なし。
import unittest

from neo_search_query_check import neo_search_query_check


class TestNeoSearchQueryCheck(unittest.TestCase):
    # 正常系: 通常の検索語は ok
    def test_normal(self):
        self.assertEqual(neo_search_query_check("学習"), {"ok": True, "problems": []})

    # 境界: 空・空白のみは不正、200 字ちょうどは ok、201 字は不正
    def test_boundary(self):
        for empty in ("", "   "):
            with self.subTest(value=empty):
                self.assertEqual(
                    neo_search_query_check(empty),
                    {"ok": False, "problems": ["検索語が不正"]},
                )
        self.assertTrue(neo_search_query_check("a" * 200)["ok"])
        self.assertEqual(
            neo_search_query_check("a" * 201),
            {"ok": False, "problems": ["検索語が不正"]},
        )

    # 型エラー: str 以外は TypeError
    def test_type_error(self):
        for bad in (None, 1, b"abc", ["語"]):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    neo_search_query_check(bad)


if __name__ == "__main__":
    unittest.main()
