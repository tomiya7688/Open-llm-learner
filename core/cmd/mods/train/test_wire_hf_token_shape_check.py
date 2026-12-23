# wire_hf_token_shape_check の試験（unittest）。正常系（形が正しい）、範囲外（接頭辞違い・長さ不足・大文字・空文字）、境界（長さ 10 ちょうど）、必須キー欠落、型違い、params の型違い、非 dict の結果の包み、トークン値が結果や文言に出ないこと、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_hf_token_shape_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["形が正しいトークンで True が {\"result\": True} に包まれることを確かめる","接頭辞違い・大文字の接頭辞・空文字で False になることを確かめる","長さ 10 ちょうどは True、長さ 9 は False になることを確かめる","token が無い時に ValueError になることを確かめる","token の型が違う時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","トークンの値が結果や例外の文言に出ないことを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_hf_token_shape_check as wire

# 試験に使う、形の正しいダミーのトークン（実在する値ではない）
_DUMMY_OK = "hf_abcdefghij"


class TestWireHfTokenShapeCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 「hf_」で始まり長さが 10 以上なら {"result": True} を返す
    def test_run_returns_true_for_valid_shape(self):
        result = wire.run({"token": _DUMMY_OK})
        self.assertEqual(result, {"result": True})

    # 範囲外: 接頭辞が「hf_」でなければ {"result": False} を返す
    def test_run_wrong_prefix_returns_false(self):
        result = wire.run({"token": "xx_abcdefghij"})
        self.assertEqual(result, {"result": False})

    # 範囲外: 接頭辞は大文字小文字を区別するので、「HF_」は False にする
    def test_run_uppercase_prefix_returns_false(self):
        result = wire.run({"token": "HF_abcdefghij"})
        self.assertEqual(result, {"result": False})

    # 範囲外: 先頭に空白があると接頭辞が合わないので False にする
    def test_run_leading_space_returns_false(self):
        result = wire.run({"token": " " + _DUMMY_OK})
        self.assertEqual(result, {"result": False})

    # 境界: 長さがちょうど 10 なら True にする
    def test_run_length_exactly_ten_returns_true(self):
        result = wire.run({"token": "hf_" + "a" * 7})
        self.assertEqual(result, {"result": True})

    # 境界: 長さが 9 なら False にする
    def test_run_length_nine_returns_false(self):
        result = wire.run({"token": "hf_" + "a" * 6})
        self.assertEqual(result, {"result": False})

    # 範囲外: 空文字は False にする（例外にはしない）
    def test_run_empty_string_returns_false(self):
        result = wire.run({"token": ""})
        self.assertEqual(result, {"result": False})

    # 省略: params を省略すると空の dict とみなされ、token が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（token）が無い時は ValueError にする
    def test_run_missing_token_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": _DUMMY_OK})

    # 型が違う時（token が str でない）は ValueError にする
    def test_run_non_str_token_raises_value_error(self):
        for bad in (None, 12345, b"hf_abcdefghij", ["hf_abcdefghij"]):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(ValueError):
                    wire.run({"token": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([_DUMMY_OK])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda token: "ok"):
            out = wire.run({"token": _DUMMY_OK})
        self.assertEqual(out, {"result": "ok"})

    # 戻り値が既に dict なら、包まずにそのまま返す
    def test_run_returns_dict_result_as_is(self):
        with mock.patch.object(wire, "_TARGET", lambda token: {"valid": True}):
            out = wire.run({"token": _DUMMY_OK})
        self.assertEqual(out, {"valid": True})

    # トークンの値は結果にも例外の文言にも出ない（型違いの文言に値が入らないことを確かめる）
    def test_token_value_not_echoed(self):
        secret = "hf_SECRETVALUE12345"
        result = wire.run({"token": secret})
        self.assertNotIn(secret, repr(result))
        with self.assertRaises(ValueError) as ctx:
            wire.run({"token": 9876543210})
        self.assertNotIn("9876543210", str(ctx.exception))
        with self.assertRaises(ValueError) as ctx:
            wire.run({"other": secret})
        self.assertNotIn(secret, str(ctx.exception))

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"token": _DUMMY_OK}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_hf_token_shape_check_op")


if __name__ == "__main__":
    unittest.main()
