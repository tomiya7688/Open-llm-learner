# language_pack_merge の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"パックの統合、衝突の列挙、不正な入力の拒否を試験する"}}
import unittest

from language_pack_merge import language_pack_merge


class LanguagePackMergeTest(unittest.TestCase):
    # {"責務":{"LanguagePackMergeTest":"language_pack_merge の正常・壊れた・空の入力を試験する"}}

    # 正常な例: 重ならないキーは全て統合され、衝突は無い
    def test_disjoint_packs_merge_without_conflicts(self):
        result = language_pack_merge([{"a": 1}, {"b": 2}])
        self.assertEqual(result["merged"], {"a": 1, "b": 2})
        self.assertEqual(result["conflicts"], [])

    # 正常な例: 同じキーで値が違えば先の値を残し、衝突に記録する
    def test_conflict_keeps_first_value_and_records_it(self):
        result = language_pack_merge([{"greet": "こんにちは"}, {"greet": "Hello"}])
        self.assertEqual(result["merged"], {"greet": "こんにちは"})
        self.assertEqual(
            result["conflicts"],
            [{"key": "greet", "kept": "こんにちは", "dropped": "Hello"}],
        )

    # 正常な例: 同じ値の重複は衝突にしない
    def test_same_value_is_not_a_conflict(self):
        result = language_pack_merge([{"x": 1}, {"x": 1}])
        self.assertEqual(result["conflicts"], [])

    # 壊れた例: 列でない入力は TypeError
    def test_non_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            language_pack_merge("not a list")

    # 壊れた例: 要素が辞書でなければ TypeError
    def test_non_dict_pack_raises_type_error(self):
        with self.assertRaises(TypeError):
            language_pack_merge([{"a": 1}, ["b"]])

    # 空の入力: 空の列は ValueError
    def test_empty_list_raises_value_error(self):
        with self.assertRaises(ValueError):
            language_pack_merge([])


if __name__ == "__main__":
    unittest.main()
