# wire_layer_name_check の試験（unittest）。正常系（規則に合う層名・合わない層名）、境界（空文字・先頭が数字・大文字・空白）、必須キー欠落、型違い（bool・None・整数）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_layer_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["規則に合う層名で ok が True と空の problems になることを確かめる","規則に合わない層名で ok が False と一件の problems になることを確かめる","空文字・先頭が数字・大文字・空白を含む名前が不正になることを確かめる","name が無い時に ValueError になることを確かめる","name が str でない時（bool・None・整数）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_layer_name_check as wire


class TestWireLayerNameCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 規則に合う層名は ok が True で problems が空になる
    def test_run_accepts_valid_name(self):
        result = wire.run({"name": "layer.attn_0"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 英小文字だけの層名も合格する
    def test_run_accepts_lowercase_only(self):
        result = wire.run({"name": "embed"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 規則に合わない層名は ok が False で問題が一件になる
    def test_run_rejects_invalid_name_with_one_problem(self):
        result = wire.run({"name": "Layer"})
        self.assertEqual(result, {"ok": False, "problems": ["層名が不正"]})

    # 境界: 空文字は不正とする
    def test_run_rejects_empty_name(self):
        result = wire.run({"name": ""})
        self.assertFalse(result["ok"])

    # 境界: 先頭が数字の層名は不正とする
    def test_run_rejects_leading_digit(self):
        result = wire.run({"name": "1layer"})
        self.assertFalse(result["ok"])

    # 範囲外: 空白を含む層名は不正とする
    def test_run_rejects_whitespace(self):
        result = wire.run({"name": "layer name"})
        self.assertFalse(result["ok"])

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "layer"})

    # 型が違う時（name が str でない）は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (True, None, 3, ["layer"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["layer"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: True):
            out = wire.run({"name": "layer"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "Layer"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_layer_name_check_op")


if __name__ == "__main__":
    unittest.main()
