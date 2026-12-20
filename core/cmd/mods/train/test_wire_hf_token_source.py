"""wire_hf_token_source.run の単体試験。

env モードの正常系、redact モードの正常系、入力の形の不正（TypeError / ValueError）、
params を書き換えないことを確かめる。
"""

import copy
import unittest

from wire_hf_token_source import OP_NAME, run


class WireHfTokenSourceTest(unittest.TestCase):
    # 配線の識別名が仕様どおりであることを確かめる。
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_hf_token_source_op")

    # env モードで HF_TOKEN を取り出し、前後の空白を除いて返すことを確かめる。
    def test_env_mode_returns_token(self):
        result = run({"mode": "env", "environ": {"HF_TOKEN": "  hf_abc  "}})
        self.assertEqual(result, {"token_source": "hf_abc"})

    # env モードで HF_TOKEN が無い時は None を返すことを確かめる。
    def test_env_mode_missing_token_is_none(self):
        result = run({"mode": "env", "environ": {}})
        self.assertEqual(result, {"token_source": None})

    # redact モードでトークンの全出現が伏せ字になることを確かめる。
    def test_redact_mode_masks_all_occurrences(self):
        result = run({"mode": "redact", "text": "a hf_abc b hf_abc", "token": "hf_abc"})
        self.assertEqual(result, {"redacted": "a *** b ***"})
        self.assertNotIn("hf_abc", result["redacted"])

    # dict でない入力では TypeError になることを確かめる。
    def test_non_dict_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run(["mode", "env"])
        with self.assertRaises(TypeError):
            run(None)

    # mode が不明なら ValueError になることを確かめる。
    def test_unknown_mode_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"mode": "delete", "environ": {}})
        with self.assertRaises(ValueError):
            run({"text": "x"})

    # 必要なキーが欠けていると ValueError になることを確かめる。
    def test_missing_keys_raise_value_error(self):
        with self.assertRaises(ValueError):
            run({"mode": "env"})
        with self.assertRaises(ValueError):
            run({"mode": "redact", "text": "x"})
        with self.assertRaises(ValueError):
            run({"mode": "redact", "token": "x"})

    # 呼び出し後も params の内容が変わらないことを確かめる。
    def test_params_are_not_modified(self):
        params = {"mode": "redact", "text": "hf_abc", "token": "hf_abc"}
        before = copy.deepcopy(params)
        run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
