# wire_license_id_check の試験（unittest）。正常系（対応 ID）、範囲外（未対応・表記違い・空文字）、型違い（str でない）、必須キー欠落、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_license_id_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["対応する ID（MIT・Apache-2.0・CC-BY-4.0）で ok が True になることを確かめる","未対応の ID で ok が False と問題文の一件になることを確かめる","大文字・小文字や空白の違いを別物として問題にすることを確かめる","空文字の ID で問題になることを確かめる","license_id が str でない時に ValueError になることを確かめる","必須キー（license_id）が無い時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_license_id_check as wire


class TestWireLicenseIdCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 対応 ID（MIT）なら ok が True で problems が空になる
    def test_run_accepts_mit(self):
        result = wire.run({"license_id": "MIT"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 対応 ID（Apache-2.0 と CC-BY-4.0）もそれぞれ ok が True になる
    def test_run_accepts_other_allowed_ids(self):
        for good in ("Apache-2.0", "CC-BY-4.0"):
            with self.subTest(good=good):
                result = wire.run({"license_id": good})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 未対応の ID は ok が False になり、問題文が一件になる
    def test_run_rejects_unknown_id_with_one_problem(self):
        result = wire.run({"license_id": "GPL-3.0"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 問題文には対応 ID の一覧が含まれる
    def test_run_problem_lists_allowed_ids(self):
        result = wire.run({"license_id": "GPL-3.0"})
        self.assertIn("MIT, Apache-2.0, CC-BY-4.0", result["problems"][0])

    # 範囲外: 表記の揺れ（小文字や別表記）は正規化せず、別物として問題にする
    def test_run_rejects_case_and_spelling_variants(self):
        for bad in ("mit", "Apache2.0", "cc-by-4.0"):
            with self.subTest(bad=bad):
                result = wire.run({"license_id": bad})
                self.assertFalse(result["ok"])

    # 範囲外: 前後に空白があるものも完全一致しないので問題にする
    def test_run_rejects_surrounding_whitespace(self):
        result = wire.run({"license_id": " MIT "})
        self.assertFalse(result["ok"])

    # 境界: 空文字の ID は未対応として問題にする（例外にはしない）
    def test_run_rejects_empty_string(self):
        result = wire.run({"license_id": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 型違い: license_id が str でない時は ValueError にする
    def test_run_non_str_license_id_raises_value_error(self):
        for bad in (1, None, ["MIT"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"license_id": bad})

    # 必須キー（license_id）が無い時は ValueError にする
    def test_run_missing_license_id_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "MIT"})

    # 省略: params を省略すると空の dict とみなされ、license_id が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["MIT"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda license_id: True):
            out = wire.run({"license_id": "MIT"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"license_id": "GPL-3.0"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_license_id_check_op")


if __name__ == "__main__":
    unittest.main()
