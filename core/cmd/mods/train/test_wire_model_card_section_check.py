# wire_model_card_section_check の試験（unittest）。正常系（必須の節が全部ある）、範囲外（足りない節の並び順・全部足りない）、空の一覧、必須キー欠落、型違い（list でない・要素が str でない）、params の型違い（省略・list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_model_card_section_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["必須の節が全部ある時に ok が True で problems が空になることを確かめる","足りない節が一つの時に一件の problems になることを確かめる","足りない節が複数の時に sorted の順で並ぶことを確かめる","空の一覧の時に必須の節が全部 problems になることを確かめる","sections が無い時に ValueError になることを確かめる","sections が list でない時（str・tuple・None・int）に ValueError になることを確かめる","要素が str でない時に ValueError になることを確かめる","params が省略・list・None の時の扱いを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_model_card_section_check as wire

# 必須の節の全部を含む一覧（問題なしの入力）
ALL_REQUIRED = ["用途", "学習データ", "制限", "評価"]


class TestWireModelCardSectionCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 必須の節が全部あれば ok が True で problems は空の一覧になる
    def test_run_ok_when_all_required_sections_present(self):
        result = wire.run({"sections": ALL_REQUIRED})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 必須の節に加えて別の節があっても、必須が揃っていれば ok になる
    def test_run_ok_with_extra_sections(self):
        result = wire.run({"sections": ALL_REQUIRED + ["参考文献"]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 必須の節が一つ足りない時は、その名前だけが problems に入る
    def test_run_reports_single_missing_section(self):
        result = wire.run({"sections": ["用途", "学習データ", "制限"]})
        self.assertEqual(result, {"ok": False, "problems": ["評価"]})

    # 範囲外: 足りない節が複数の時は sorted の順（コードポイント順）で並ぶ
    def test_run_sorts_multiple_missing_sections(self):
        result = wire.run({"sections": ["評価"]})
        self.assertEqual(result, {"ok": False, "problems": ["制限", "学習データ", "用途"]})

    # 境界: 空の一覧の時は必須の節が全部 problems になる
    def test_run_empty_list_reports_all_required(self):
        result = wire.run({"sections": []})
        self.assertEqual(result["ok"], False)
        self.assertEqual(result["problems"], sorted(ALL_REQUIRED))

    # 境界: 同じ節が重複していても、判定は存在の有無だけで決まる
    def test_run_duplicate_sections_do_not_change_result(self):
        result = wire.run({"sections": ALL_REQUIRED + ALL_REQUIRED})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、sections が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（sections）が無い時は ValueError にする
    def test_run_missing_sections_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": ALL_REQUIRED})

    # 型が違う時（sections が list でない）は ValueError にする
    def test_run_non_list_sections_raises_value_error(self):
        for bad in ("用途", ("用途", "学習データ"), None, 1, True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"sections": bad})

    # 型が違う時（要素が str でない）は ValueError にする
    def test_run_non_str_element_raises_value_error(self):
        for bad in (1, None, ["用途"], 1.5):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"sections": ["用途", bad]})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"sections": ALL_REQUIRED}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda sections: ["包む"]):
            out = wire.run({"sections": ALL_REQUIRED})
        self.assertEqual(out, {"result": ["包む"]})

    # run は params を変更しない（入れ子の list も含めて元と同じ）
    def test_run_does_not_modify_params(self):
        params = {"sections": ["用途", "評価"]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_model_card_section_check_op")


if __name__ == "__main__":
    unittest.main()
