# 設定の解決（config_resolve.py）の試験（N201）。利用者の指定が既定値を上書きし、未知のキー・None・入力の変更を正しく扱うことを確かめる。
# {"責務":{"module":"上書き・None の無視・未知キーの拒否・入力の非変更・None 指定の扱い・ネストした値の独立を確かめる"}}
import unittest

from config_resolve import resolve_config


class ResolveConfigTest(unittest.TestCase):
    # {"責務":{"setUp":"試験用の既定値を作る"}}
    def setUp(self):
        self.defaults = {"layers": 4, "hidden_size": 256, "max_length": 256, "tags": ["a"]}

    # {"責務":{"test_user_values_replace_defaults":"利用者の値が既定値を置き換え、指定の無い項目は既定値のままになる"}}
    def test_user_values_replace_defaults(self):
        got = resolve_config(self.defaults, {"layers": 6})
        self.assertEqual(got["layers"], 6)
        self.assertEqual(got["hidden_size"], 256)

    # {"責務":{"test_none_user_override_returns_defaults":"user_override が None なら既定値の複製を返す"}}
    def test_none_user_override_returns_defaults(self):
        got = resolve_config(self.defaults, None)
        self.assertEqual(got, self.defaults)
        self.assertIsNot(got, self.defaults)

    # {"責務":{"test_unknown_key_is_rejected_and_listed":"既定値に無いキーは ValueError になり、そのキー名がメッセージに含まれる"}}
    def test_unknown_key_is_rejected_and_listed(self):
        with self.assertRaises(ValueError) as cm:
            resolve_config(self.defaults, {"layers": 2, "bogus": 1, "other": 3})
        self.assertIn("bogus", str(cm.exception))
        self.assertIn("other", str(cm.exception))

    # {"責務":{"test_none_values_are_ignored":"値が None の項目は既定値を消さず、既定値のまま残る"}}
    def test_none_values_are_ignored(self):
        got = resolve_config(self.defaults, {"layers": None, "hidden_size": 512})
        self.assertEqual(got["layers"], 4)
        self.assertEqual(got["hidden_size"], 512)

    # {"責務":{"test_inputs_are_not_mutated":"既定値と利用者の指定の dict は呼び出し後も変わらない"}}
    def test_inputs_are_not_mutated(self):
        override = {"layers": 8, "max_length": None}
        defaults_before = {"layers": 4, "hidden_size": 256, "max_length": 256, "tags": ["a"]}
        override_before = {"layers": 8, "max_length": None}
        resolve_config(self.defaults, override)
        self.assertEqual(self.defaults, defaults_before)
        self.assertEqual(override, override_before)

    # {"責務":{"test_result_does_not_share_nested_objects":"返り値を書き換えても既定値の入れ子の値は変わらない"}}
    def test_result_does_not_share_nested_objects(self):
        got = resolve_config(self.defaults, None)
        got["tags"].append("b")
        self.assertEqual(self.defaults["tags"], ["a"])

    # {"責務":{"test_override_value_is_copied":"利用者の入れ子の値を返り値に入れても、後の変更が指定側に伝わらない"}}
    def test_override_value_is_copied(self):
        override = {"tags": ["x"]}
        got = resolve_config(self.defaults, override)
        got["tags"].append("y")
        self.assertEqual(override["tags"], ["x"])

    # {"責務":{"test_empty_override_returns_copy_of_defaults":"空の dict の指定は既定値と同じ内容を返す"}}
    def test_empty_override_returns_copy_of_defaults(self):
        self.assertEqual(resolve_config(self.defaults, {}), self.defaults)


if __name__ == "__main__":
    unittest.main()
