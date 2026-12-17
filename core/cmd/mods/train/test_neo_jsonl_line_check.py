import unittest

from neo_jsonl_line_check import check_jsonl_line


class CheckJsonlLineTest(unittest.TestCase):
    # 正常系: 1 行の JSON オブジェクトを通し、キーをソートして返すことを確認する

    def test_object_line_is_ok_with_sorted_keys(self):
        result = check_jsonl_line('{"b": 1, "a": "x"}')
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])
        self.assertEqual(result["keys"], ["a", "b"])

    def test_empty_object_is_ok_with_no_keys(self):
        # 空のオブジェクトは有効な JSONL 行。キーが無いだけで問題にはしない
        result = check_jsonl_line("{}")
        self.assertTrue(result["ok"])
        self.assertEqual(result["keys"], [])

    def test_trailing_space_is_allowed(self):
        # 末尾の空白は改行ではないので、問題にせず解析する
        result = check_jsonl_line('{"a": 1}   ')
        self.assertTrue(result["ok"])

    # 境界・拒否系: 改行、解析失敗、dict 以外を problems に入れることを確認する

    def test_newline_is_reported_but_keys_are_kept(self):
        result = check_jsonl_line('{"a": 1}\n')
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertEqual(result["keys"], ["a"])

    def test_empty_string_is_parse_error(self):
        result = check_jsonl_line("")
        self.assertFalse(result["ok"])
        self.assertEqual(result["keys"], [])

    def test_broken_json_has_empty_keys(self):
        result = check_jsonl_line('{"a": ')
        self.assertFalse(result["ok"])
        self.assertEqual(result["keys"], [])
        self.assertEqual(len(result["problems"]), 1)

    def test_non_object_json_is_reported(self):
        # 配列・数値・文字列は JSON として正しくても dict ではない
        for line in ("[1, 2]", "3", '"text"', "null"):
            with self.subTest(line=line):
                result = check_jsonl_line(line)
                self.assertFalse(result["ok"])
                self.assertEqual(result["keys"], [])

    # 型エラー: str 以外を拒否することを確認する

    def test_non_str_is_type_error(self):
        for value in (None, b'{"a": 1}', 1, {"a": 1}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    check_jsonl_line(value)


if __name__ == "__main__":
    unittest.main()
