# wire_seq_len_check の試験（unittest）。正常系（2のべき乗・非2のべき乗）、境界（1・1048576・0・1048577）、必須キー欠落、型違い（文字列・float・bool）、params の型違い（list・None・省略）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_seq_len_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["2のべき乗の系列長が ok True で note 無しになることを確かめる","2のべき乗でない系列長が note 付きで ok True になることを確かめる","範囲の境界（0・1・1048576・1048577）が正しく判定されることを確かめる","必須キー（seq_len）が無い時に ValueError になることを確かめる","型が違う時（文字列・float・bool）に ValueError になることを確かめる","params が list・None・省略の時の扱いを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_seq_len_check as wire


class TestWireSeqLenCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 2のべき乗の系列長は ok True で problems は空、note は付かない
    def test_run_power_of_two_is_ok_without_note(self):
        result = wire.run({"seq_len": 8})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 2のべき乗でない系列長は ok True のまま note が付く
    def test_run_non_power_of_two_adds_note(self):
        result = wire.run({"seq_len": 6})
        self.assertEqual(
            result,
            {
                "ok": True,
                "problems": [],
                "note": "系列長 6 は 2 のべき乗ではありません",
            },
        )

    # 境界: 下限 1 は範囲内で 2 の 0 乗なので note 無しの ok True
    def test_run_lower_bound_one_is_ok_without_note(self):
        result = wire.run({"seq_len": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 上限 1048576 は範囲内で 2 のべき乗なので note 無しの ok True
    def test_run_upper_bound_is_ok_without_note(self):
        result = wire.run({"seq_len": 1048576})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 0 は下限未満なので ok False で問題が一件入る（ValueError にはしない）
    def test_run_below_lower_bound_reports_problem(self):
        result = wire.run({"seq_len": 0})
        self.assertFalse(result["ok"])
        self.assertEqual(
            result["problems"],
            ["系列長 0 は 1 以上である必要があります"],
        )

    # 範囲外: 上限を超える値は ok False で問題が入る
    def test_run_above_upper_bound_reports_problem(self):
        result = wire.run({"seq_len": 1048577})
        self.assertFalse(result["ok"])
        self.assertEqual(
            result["problems"],
            ["系列長 1048577 は 1048576 以下である必要があります"],
        )

    # 範囲外: 負の値も下限未満として問題が入り、note は付かない
    def test_run_negative_value_has_no_note(self):
        result = wire.run({"seq_len": -4})
        self.assertFalse(result["ok"])
        self.assertNotIn("note", result)

    # 必須キー（seq_len）が無い時は ValueError にする
    def test_run_missing_seq_len_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": 8})

    # 省略: params を省略すると空の dict とみなされ、seq_len が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（文字列・float・bool）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("8", 8.0, None, True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"seq_len": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"seq_len": 8}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda seq_len: True):
            out = wire.run({"seq_len": 8})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"seq_len": 6}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_seq_len_check_op")


if __name__ == "__main__":
    unittest.main()
