# wire_wait_estimate_check の試験（unittest）。正常系（件数と速度から秒数）、速度が null の時は None、件数 0 は 0 秒、件数・速度の型違い（bool・文字列）、必須キー欠落、params の型違い（list・None・省略）、関数の戻り値の包み、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_wait_estimate_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["速度と件数から、件数 × 速度の秒数が返ることを確かめる","速度が null の時は None が返ることを確かめる","件数 0 は速度に関係なく 0 秒になることを確かめる","bool・文字列の型違いが ValueError になることを確かめる","必須キー（seconds_per_iter・waiting_count）が無い時に ValueError になることを確かめる","負の件数・0 以下の速度が推定の関数の ValueError として返ることを確かめる","params が list や None の時に TypeError になることを確かめる","戻り値が {\"result\": 値} に包まれることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_wait_estimate_check as wire


class TestWireWaitEstimateCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 1 反復 0.5 秒 × 件数 4 は 2.0 秒になり、{"result": 2.0} に包まれる
    def test_run_returns_count_times_seconds(self):
        self.assertEqual(wire.run({"seconds_per_iter": 0.5, "waiting_count": 4}), {"result": 2.0})

    # 正常系: 整数の速度も受け入れ、float の秒数で返す
    def test_run_accepts_int_seconds(self):
        self.assertEqual(wire.run({"seconds_per_iter": 3, "waiting_count": 2}), {"result": 6.0})

    # 境界: 速度が null（記録が無い）の時は推定せず、result は None
    def test_run_returns_none_when_speed_is_null(self):
        self.assertEqual(wire.run({"seconds_per_iter": None, "waiting_count": 3}), {"result": None})

    # 境界: 件数 0 は速度が null でも 0 秒（待つ人がいない）
    def test_run_zero_count_is_zero_seconds(self):
        self.assertEqual(wire.run({"seconds_per_iter": None, "waiting_count": 0}), {"result": 0.0})

    # 異常系: 速度が bool の時は型違いとして ValueError
    def test_run_rejects_bool_speed(self):
        with self.assertRaises(ValueError):
            wire.run({"seconds_per_iter": True, "waiting_count": 1})

    # 異常系: 速度が文字列の時は型違いとして ValueError
    def test_run_rejects_string_speed(self):
        with self.assertRaises(ValueError):
            wire.run({"seconds_per_iter": "1.0", "waiting_count": 1})

    # 異常系: 件数が bool の時は型違いとして ValueError
    def test_run_rejects_bool_count(self):
        with self.assertRaises(ValueError):
            wire.run({"seconds_per_iter": 1.0, "waiting_count": True})

    # 異常系: 件数が小数の時は整数でないため ValueError
    def test_run_rejects_float_count(self):
        with self.assertRaises(ValueError):
            wire.run({"seconds_per_iter": 1.0, "waiting_count": 2.0})

    # 異常系: 必須キー seconds_per_iter が無い時は ValueError
    def test_run_missing_speed_key_raises(self):
        with self.assertRaises(ValueError):
            wire.run({"waiting_count": 1})

    # 異常系: 必須キー waiting_count が無い時は ValueError
    def test_run_missing_count_key_raises(self):
        with self.assertRaises(ValueError):
            wire.run({"seconds_per_iter": 1.0})

    # 異常系: 負の件数は推定の関数の ValueError として返る
    def test_run_negative_count_raises(self):
        with self.assertRaises(ValueError):
            wire.run({"seconds_per_iter": 1.0, "waiting_count": -1})

    # 異常系: 0 以下の速度は推定の関数の ValueError として返る
    def test_run_non_positive_speed_raises(self):
        with self.assertRaises(ValueError):
            wire.run({"seconds_per_iter": 0, "waiting_count": 1})

    # 異常系: params が list の時は TypeError
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([1, 2])

    # 異常系: params が None の時は TypeError（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 異常系: params を省略すると必須キーが無いので ValueError
    def test_run_omitted_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 正常系: params を変更しない
    def test_run_does_not_mutate_params(self):
        params = {"seconds_per_iter": 2.0, "waiting_count": 3}
        wire.run(params)
        self.assertEqual(params, {"seconds_per_iter": 2.0, "waiting_count": 3})

    # 正常系: OP_NAME の値を確かめる
    def test_op_name(self):
        self.assertEqual(wire.OP_NAME, "wait_estimate_op")


if __name__ == "__main__":
    unittest.main()
