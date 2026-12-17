# tah_defaults の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"既定値と上書きの合成、None の扱い、未知のキー、元の辞書を変えないことを試験する"}}
import unittest

from tah_defaults import merge_defaults


class MergeDefaultsTest(unittest.TestCase):
    # {"責務":{"MergeDefaultsTest":"merge_defaults の正常・境界・不正な入力を試験する"}}

    # 正常な例: 上書きした値が使われ、それ以外は既定値のまま
    def test_overrides_replace_defaults(self):
        defaults = {"steps": 100, "window": 64}
        merged = merge_defaults(defaults, {"steps": 200})
        self.assertEqual(merged, {"steps": 200, "window": 64})

    # 境界の例: 上書きの値が None なら既定値を使い、元の辞書は変えない
    def test_none_override_keeps_default_and_does_not_mutate(self):
        defaults = {"steps": 100}
        overrides = {"steps": None}
        merged = merge_defaults(defaults, overrides)
        self.assertEqual(merged["steps"], 100)
        self.assertEqual(defaults, {"steps": 100})
        self.assertEqual(overrides, {"steps": None})

    # 境界の例: 上書きが空の辞書なら、既定値と同じ内容の新しい辞書を返す
    def test_empty_overrides_returns_copy(self):
        defaults = {"a": [1, 2]}
        merged = merge_defaults(defaults, {})
        self.assertEqual(merged, defaults)
        self.assertIsNot(merged, defaults)
        merged["a"].append(3)
        self.assertEqual(defaults["a"], [1, 2])

    # 不正な例: 既定値に無いキーは ValueError（綴りの間違いを防ぐ）
    def test_unknown_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            merge_defaults({"steps": 100}, {"setps": 200})

    # 不正な例: 辞書でない引数は TypeError
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            merge_defaults(["steps"], {})
        with self.assertRaises(TypeError):
            merge_defaults({"steps": 1}, None)
