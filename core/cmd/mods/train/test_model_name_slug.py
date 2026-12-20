"""model_name_slug.make_model_name_slug の単体試験。"""

import unittest

from model_name_slug import make_model_name_slug


class MakeModelNameSlugTest(unittest.TestCase):
    # 正常系: 英小文字・数字・_・- はそのまま残る。
    def test_keeps_safe_characters_unchanged(self):
        self.assertEqual(make_model_name_slug("model_v2-base"), "model_v2-base")

    # 正常系: 許可されない文字（空白・記号）は - になる。
    def test_replaces_unsafe_characters_with_dash(self):
        self.assertEqual(make_model_name_slug("my model:7b/chat"), "my-model-7b-chat")

    # 連続記号: 許可されない文字が連続しても - は 1 個にまとまる。
    def test_collapses_consecutive_unsafe_characters(self):
        self.assertEqual(make_model_name_slug("a   b!!!c"), "a-b-c")

    # 連続記号: 既存の - が連続していても 1 個にまとまる。
    def test_collapses_consecutive_dashes(self):
        self.assertEqual(make_model_name_slug("a--b---c"), "a-b-c")

    # 前後の記号: 先頭と末尾の記号・- は取り除かれる。
    def test_strips_leading_and_trailing_dashes(self):
        self.assertEqual(make_model_name_slug("  ##model-x!!  "), "model-x")

    # max_length: 上限で切られ、切った後に末尾へ残った - も取り除かれる。
    def test_truncates_to_max_length_and_strips_trailing_dash(self):
        self.assertEqual(make_model_name_slug("abcd efgh", max_length=5), "abcd")
        self.assertEqual(make_model_name_slug("abc-defgh", max_length=4), "abc")

    # max_length: 既定値は 64 で、それより長い名前は 64 文字に切られる。
    def test_default_max_length_is_64(self):
        result = make_model_name_slug("x" * 100)
        self.assertEqual(len(result), 64)
        self.assertEqual(result, "x" * 64)

    # エラー: 変換後に何も残らなければ ValueError になる。
    def test_raises_value_error_when_result_is_empty(self):
        with self.assertRaises(ValueError):
            make_model_name_slug("!!! ???")

    # エラー: max_length が 1 未満なら ValueError になる。
    def test_raises_value_error_when_max_length_below_one(self):
        with self.assertRaises(ValueError):
            make_model_name_slug("model", max_length=0)

    # エラー: name が str でなければ TypeError になる。
    def test_raises_type_error_when_name_is_not_str(self):
        with self.assertRaises(TypeError):
            make_model_name_slug(123)

    # エラー: max_length が int でなければ（bool を含む）TypeError になる。
    def test_raises_type_error_when_max_length_is_not_int(self):
        with self.assertRaises(TypeError):
            make_model_name_slug("model", max_length="10")
        with self.assertRaises(TypeError):
            make_model_name_slug("model", max_length=True)


if __name__ == "__main__":
    unittest.main()
