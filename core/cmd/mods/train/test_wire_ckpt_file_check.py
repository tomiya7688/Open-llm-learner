# wire_ckpt_file_check の試験（unittest）。正常系（.ckpt で終わる名前）、範囲外（拡張子違い・大文字・前後の空白・空文字）、必須キー欠落、型違い（int・None・list・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_ckpt_file_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["拡張子が .ckpt の名前で ok になることを確かめる","拡張子が違う時に ok が False になり problems に一件入ることを確かめる","大文字の .CKPT は別の拡張子として問題になることを確かめる","前後に空白がある名前は問題になることを確かめる","必須キー（name）が無い時（省略を含む）に ValueError になることを確かめる","型が違う時（int・None・list・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_ckpt_file_check as wire


class TestWireCkptFileCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 末尾が .ckpt の名前は ok になり、problems は空になる
    def test_run_returns_ok_for_ckpt_name(self):
        result = wire.run({"name": "step_000100.ckpt"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 途中にドットや階層を含む名前も ok になる
    def test_run_accepts_dotted_and_nested_names(self):
        self.assertEqual(wire.run({"name": "a.b.ckpt"}), {"ok": True, "problems": []})
        self.assertEqual(wire.run({"name": "run/2026/last.ckpt"}), {"ok": True, "problems": []})

    # 範囲外: 拡張子が .ckpt でない時は ok が False になり、問題が一件入る
    def test_run_reports_problem_for_other_extension(self):
        result = wire.run({"name": "model.pt"})
        self.assertEqual(result, {"ok": False, "problems": ["拡張子が .ckpt ではありません"]})

    # 範囲外: 拡張子だけが .ckpt に似た名前（末尾が違う）も問題になる
    def test_run_reports_problem_for_lookalike_suffix(self):
        for bad in ("model.ckpt.bak", "model.ckptx", "ckpt"):
            with self.subTest(name=bad):
                self.assertFalse(wire.run({"name": bad})["ok"])

    # 範囲外: 大文字の .CKPT は区別して問題になる
    def test_run_is_case_sensitive(self):
        result = wire.run({"name": "model.CKPT"})
        self.assertEqual(result, {"ok": False, "problems": ["拡張子が .ckpt ではありません"]})

    # 範囲外: 末尾に空白があると .ckpt で終わらないので問題になる
    def test_run_trailing_space_reports_problem(self):
        self.assertFalse(wire.run({"name": "model.ckpt "})["ok"])

    # 境界: 先頭の空白は末尾の判定に影響しないので ok になる（neo 側は末尾だけを見る）
    def test_run_leading_space_is_ok(self):
        self.assertEqual(wire.run({"name": " model.ckpt"}), {"ok": True, "problems": []})

    # 範囲外: 空文字は .ckpt で終わらないので問題になる
    def test_run_empty_name_reports_problem(self):
        result = wire.run({"name": ""})
        self.assertEqual(result, {"ok": False, "problems": ["拡張子が .ckpt ではありません"]})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"filename": "model.ckpt"})

    # 型が違う時（str でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (1, 1.5, None, ["model.ckpt"], b"model.ckpt"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # bool は str ではないので、型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"name": True})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["model.ckpt"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: True):
            result = wire.run({"name": "model.ckpt"})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "model.pt"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_ckpt_file_check_op")


if __name__ == "__main__":
    unittest.main()
