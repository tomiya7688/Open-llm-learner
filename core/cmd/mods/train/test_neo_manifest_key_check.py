import unittest

from neo_manifest_key_check import manifest_key_check


class ManifestKeyCheckTest(unittest.TestCase):
    # 正常系: 全て揃っている時と一部が無い時を確認する

    def test_all_keys_present_is_ok(self):
        self.assertEqual(manifest_key_check(["a", "b"], {"a": 1, "b": 2}), {"ok": True, "missing": []})

    def test_one_missing_key_is_reported(self):
        self.assertEqual(manifest_key_check(["a", "b"], {"a": 1}), {"ok": False, "missing": ["b"]})

    # 境界値: 空の必須キー、余分なキー、重複を確認する

    def test_empty_required_list_is_ok(self):
        self.assertEqual(manifest_key_check([], {}), {"ok": True, "missing": []})

    def test_extra_keys_are_ignored(self):
        self.assertEqual(manifest_key_check(["a"], {"a": 1, "z": 9}), {"ok": True, "missing": []})

    def test_missing_keys_are_sorted_and_unique(self):
        result = manifest_key_check(["c", "a", "a", "b"], {"b": 1})
        self.assertEqual(result, {"ok": False, "missing": ["a", "c"]})

    def test_value_content_is_not_checked(self):
        # キーが存在すれば値が None でも ok になる（検査はキーの有無だけ）
        self.assertEqual(manifest_key_check(["a"], {"a": None}), {"ok": True, "missing": []})

    # 型違い: マニフェストと必須キーの型違いを確認する

    def test_non_dict_manifest_raises_type_error(self):
        with self.assertRaises(TypeError):
            manifest_key_check(["a"], ["a"])

    def test_non_list_required_raises_type_error(self):
        with self.assertRaises(TypeError):
            manifest_key_check(("a",), {"a": 1})

    def test_non_str_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            manifest_key_check(["a", 1], {"a": 1})


if __name__ == "__main__":
    unittest.main()
