# wire_eval_ppl_check の試験（unittest）。正常系（上限以下・超過）、int を float 枠に受けること、範囲外（neo 側の ValueError の透過）、必須キー欠落、型違い（bool・文字列）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_eval_ppl_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["上限以下の時に ok が True で problems が空になることを確かめる","上限を超える時に ok が False で「困惑度が高い」になることを確かめる","int の値を float の枠に受けることを確かめる","bool と文字列の値を ValueError にすることを確かめる","必須キー（ppl・limit）が無い時に ValueError になることを確かめる","neo 側の範囲外（ppl が 0 以下、limit が 1 未満）の ValueError が出ることを確かめる","params が list や None の時に TypeError になることを確かめる","省略時に ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_eval_ppl_check as wire


class TestWireEvalPplCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 困惑度が上限以下なら ok が True で problems が空になる
    def test_run_ok_when_ppl_below_limit(self):
        result = wire.run({"ppl": 2.0, "limit": 5.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 困惑度が上限と同じなら ok が True になる
    def test_run_ok_when_ppl_equals_limit(self):
        result = wire.run({"ppl": 5.0, "limit": 5.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 困惑度が上限を超えると「困惑度が高い」を一件返す
    def test_run_reports_problem_when_ppl_above_limit(self):
        result = wire.run({"ppl": 9.5, "limit": 5.0})
        self.assertEqual(result, {"ok": False, "problems": ["困惑度が高い"]})

    # int の値は float の枠に受けられ、変換後も同じ判定になる
    def test_run_accepts_int_for_float_slots(self):
        self.assertEqual(wire.run({"ppl": 2, "limit": 5}), {"ok": True, "problems": []})
        self.assertEqual(
            wire.run({"ppl": 9, "limit": 5}),
            {"ok": False, "problems": ["困惑度が高い"]},
        )

    # 型違い: bool は数値の枠として拒否し、ValueError にする
    def test_run_rejects_bool_for_numeric_slots(self):
        with self.assertRaises(ValueError):
            wire.run({"ppl": True, "limit": 5.0})
        with self.assertRaises(ValueError):
            wire.run({"ppl": 2.0, "limit": False})

    # 型違い: 文字列などの数値でない値は ValueError にする
    def test_run_rejects_non_numeric_values(self):
        for bad in ("2.0", None, [1.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"ppl": bad, "limit": 5.0})

    # 必須キー（ppl・limit）が無い時は ValueError にする
    def test_run_missing_required_keys_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 5.0})
        with self.assertRaises(ValueError):
            wire.run({"ppl": 2.0})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 範囲外: 困惑度が 0 以下なら neo 側の ValueError がそのまま出る
    def test_run_non_positive_ppl_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"ppl": 0.0, "limit": 5.0})

    # 範囲外: 上限が 1 未満なら neo 側の ValueError がそのまま出る
    def test_run_limit_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"ppl": 2.0, "limit": 0.5})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"ppl": 2.0, "limit": 5.0}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda ppl, limit: True):
            out = wire.run({"ppl": 2.0, "limit": 5.0})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない（余分なキーも含めて同じ内容のまま）
    def test_run_does_not_modify_params(self):
        params = {"ppl": 9.5, "limit": 5, "note": "x"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_eval_ppl_check_op")


if __name__ == "__main__":
    unittest.main()
