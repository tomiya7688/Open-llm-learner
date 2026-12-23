# wire_offload_check の試験（unittest）。正常系（上限以内・ちょうど上限・空の予定）、範囲外（超過）、必須キー欠落、型違い（plan が list でない・vram_limit_mb が int でない・bool）、params の型違い、neo 側の要素検査（name が空・vram_mb が負・要素が dict でない）、余分なキーの無視、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_offload_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["上限以内の時に ok が True と合計が返ることを確かめる","上限ちょうどは ok が True になることを確かめる","上限を超える時に ok が False と over_mb が返ることを確かめる","予定が空の時に合計 0 で ok が True になることを確かめる","必須キー（plan・vram_limit_mb）が無い時に ValueError になることを確かめる","型が違う時（plan が list でない、vram_limit_mb が int でない・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","neo 側の要素検査（name が空、vram_mb が負、要素が dict でない）が出ることを確かめる","余分なキーが無視されることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_offload_check as wire


class TestWireOffloadCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 合計が上限以内なら ok が True と合計を返す
    def test_run_within_limit_is_ok(self):
        result = wire.run({"plan": [{"name": "a", "vram_mb": 100}], "vram_limit_mb": 200})
        self.assertEqual(result, {"ok": True, "total_mb": 100})

    # 境界: 合計が上限ちょうどなら ok が True になる
    def test_run_exact_limit_is_ok(self):
        result = wire.run({"plan": [{"name": "a", "vram_mb": 200}], "vram_limit_mb": 200})
        self.assertEqual(result, {"ok": True, "total_mb": 200})

    # 範囲外: 合計が上限を超えると ok が False と over_mb を返す
    def test_run_over_limit_reports_over_mb(self):
        result = wire.run({"plan": [{"name": "a", "vram_mb": 300}], "vram_limit_mb": 200})
        self.assertEqual(result, {"ok": False, "total_mb": 300, "over_mb": 100})

    # 境界: 予定が空の時は合計 0 で ok が True になる
    def test_run_empty_plan_is_ok(self):
        result = wire.run({"plan": [], "vram_limit_mb": 1})
        self.assertEqual(result, {"ok": True, "total_mb": 0})

    # 正常系: 複数の要素の vram_mb を合計する
    def test_run_sums_multiple_items(self):
        plan = [{"name": "a", "vram_mb": 50}, {"name": "b", "vram_mb": 70}]
        result = wire.run({"plan": plan, "vram_limit_mb": 120})
        self.assertEqual(result, {"ok": True, "total_mb": 120})

    # 省略: params を省略すると空の dict とみなされ、plan が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（plan）が無い時は ValueError にする
    def test_run_missing_plan_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"vram_limit_mb": 10})

    # 必須キー（vram_limit_mb）が無い時は ValueError にする
    def test_run_missing_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"plan": []})

    # 型が違う時（plan が list でない）は ValueError にする
    def test_run_non_list_plan_raises_value_error(self):
        for bad in ("abc", 1.5, None, {"name": "a"}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"plan": bad, "vram_limit_mb": 10})

    # 型が違う時（vram_limit_mb が int でない・bool）は ValueError にする
    def test_run_non_int_limit_raises_value_error(self):
        for bad in ("10", 1.5, None, True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"plan": [], "vram_limit_mb": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"plan": [], "vram_limit_mb": 10}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 範囲外: 要素の name が空なら neo 側の ValueError がそのまま出る
    def test_run_empty_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"plan": [{"name": " ", "vram_mb": 1}], "vram_limit_mb": 10})

    # 範囲外: 要素の vram_mb が負なら neo 側の ValueError がそのまま出る
    def test_run_negative_vram_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"plan": [{"name": "a", "vram_mb": -1}], "vram_limit_mb": 10})

    # 型が違う時: 要素が dict でなければ neo 側の TypeError がそのまま出る
    def test_run_non_dict_item_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run({"plan": [1], "vram_limit_mb": 10})

    # 余分なキーは無視され、結果は変わらない
    def test_run_ignores_extra_keys(self):
        result = wire.run({"plan": [], "vram_limit_mb": 5, "extra": "x"})
        self.assertEqual(result, {"ok": True, "total_mb": 0})

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda plan, vram_limit_mb: True):
            out = wire.run({"plan": [], "vram_limit_mb": 10})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"plan": [{"name": "a", "vram_mb": 300}], "vram_limit_mb": 200}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_offload_check_op")


if __name__ == "__main__":
    unittest.main()
