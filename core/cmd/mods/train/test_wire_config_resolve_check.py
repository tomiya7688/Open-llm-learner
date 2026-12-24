# 設定の解決の配信層（wire_config_resolve_check）の試験（N311）。変わった項目の一覧、指定無しの既定値、未知のキー、型の誤りを確かめる。
# {"責務":{"module":"run が解決後の設定と変わった項目を返すこと、指定無し・未知のキー・型違いの扱いを確かめる"}}
import unittest

import wire_config_resolve_check as wire


class WireConfigResolveCheckTest(unittest.TestCase):
    # {"責務":{"setUp":"試験用の既定値を作る"}}
    def setUp(self):
        self.defaults = {"layers": 4, "hidden_size": 256, "max_length": 256}

    # {"責務":{"test_op_name_is_constant":"OP_NAME が想定の固定の名前である"}}
    def test_op_name_is_constant(self):
        self.assertEqual(wire.OP_NAME, "utility_config_resolve_op")

    # {"責務":{"test_changed_keys_listed":"利用者の指定で値が変わった項目だけが changed_keys に並ぶ"}}
    def test_changed_keys_listed(self):
        got = wire.run({"defaults": self.defaults, "override": {"layers": 6, "hidden_size": 512}})
        self.assertEqual(got["resolved"], {"layers": 6, "hidden_size": 512, "max_length": 256})
        self.assertEqual(got["changed_keys"], ["layers", "hidden_size"])

    # {"責務":{"test_no_override_returns_defaults":"override が None なら resolved は既定値と同じで、changed_keys は空"}}
    def test_no_override_returns_defaults(self):
        got = wire.run({"defaults": self.defaults, "override": None})
        self.assertEqual(got["resolved"], self.defaults)
        self.assertEqual(got["changed_keys"], [])

    # {"責務":{"test_missing_override_key_is_treated_as_none":"override のキーが無い場合も指定無しとして扱う"}}
    def test_missing_override_key_is_treated_as_none(self):
        got = wire.run({"defaults": self.defaults})
        self.assertEqual(got["changed_keys"], [])

    # {"責務":{"test_same_value_is_not_changed":"指定の値が既定値と同じなら changed_keys に入らない"}}
    def test_same_value_is_not_changed(self):
        got = wire.run({"defaults": self.defaults, "override": {"layers": 4, "max_length": 128}})
        self.assertEqual(got["changed_keys"], ["max_length"])

    # {"責務":{"test_none_value_is_not_changed":"値が None の指定は無視され、changed_keys に入らない"}}
    def test_none_value_is_not_changed(self):
        got = wire.run({"defaults": self.defaults, "override": {"layers": None}})
        self.assertEqual(got["resolved"]["layers"], 4)
        self.assertEqual(got["changed_keys"], [])

    # {"責務":{"test_unknown_key_raises_value_error":"既定値に無いキーは ValueError になり、キー名が含まれる"}}
    def test_unknown_key_raises_value_error(self):
        with self.assertRaises(ValueError) as cm:
            wire.run({"defaults": self.defaults, "override": {"bogus": 1}})
        self.assertIn("bogus", str(cm.exception))

    # {"責務":{"test_params_not_dict_raises_type_error":"params が dict でなければ TypeError になる"}}
    def test_params_not_dict_raises_type_error(self):
        with self.assertRaises(TypeError) as cm:
            wire.run(["defaults"])
        self.assertIn("dict", str(cm.exception))

    # {"責務":{"test_defaults_not_dict_raises_type_error":"defaults が dict でなければ TypeError になる"}}
    def test_defaults_not_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run({"defaults": [1, 2], "override": None})

    # {"責務":{"test_override_wrong_type_raises_type_error":"override が None・dict 以外なら TypeError になる"}}
    def test_override_wrong_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run({"defaults": self.defaults, "override": "layers=6"})

    # {"責務":{"test_inputs_are_not_mutated":"呼び出し後も defaults と override の dict は変わらない"}}
    def test_inputs_are_not_mutated(self):
        override = {"layers": 8}
        before_defaults = dict(self.defaults)
        wire.run({"defaults": self.defaults, "override": override})
        self.assertEqual(self.defaults, before_defaults)
        self.assertEqual(override, {"layers": 8})


if __name__ == "__main__":
    unittest.main()
