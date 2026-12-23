# wire_threads_check の試験（unittest）。省略・型違い（非 dict、必須キー欠落、bool・float・str）、範囲の境界（1・512 は有効、0・513 は問題あり）、注意文の境界（64 は無し、65 は有り）、範囲外での注意文の空、dict の結果の受け渡し、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_threads_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["params の省略で必須キー欠落の ValueError になることを確かめる","params が list・None・int の時に TypeError になることを確かめる","threads が無い・bool・float・str の時に ValueError になることを確かめる","有効な範囲の境界（1・512）が ok になることを確かめる","範囲外（0・513）が ok False と問題の一覧になることを確かめる","注意文の境界（64 は無し、65 は有り）を確かめる","dict の結果はそのまま返ることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import neo_threads_check as neo
import wire_threads_check as wire


class TestWireThreadsCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 省略: params を省略すると空の dict とみなされ、threads が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list・None・int の時は dict ではないので TypeError にする
    def test_run_non_dict_params_raises_type_error(self):
        for bad in ([{"threads": 1}], None, 5):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    wire.run(bad)

    # 必須キー（threads）が無い時は ValueError にする
    def test_run_missing_threads_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 1})

    # 型違い: bool は int として扱わず ValueError にする（True は 1 として通さない）
    def test_run_bool_threads_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"threads": bad})

    # 型違い: float・str・None は ValueError にする
    def test_run_wrong_type_threads_raises_value_error(self):
        for bad in (1.0, "8", None, [8]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"threads": bad})

    # 正常系: 範囲内で 10 の時は ok が True、注意文は空になる
    def test_run_valid_small_threads_is_ok(self):
        self.assertEqual(
            wire.run({"threads": 10}),
            {"ok": True, "problems": [], "note": ""},
        )

    # 境界: 有効な下限 1 と上限 512 は ok になる
    def test_run_valid_bounds_are_ok(self):
        for value in (neo.MIN_THREADS, neo.MAX_THREADS):
            with self.subTest(value=value):
                out = wire.run({"threads": value})
                self.assertTrue(out["ok"])
                self.assertEqual(out["problems"], [])

    # 範囲外: 0 と 513 は ok が False で問題が一件、注意文は空になる
    def test_run_out_of_range_lists_one_problem(self):
        for value in (0, 513):
            with self.subTest(value=value):
                out = wire.run({"threads": value})
                self.assertFalse(out["ok"])
                self.assertEqual(len(out["problems"]), 1)
                self.assertEqual(out["note"], "")

    # 注意文の境界: 64 は注意文が出ない
    def test_run_note_absent_at_threshold(self):
        out = wire.run({"threads": neo.NOTE_THRESHOLD})
        self.assertEqual(out["note"], "")

    # 注意文の境界: 65 は注意文が出る
    def test_run_note_present_above_threshold(self):
        out = wire.run({"threads": neo.NOTE_THRESHOLD + 1})
        self.assertTrue(out["ok"])
        self.assertEqual(out["note"], neo.NOTE_TEXT)

    # 余分なキーは無視され、threads だけで検査される
    def test_run_ignores_extra_keys(self):
        out = wire.run({"threads": 4, "extra": "x"})
        self.assertEqual(out, {"ok": True, "problems": [], "note": ""})

    # 戻り値が dict なら neo の結果をそのまま返す（包まない）
    def test_run_returns_dict_result_unwrapped(self):
        self.assertEqual(
            wire.run({"threads": 3}),
            neo.check_threads(3),
        )

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda threads: 5):
            out = wire.run({"threads": 1})
        self.assertEqual(out, {"result": 5})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"threads": 100}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_threads_check_op")


if __name__ == "__main__":
    unittest.main()
