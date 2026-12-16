# 原稿用紙の字数（U4217）の試験。manuscript_count.manuscript_pages の数え方と不正入力の拒否を確かめる。
# 外部接続は使わない。
# {"責務":{"module":"manuscript_pages の字数・行数・枚数と ValueError による拒否を試験する"},
#  "処理":["改行と段落の字数を数え、枚数を返すことを確かめる","不正な本文・字数・行数を ValueError で拒否することを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest

from manuscript_count import manuscript_pages


# {"責務":{"ManuscriptPagesTest":"原稿用紙の字数と枚数の正常系と不正入力を試験する"},
#  "フィールド":{},
#  "処理":["改行と段落の字数を数え、枚数を返す","空の本文を 0 にする","不正な入力を ValueError にする"]}
class ManuscriptPagesTest(unittest.TestCase):
    # 改行と段落の字数を数え、枚数を返す
    def test_改行と段落の字数を数え_枚数を返す(self):
        # 段落は "ab" "" "cd"。空の段落も 1 行。一行 2 字・一枚 2 行
        result = manuscript_pages("ab\n\ncd", 2, 2)
        self.assertEqual(result, {"chars": 4, "lines": 3, "pages": 2})

    # 長い段落は一行の字数で折り返して数える
    def test_長い段落は折り返して数える(self):
        # "abcde" は 2 字ずつ 3 行
        result = manuscript_pages("abcde", 2, 10)
        self.assertEqual(result, {"chars": 5, "lines": 3, "pages": 1})

    # 末尾の改行は段落を増やさない
    def test_末尾の改行は段落を増やさない(self):
        result = manuscript_pages("ab\n", 2, 10)
        self.assertEqual(result, {"chars": 2, "lines": 1, "pages": 1})

    # 空の本文は 0 字・0 行・0 枚
    def test_空の本文は0を返す(self):
        result = manuscript_pages("", 20, 20)
        self.assertEqual(result, {"chars": 0, "lines": 0, "pages": 0})

    # 不正な入力は ValueError で拒否する
    def test_不正な入力を拒否する(self):
        with self.assertRaises(ValueError):
            manuscript_pages(None, 20, 20)
        with self.assertRaises(ValueError):
            manuscript_pages("a\rb", 20, 20)
        with self.assertRaises(ValueError):
            manuscript_pages("a", 0, 20)
        with self.assertRaises(ValueError):
            manuscript_pages("a", 20, True)
        with self.assertRaises(ValueError):
            manuscript_pages("a", 20.0, 20)


if __name__ == "__main__":
    unittest.main()
