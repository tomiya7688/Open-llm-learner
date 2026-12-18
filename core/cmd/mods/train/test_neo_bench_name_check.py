# neo_bench_name_check（U9050）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"ベンチマーク名の形式、字数の境界、型エラーを試験する"}}
import unittest

from neo_bench_name_check import neo_bench_name_check

NG = {"ok": False, "problems": ["名前の形式が違う"]}
OK = {"ok": True, "problems": []}


class NeoBenchNameCheckTest(unittest.TestCase):
    # {"責務":{"NeoBenchNameCheckTest":"名前の形式検査と拒否する入力を試験する"}}

    # 試験名: 英小文字・数字・ハイフンだけなら ok
    def test_accepts_allowed_chars(self):
        self.assertEqual(neo_bench_name_check("bench-01"), OK)
        self.assertEqual(neo_bench_name_check("a"), OK)

    # 試験名: 字数の境界（1 字と 64 字は ok、0 字と 65 字は問題）
    def test_length_boundaries(self):
        self.assertEqual(neo_bench_name_check("a" * 64), OK)
        self.assertEqual(neo_bench_name_check("a" * 65), NG)
        self.assertEqual(neo_bench_name_check(""), NG)

    # 試験名: 大文字・空白・記号・末尾改行は問題
    def test_rejects_other_chars(self):
        for bad in ("Bench", "my bench", "a_b", "a.b", "name\n"):
            with self.subTest(name=bad):
                self.assertEqual(neo_bench_name_check(bad), NG)

    # 試験名: str 以外は TypeError
    def test_rejects_wrong_type(self):
        for bad in (None, 1, b"bench"):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    neo_bench_name_check(bad)


if __name__ == "__main__":
    unittest.main()
