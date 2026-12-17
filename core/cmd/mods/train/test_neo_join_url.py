# neo_join_url の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"スラッシュの整えと空の経路・不正な基底と型違いの拒否を試験する"}}
import unittest

from neo_join_url import join_url


class JoinUrlTest(unittest.TestCase):
    # {"責務":{"JoinUrlTest":"join_url の連結結果と拒否する入力を試験する"}}

    # 試験名: 境界の / を一つずつ整えて連結する
    def test_joins_with_single_slash(self):
        self.assertEqual(join_url("https://a.example/", "/v1/models"), "https://a.example/v1/models")
        self.assertEqual(join_url("http://localhost:8000", "api"), "http://localhost:8000/api")
        self.assertEqual(join_url("https://a.example/x/", "y/z"), "https://a.example/x/y/z")

    # 試験名: 経路が空なら基底をそのまま返す
    def test_empty_path_returns_base(self):
        self.assertEqual(join_url("https://a.example", ""), "https://a.example")
        self.assertEqual(join_url("http://localhost:8000", ""), "http://localhost:8000")

    # 試験名: http:// と https:// 以外で始まる基底は ValueError になる
    def test_base_without_http_scheme_is_rejected(self):
        with self.assertRaises(ValueError):
            join_url("ftp://a.example", "x")
        with self.assertRaises(ValueError):
            join_url("a.example/", "x")

    # 試験名: 基底が接頭辞だけ、または str 以外なら拒否する
    def test_bad_base_and_types_are_rejected(self):
        with self.assertRaises(ValueError):
            join_url("https://", "x")
        with self.assertRaises(TypeError):
            join_url(None, "x")
        with self.assertRaises(TypeError):
            join_url("https://a.example", 1)


if __name__ == "__main__":
    unittest.main()
