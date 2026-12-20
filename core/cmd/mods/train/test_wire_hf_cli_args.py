# wire_hf_cli_args.run（hf_cli_args.parse_args の dict 呼び出し層）の試験。
import copy
import unittest

import wire_hf_cli_args as wire

_SECRET = "hf_TESTSECRET_value_12345"


# {"責務":{"WireHfCliArgsTest":"正常系、型の拒否、キー欠落の拒否、params が変わらないことを確かめる"}}
class WireHfCliArgsTest(unittest.TestCase):
    # {"責務":{"test_returns_args_for_valid_input":"repo を与えた時に args が返り、既定値とトークンの有無が入ることを確かめる"},
    #  "処理":["repo と HF_TOKEN を与えて run を呼ぶ","args に repo・既定の revision と out_dir・token_set が入るか確かめる","トークンの値が結果に無いか確かめる"],
    #  "引数":"なし",
    #  "戻り値":"なし（assert で確かめる）",
    #  "副作用":"なし",
    #  "エラー":"想定と違えば AssertionError"}
    def test_returns_args_for_valid_input(self):
        params = {"argv": ["--repo", "org/model"], "environ": {"HF_TOKEN": _SECRET}}
        result = wire.run(params)
        self.assertEqual(
            result,
            {"args": {"repo": "org/model", "revision": "main", "out_dir": "hf_out", "token_set": True}},
        )
        # トークンの値は戻り値に含まれてはならない
        self.assertNotIn(_SECRET, repr(result))

    # {"責務":{"test_rejects_non_dict_params":"dict でない入力で TypeError になることを確かめる"},
    #  "処理":["list・str・None を順に run に渡す","すべて TypeError になるか確かめる"],
    #  "引数":"なし",
    #  "戻り値":"なし（assert で確かめる）",
    #  "副作用":"なし",
    #  "エラー":"想定と違えば AssertionError"}
    def test_rejects_non_dict_params(self):
        for bad in (["--repo", "org/model"], "org/model", None):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(TypeError):
                    wire.run(bad)

    # {"責務":{"test_rejects_missing_keys":"argv または environ が無い時に ValueError になることを確かめる"},
    #  "処理":["argv だけ・environ だけの params を作る","どちらも ValueError になるか確かめる"],
    #  "引数":"なし",
    #  "戻り値":"なし（assert で確かめる）",
    #  "副作用":"なし",
    #  "エラー":"想定と違えば AssertionError"}
    def test_rejects_missing_keys(self):
        with self.assertRaises(ValueError):
            wire.run({"argv": ["--repo", "org/model"]})
        with self.assertRaises(ValueError):
            wire.run({"environ": {}})

    # {"責務":{"test_params_not_modified":"run の前後で params が変わらないことを確かめる"},
    #  "処理":["params を深いコピーで保存する","run を呼ぶ（成功と失敗の両方）","params が元のコピーと等しいか確かめる"],
    #  "引数":"なし",
    #  "戻り値":"なし（assert で確かめる）",
    #  "副作用":"なし",
    #  "エラー":"想定と違えば AssertionError"}
    def test_params_not_modified(self):
        params = {"argv": ["--repo", "org/model", "--out-dir=out"], "environ": {"HF_TOKEN": _SECRET}}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)
        # 失敗した時も変わらないこと
        bad = {"argv": ["--bogus"], "environ": {}}
        bad_before = copy.deepcopy(bad)
        with self.assertRaises(ValueError):
            wire.run(bad)
        self.assertEqual(bad, bad_before)

    # {"責務":{"test_op_name_defined":"OP_NAME が仕様どおりの値であることを確かめる"},
    #  "処理":["OP_NAME を比べる"],
    #  "引数":"なし",
    #  "戻り値":"なし（assert で確かめる）",
    #  "副作用":"なし",
    #  "エラー":"想定と違えば AssertionError"}
    def test_op_name_defined(self):
        self.assertEqual(wire.OP_NAME, "utility_hf_cli_args_op")


if __name__ == "__main__":
    unittest.main()
