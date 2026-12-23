# wire_import_limit_check の試験（unittest）。正常系（上限以下・上限ちょうど・上限超過）、省略と params の型違い、必須キー欠落、bool と文字列などの型違い、neo 側の範囲外（負の件数・上限 0）、非 dict の結果の包み、int を float 枠に受け入れること、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_import_limit_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["件数が上限以下なら ok が True で problems が空になることを確かめる","件数が上限を超えると ok が False で「取り込み上限超過」が入ることを確かめる","件数と上限が等しい時は ok になることを確かめる","params を省略した時と None・list の時の扱いを確かめる","必須キー（count・limit）が無い時に ValueError になることを確かめる","bool と文字列など型が違う時に ValueError になることを確かめる","件数の負・上限 0 の時に neo 側の ValueError になることを確かめる","戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","int を float 枠に受け入れることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_import_limit_check as wire


class TestWireImportLimitCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 件数が上限以下なら ok が True で problems が空になる
    def test_run_ok_when_under_limit(self):
        result = wire.run({"count": 3, "limit": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 件数と上限がちょうど等しい時は ok になる
    def test_run_ok_when_equal_to_limit(self):
        result = wire.run({"count": 5, "limit": 5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 件数が上限を超えると ok が False になり「取り込み上限超過」が入る
    def test_run_reports_over_limit(self):
        result = wire.run({"count": 6, "limit": 5})
        self.assertEqual(result, {"ok": False, "problems": ["取り込み上限超過"]})

    # 境界: 件数 0 は上限以下なので ok になる
    def test_run_zero_count_is_ok(self):
        result = wire.run({"count": 0, "limit": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、count が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([3, 5])

    # 必須キー（count）が無い時は ValueError にする
    def test_run_missing_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 5})

    # 必須キー（limit）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": 3})

    # 型違い: bool は int の枠として受け付けず ValueError にする（count と limit の両方）
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": True, "limit": 5})
        with self.assertRaises(ValueError):
            wire.run({"count": 3, "limit": False})

    # 型違い: 文字列や小数の値は int の枠に合わないので ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("3", 1.5, None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad, "limit": 5})
                with self.assertRaises(ValueError):
                    wire.run({"count": 3, "limit": bad})

    # 範囲外: 件数が負なら neo 側の ValueError がそのまま出る
    def test_run_negative_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": -1, "limit": 5})

    # 範囲外: 上限が 0 なら neo 側の ValueError がそのまま出る
    def test_run_limit_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"count": 0, "limit": 0})

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda count, limit: True):
            out = wire.run({"count": 1, "limit": 2})
        self.assertEqual(out, {"result": True})

    # 境界: 型ヒントが float の枠には int を受け入れる（neo 側に float 枠が無いので差し替えて確かめる）
    def test_run_accepts_int_for_float_slot(self):
        def fake(ratio: float) -> dict:
            return {"ok": True, "problems": [], "ratio": ratio}

        with mock.patch.object(wire, "_TARGET", fake):
            out = wire.run({"ratio": 2})
        self.assertEqual(out, {"ok": True, "problems": [], "ratio": 2})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"count": 6, "limit": 5}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_import_limit_check_op")


if __name__ == "__main__":
    unittest.main()
