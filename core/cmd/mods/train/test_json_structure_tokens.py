# json_structure_tokens の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"JSON の構造記号の取り出しを、正常・壊れた・空の入力で試験する"}}
import unittest

from json_structure_tokens import json_structure_tokens


class JsonStructureTokensTest(unittest.TestCase):
    # {"責務":{"JsonStructureTokensTest":"json_structure_tokens の記号の列・個数・拒否する入力を試験する"}}

    # 試験名: オブジェクトと配列の記号が順番どおりに並ぶ
    def test_structure_symbols_are_in_order(self):
        result = json_structure_tokens({"a": [1, 2]})
        self.assertIsInstance(result, dict)
        self.assertEqual(result["記号"], ["{", ":", "[", ",", "]", "}"])
        self.assertEqual(result["個数"], 6)

    # 試験名: 複数の項目の間には「,」と「:」が入る
    def test_multiple_entries_have_separators(self):
        result = json_structure_tokens({"a": 1, "b": 2})
        self.assertEqual(result["記号"], ["{", ":", ",", ":", "}"])

    # 試験名: 文字列や数値は記号に含まれない
    def test_scalars_are_not_symbols(self):
        result = json_structure_tokens(["x", 1, None])
        self.assertEqual(result["記号"], ["[", ",", ",", "]"])

    # 試験名: 壊れた入力（キーが文字列でない、NaN）は ValueError になる
    def test_broken_input_raises_value_error(self):
        with self.assertRaises(ValueError):
            json_structure_tokens({1: "a"})
        with self.assertRaises(ValueError):
            json_structure_tokens([float("inf")])

    # 試験名: 空の配列と空のオブジェクトは開始と終了の二つだけになる
    def test_empty_containers_have_two_symbols(self):
        self.assertEqual(json_structure_tokens([])["記号"], ["[", "]"])
        self.assertEqual(json_structure_tokens({})["記号"], ["{", "}"])
        self.assertEqual(json_structure_tokens("text"), {"記号": [], "個数": 0})


if __name__ == "__main__":
    unittest.main()
