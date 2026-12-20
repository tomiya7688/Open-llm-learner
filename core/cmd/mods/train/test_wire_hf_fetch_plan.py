"""wire_hf_fetch_plan.run の試験。通信は行わず、辞書の検査と戻り値だけを確かめる。"""

import copy
import unittest

from wire_hf_fetch_plan import OP_NAME, run


# 試験用の正しい入力を作る（呼ぶたびに新しい dict を返す）。
def _valid_params():
    return {
        "repo": "owner/name",
        "filename": "model.safetensors",
        "dest_dir": "/tmp/dest",
        "revision": "v1.0",
        "token": "hf_SECRET_TEST_TOKEN",
    }


class WireHfFetchPlanTest(unittest.TestCase):

    # 正常系: 全ての値が計画に入り、token は含まれない
    def test_normal_plan(self):
        result = run(_valid_params())
        self.assertEqual(
            result,
            {
                "plan": {
                    "repo": "owner/name",
                    "filename": "model.safetensors",
                    "dest_dir": "/tmp/dest",
                    "revision": "v1.0",
                }
            },
        )
        self.assertEqual(OP_NAME, "utility_hf_fetch_plan_op")

    # revision が無ければ main になる
    def test_revision_defaults_to_main(self):
        params = _valid_params()
        del params["revision"]
        self.assertEqual(run(params)["plan"]["revision"], "main")

    # dict でない入力は TypeError
    def test_non_dict_raises_type_error(self):
        for bad in (None, "owner/name", ["owner/name"], 123):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    run(bad)

    # 必須キーが欠けていれば ValueError
    def test_missing_key_raises_value_error(self):
        for key in ("repo", "filename", "dest_dir"):
            with self.subTest(key=key):
                params = _valid_params()
                del params[key]
                with self.assertRaises(ValueError):
                    run(params)

    # 必須キーが空文字（空白だけを含む場合も含む）なら ValueError
    def test_empty_string_raises_value_error(self):
        for key in ("repo", "filename", "dest_dir"):
            for empty in ("", "   "):
                with self.subTest(key=key, value=empty):
                    params = _valid_params()
                    params[key] = empty
                    with self.assertRaises(ValueError):
                        run(params)

    # 必須キーが文字列でなければ TypeError
    def test_non_string_value_raises_type_error(self):
        params = _valid_params()
        params["repo"] = 42
        with self.assertRaises(TypeError):
            run(params)

    # token は戻り値のどこにも現れない
    def test_token_not_in_result(self):
        result = run(_valid_params())
        self.assertNotIn("token", result["plan"])
        self.assertNotIn("hf_SECRET_TEST_TOKEN", repr(result))

    # 入力の dict は変更されない
    def test_params_not_mutated(self):
        params = _valid_params()
        snapshot = copy.deepcopy(params)
        run(params)
        self.assertEqual(params, snapshot)


if __name__ == "__main__":
    unittest.main()
