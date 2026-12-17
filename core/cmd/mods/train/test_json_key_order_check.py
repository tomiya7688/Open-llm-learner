# json_key_order_check の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"キーの辞書順、ネストの検査、不正な JSON・空・非文字列の扱いを試験する"}}
import unittest

from json_key_order_check import json_key_order_check


class JsonKeyOrderCheckTest(unittest.TestCase):
    # {"責務":{"JsonKeyOrderCheckTest":"json_key_order_check の正常・壊れた・空の入力を試験する"}}

    # 正常な例: キーが辞書順のオブジェクトは ok を真とし、列挙は空
    def test_sorted_keys_pass(self):
        result = json_key_order_check('{"a": 1, "b": {"c": 2, "d": 3}}')
        self.assertEqual(result, {"ok": True, "unsorted_keys": []})

    # 壊れた例: 直前より小さいキーを列挙する（ネストしたオブジェクトの中も検査する）
    def test_unsorted_keys_are_listed(self):
        result = json_key_order_check('{"b": 1, "a": 2, "x": {"z": 1, "y": 2}}')
        self.assertFalse(result["ok"])
        # 列挙の順は解析の完了順（内側のオブジェクトが先）なので、順は問わない
        self.assertCountEqual(result["unsorted_keys"], ["a", "y"])

    # 壊れた例: 不正な JSON は ValueError
    def test_invalid_json_raises_value_error(self):
        with self.assertRaises(ValueError):
            json_key_order_check('{"a": 1,')

    # 空の入力は ValueError
    def test_empty_input_raises_value_error(self):
        with self.assertRaises(ValueError):
            json_key_order_check("")

    # 不正な型は TypeError
    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            json_key_order_check(None)


if __name__ == "__main__":
    unittest.main()
