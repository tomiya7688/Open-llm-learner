# wire_hub_repo_check の試験（unittest）。正常系（形が正しい・形が不正）、改行を含む名前、必須キー欠落、型違い（非 str・bool）、params の型違い（list・None）、省略時、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_hub_repo_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正しい形の名前で ok が True になることを確かめる","形が不正な名前で ok が False と問題の一件になることを確かめる","末尾の改行を含む名前が不正になることを確かめる","必須キー（name）が無い時に ValueError になることを確かめる","型が違う時（非 str・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると name が無いので ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_hub_repo_check as wire


class TestWireHubRepoCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: owner/name の形なら ok が True で problems が空の dict を返す
    def test_run_valid_name_returns_ok(self):
        result = wire.run({"name": "owner/model-name"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 英数字・「-」「_」「.」を含む名前も正しい形として通す
    def test_run_accepts_allowed_characters(self):
        result = wire.run({"name": "Org1/my_model.v2-x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: スラッシュが無い名前は不正として問題を一件返す
    def test_run_name_without_slash_is_invalid(self):
        result = wire.run({"name": "ownermodel"})
        self.assertEqual(result, {"ok": False, "problems": ["リポジトリ名の形式が不正"]})

    # 範囲外: 空文字は不正として問題を一件返す
    def test_run_empty_name_is_invalid(self):
        result = wire.run({"name": ""})
        self.assertEqual(result["ok"], False)
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 末尾に改行を含む名前は全文一致で不正になる
    def test_run_trailing_newline_is_invalid(self):
        result = wire.run({"name": "owner/model\n"})
        self.assertEqual(result["ok"], False)

    # 範囲外: 空白や記号を含む名前は不正になる
    def test_run_name_with_space_is_invalid(self):
        result = wire.run({"name": "owner/model name"})
        self.assertEqual(result["ok"], False)

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "owner/model"})

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（str でない）は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (1, 1.5, None, ["owner/model"], {"a": "b"}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # 型が違う時（bool）は str の型違いとして ValueError にする
    def test_run_bool_name_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["owner/model"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: True):
            out = wire.run({"name": "owner/model"})
        self.assertEqual(out, {"result": True})

    # 戻り値が dict の時は包まずにそのまま返す
    def test_run_returns_dict_result_as_is(self):
        with mock.patch.object(wire, "_TARGET", lambda name: {"ok": True, "problems": [], "x": 1}):
            out = wire.run({"name": "owner/model"})
        self.assertEqual(out, {"ok": True, "problems": [], "x": 1})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "owner/model name"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_hub_repo_check_op")


if __name__ == "__main__":
    unittest.main()
