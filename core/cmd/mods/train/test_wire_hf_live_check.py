
# wire_hf_live_check.run の試験（標準ライブラリの unittest のみ使う）。通信は行わない。

import copy
import unittest

from wire_hf_live_check import OP_NAME, run


# {"責務":{"WireHfLiveCheckTest":"run の正常系・異常系・秘匿性・非変更性を確かめる試験クラス"},
#  "処理":["正常系の戻り値を確かめる","型と値の異常を確かめる","token が結果に出ないことを確かめる","params が変わらないことを確かめる"],
#  "引数":{},
#  "戻り値":"なし（unittest が結果を集計する）",
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{}}
class WireHfLiveCheckTest(unittest.TestCase):

    # {"責務":{"test_op_name":"演算名が定数どおりであることを確かめる"},
    #  "処理":["OP_NAME が期待値と一致するか比べる"],
    #  "引数":{},"戻り値":"なし","副作用":{"ファイル":"なし","ネットワーク":"なし"},"エラー":{}}
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_hf_live_check_op")

    # {"責務":{"test_normal_default_revision":"repo だけの正常入力で revision が main になることを確かめる"},
    #  "処理":["repo だけを渡して run を呼ぶ","戻り値が期待の dict と一致するか比べる"],
    #  "引数":{},"戻り値":"なし","副作用":{"ファイル":"なし","ネットワーク":"なし"},"エラー":{}}
    def test_normal_default_revision(self):
        result = run({"repo": "gpt2"})
        self.assertEqual(result, {"check": {"repo": "gpt2", "revision": "main"}})

    # {"責務":{"test_normal_explicit_revision":"revision を指定した正常入力がそのまま返ることを確かめる"},
    #  "処理":["repo と revision を渡して run を呼ぶ","指定した revision が返ることを確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{"ファイル":"なし","ネットワーク":"なし"},"エラー":{}}
    def test_normal_explicit_revision(self):
        result = run({"repo": "gpt2", "revision": "abc123"})
        self.assertEqual(result, {"check": {"repo": "gpt2", "revision": "abc123"}})

    # {"責務":{"test_non_dict_raises_type_error":"dict でない入力で TypeError になることを確かめる"},
    #  "処理":["文字列・None・list を順に渡す","それぞれ TypeError になるか確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{"ファイル":"なし","ネットワーク":"なし"},"エラー":{}}
    def test_non_dict_raises_type_error(self):
        for bad in ("gpt2", None, ["gpt2"]):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    run(bad)

    # {"責務":{"test_missing_repo_raises_value_error":"repo が無い入力で ValueError になることを確かめる"},
    #  "処理":["repo を持たない dict を渡す","ValueError になるか確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{"ファイル":"なし","ネットワーク":"なし"},"エラー":{}}
    def test_missing_repo_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"revision": "main"})

    # {"責務":{"test_empty_repo_raises_value_error":"repo が空文字・空白だけの入力で ValueError になることを確かめる"},
    #  "処理":["空文字と空白だけの repo を順に渡す","それぞれ ValueError になるか確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{"ファイル":"なし","ネットワーク":"なし"},"エラー":{}}
    def test_empty_repo_raises_value_error(self):
        for bad in ("", "   "):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    run({"repo": bad})

    # {"責務":{"test_token_not_in_result":"token を渡しても戻り値に token の値が含まれないことを確かめる"},
    #  "処理":["token 付きの入力で run を呼ぶ","戻り値の dict に token のキーと値が無いか確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{"ファイル":"なし","ネットワーク":"なし"},"エラー":{}}
    def test_token_not_in_result(self):
        secret = "hf_test_secret_value"
        result = run({"repo": "gpt2", "token": secret})
        self.assertNotIn("token", result["check"])
        self.assertNotIn(secret, repr(result))

    # {"責務":{"test_params_not_changed":"run が入力の dict を変更しないことを確かめる"},
    #  "処理":["入力の深いコピーを作る","run を呼ぶ","入力が元のコピーと同じか比べる"],
    #  "引数":{},"戻り値":"なし","副作用":{"ファイル":"なし","ネットワーク":"なし"},"エラー":{}}
    def test_params_not_changed(self):
        params = {"repo": "gpt2", "revision": "main", "token": "t"}
        before = copy.deepcopy(params)
        run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
