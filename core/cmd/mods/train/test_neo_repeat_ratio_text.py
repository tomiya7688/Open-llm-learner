import unittest

from neo_repeat_ratio_text import neo_repeat_ratio_text


# 正常系と異常系の試験をまとめる
class NeoRepeatRatioTextTest(unittest.TestCase):
    # 重複がなければ 0% になる
    def test_no_repeat_is_zero(self):
        self.assertEqual(neo_repeat_ratio_text(["a", "b", "c"]), "重複 0%")

    # 全部同じなら (4-1)*100//4 で 75% になる
    def test_all_same_is_75(self):
        self.assertEqual(neo_repeat_ratio_text(["a", "a", "a", "a"]), "重複 75%")

    # 1 件だけなら 0% になる
    def test_single_token_is_zero(self):
        self.assertEqual(neo_repeat_ratio_text(["x"]), "重複 0%")

    # 割合は整数切捨てになる（1/3 は 33%）
    def test_truncates_one_third(self):
        self.assertEqual(neo_repeat_ratio_text(["a", "a", "b"]), "重複 33%")

    # 2/3 は 66% に切り捨てられる
    def test_truncates_two_thirds(self):
        self.assertEqual(neo_repeat_ratio_text(["a", "a", "a", "b"]), "重複 50%")

    # 種類が 2 つの長い一覧は 99% 未満で切り捨てられる
    def test_large_list_below_hundred(self):
        tokens = ["a"] * 200 + ["b"]
        self.assertEqual(neo_repeat_ratio_text(tokens), "重複 99%")

    # 同じ内容の順番が違っても結果は同じになる
    def test_order_does_not_matter(self):
        self.assertEqual(
            neo_repeat_ratio_text(["a", "b", "a"]),
            neo_repeat_ratio_text(["b", "a", "a"]),
        )

    # 空文字列のトークンも通常のトークンとして数える
    def test_empty_string_token_counts(self):
        self.assertEqual(neo_repeat_ratio_text(["", ""]), "重複 50%")

    # 戻り値は「重複」で始まる
    def test_result_prefix(self):
        self.assertTrue(neo_repeat_ratio_text(["a", "b"]).startswith("重複 "))

    # tokens が tuple なら TypeError
    def test_tuple_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_repeat_ratio_text(("a", "b"))

    # tokens が str なら TypeError
    def test_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_repeat_ratio_text("aab")

    # 要素に int が混じれば TypeError
    def test_non_str_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_repeat_ratio_text(["a", 1])

    # 要素に None が混じれば TypeError
    def test_none_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_repeat_ratio_text(["a", None])

    # tokens が None なら TypeError
    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_repeat_ratio_text(None)

    # 空の list は ValueError
    def test_empty_list_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_repeat_ratio_text([])

    # 要素が bytes なら TypeError
    def test_bytes_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_repeat_ratio_text([b"a"])

    # tokens が dict なら TypeError
    def test_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_repeat_ratio_text({"a": 1})


if __name__ == "__main__":
    unittest.main()
