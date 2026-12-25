"""iter_stop_compare.py の単体試験です。"""

import unittest

import iter_stop_compare


# {"責務":"iter_stop_compare の打ち切り方針の比較と検査を検証する","処理":["既知の損失曲線で各方針の停止点を確かめる","境界値と型・範囲の誤りで例外が出ることを確かめる"],"引数":{},"戻り値":"なし（unittest の結果で判定）","エラー":"検証に失敗した場合は unittest が失敗として報告する"}
class IterStopCompareTest(unittest.TestCase):
    # 既知の損失曲線です。最初の3ステップで大きく下がり、そのあと横ばいになります。
    FLAT = [4.0, 3.0, 2.0, 1.0, 1.0, 1.0, 1.0]

    # 共通の既定値です。
    DEFAULT = dict(max_steps=100, patience=2, min_delta=0.5, time_per_step=1.0, time_budget=100.0)

    # {"責務":"指定した引数で比較し、結果を返す補助処理","処理":["既定値に上書き指定を重ねる","compare_stop_policies を呼ぶ"],"引数":{"losses":"損失の列","overrides":"既定値を上書きする引数"},"戻り値":"compare_stop_policies の結果","エラー":"引数が不正なら compare_stop_policies の例外をそのまま送出"}
    def _compare(self, losses, **overrides):
        args = dict(self.DEFAULT)
        args.update(overrides)
        return iter_stop_compare.compare_stop_policies(losses, **args)

    # {"責務":"固定回数の方針が上限で止まることを確かめる","処理":["上限 4 で比較する","stop_step が 4 で final_loss が4番目の損失になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_fixed_stops_at_max_steps(self):
        got = self._compare(self.FLAT, max_steps=4)
        self.assertEqual(got["fixed"], {"stop_step": 4, "final_loss": 1.0})

    # {"責務":"固定回数の方針が損失の列の長さで止まることを確かめる","処理":["上限を列の長さより大きくする","stop_step が列の長さになることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_fixed_is_capped_by_losses_length(self):
        got = self._compare([3.0, 2.0, 1.0], max_steps=10)
        self.assertEqual(got["fixed"]["stop_step"], 3)
        self.assertEqual(got["fixed"]["final_loss"], 1.0)

    # {"責務":"停滞の方針が横ばいの始まりから patience 回後に止まることを確かめる","処理":["patience 2 で横ばいの曲線を比較する","6ステップ目で止まることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_plateau_stops_after_patience_small_improvements(self):
        got = self._compare(self.FLAT)
        self.assertEqual(got["plateau"], {"stop_step": 6, "final_loss": 1.0})

    # {"責務":"停滞の方針が patience の数だけ待つことを確かめる","処理":["patience 3 で比較する","7ステップ目で止まることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_plateau_respects_larger_patience(self):
        got = self._compare(self.FLAT, patience=3)
        self.assertEqual(got["plateau"]["stop_step"], 7)

    # {"責務":"停滞しない曲線では停滞の方針が末尾まで回ることを確かめる","処理":["改善が大きい曲線で比較する","列の末尾で止まることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_plateau_runs_to_end_without_plateau(self):
        got = self._compare([4.0, 3.0, 2.0, 1.0])
        self.assertEqual(got["plateau"], {"stop_step": 4, "final_loss": 1.0})

    # {"責務":"patience が曲線の長さより大きいとき末尾まで回ることを確かめる","処理":["patience を 10 にして比較する","列の長さで止まることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_plateau_with_large_patience_stops_at_end(self):
        got = self._compare(self.FLAT, patience=10)
        self.assertEqual(got["plateau"]["stop_step"], len(self.FLAT))

    # {"責務":"停滞の判定が上限の範囲内だけを見ることを確かめる","処理":["上限を 4 にして比較する","上限の範囲では停滞しないので4で止まることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_plateau_window_is_bounded_by_max_steps(self):
        got = self._compare(self.FLAT, max_steps=4)
        self.assertEqual(got["plateau"]["stop_step"], 4)

    # {"責務":"最小減少量より小さい改善だけが停滞とみなされることを確かめる","処理":["min_delta を 0 にして、損失が上がる曲線で比較する","上がる改善も小さい扱いになり、3ステップ目で止まることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_loss_increase_counts_as_small_improvement(self):
        got = self._compare([1.0, 2.0, 3.0], min_delta=0.0)
        self.assertEqual(got["plateau"]["stop_step"], 3)

    # {"責務":"時間予算の方針が予算で回せる回数で止まることを確かめる","処理":["1ステップ 0.5 で予算 2.0 を比較する","4ステップで止まり、final_loss が4番目になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_time_stops_at_budget_steps(self):
        got = self._compare(self.FLAT, time_per_step=0.5, time_budget=2.0)
        self.assertEqual(got["time"], {"stop_step": 4, "final_loss": 1.0})

    # {"責務":"時間予算の方針が列の長さで頭打ちになることを確かめる","処理":["予算を大きくして比較する","列の長さで止まることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_time_is_capped_by_losses_length(self):
        got = self._compare(self.FLAT, time_per_step=0.5, time_budget=100.0)
        self.assertEqual(got["time"]["stop_step"], len(self.FLAT))

    # {"責務":"時間予算の回数が切り捨てで求まることを確かめる","処理":["予算 1.9・1ステップ 0.5 で比較する","3.8 を切り捨てて3ステップで止まることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_time_floors_the_step_count(self):
        got = self._compare(self.FLAT, time_per_step=0.5, time_budget=1.9)
        self.assertEqual(got["time"], {"stop_step": 3, "final_loss": 2.0})

    # {"責務":"予算が1ステップ分に満たない場合も1ステップは実行されることを確かめる","処理":["予算 0 で比較する","1ステップ目の損失を返すことを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_time_budget_zero_runs_one_step(self):
        got = self._compare(self.FLAT, time_budget=0.0)
        self.assertEqual(got["time"], {"stop_step": 1, "final_loss": 4.0})

    # {"責務":"結果が3方針のキーと正しい型を持つことを確かめる","処理":["既定値で比較する","キーが3つで、各値の stop_step が int、final_loss が float であることを確かめる"],"引数":{},"戻り値":"なし","エラー":"形式が違う場合は失敗する"}
    def test_result_has_three_policies_with_expected_types(self):
        got = self._compare(self.FLAT)
        self.assertEqual(set(got.keys()), {"fixed", "plateau", "time"})
        for name in ("fixed", "plateau", "time"):
            self.assertIsInstance(got[name]["stop_step"], int)
            self.assertIsInstance(got[name]["final_loss"], float)

    # {"責務":"整数の損失を float として扱うことを確かめる","処理":["整数の列で比較する","final_loss が float になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"型が一致しない場合は失敗する"}
    def test_integer_losses_are_returned_as_float(self):
        got = self._compare([3, 2, 1])
        self.assertIsInstance(got["fixed"]["final_loss"], float)
        self.assertEqual(got["fixed"]["final_loss"], 1.0)

    # {"責務":"空の損失の列を拒否することを確かめる","処理":["空の list で比較する","ValueError が出ることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_empty_losses_raise_value_error(self):
        with self.assertRaises(ValueError):
            self._compare([])

    # {"責務":"損失が list でない場合を拒否することを確かめる","処理":["tuple で比較する","TypeError が出ることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_losses_not_list_raise_type_error(self):
        with self.assertRaises(TypeError):
            self._compare((1.0, 0.5))

    # {"責務":"非有限の損失を拒否することを確かめる","処理":["nan と inf を含む列で比較する","ValueError が出ることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_non_finite_losses_raise_value_error(self):
        with self.assertRaises(ValueError):
            self._compare([1.0, float("nan")])
        with self.assertRaises(ValueError):
            self._compare([1.0, float("inf")])

    # {"責務":"bool を損失として拒否することを確かめる","処理":["True を含む列で比較する","TypeError が出ることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_bool_loss_raises_type_error(self):
        with self.assertRaises(TypeError):
            self._compare([1.0, True])

    # {"責務":"上限ステップ数の範囲と型を検査することを確かめる","処理":["0・bool・float を渡して比較する","0 は ValueError、bool と float は TypeError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外の種類が違う場合は失敗する"}
    def test_max_steps_validation(self):
        with self.assertRaises(ValueError):
            self._compare(self.FLAT, max_steps=0)
        with self.assertRaises(TypeError):
            self._compare(self.FLAT, max_steps=True)
        with self.assertRaises(TypeError):
            self._compare(self.FLAT, max_steps=2.0)

    # {"責務":"patience の下限を検査することを確かめる","処理":["0 で比較する","ValueError が出ることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_patience_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            self._compare(self.FLAT, patience=0)

    # {"責務":"min_delta の下限と非有限値を検査することを確かめる","処理":["負の値と nan で比較する","ValueError が出ることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_min_delta_validation(self):
        with self.assertRaises(ValueError):
            self._compare(self.FLAT, min_delta=-0.1)
        with self.assertRaises(ValueError):
            self._compare(self.FLAT, min_delta=float("nan"))

    # {"責務":"time_per_step の下限と非有限値を検査することを確かめる","処理":["0・負の値・inf で比較する","ValueError が出ることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_time_per_step_validation(self):
        for bad in (0.0, -1.0, float("inf")):
            with self.assertRaises(ValueError):
                self._compare(self.FLAT, time_per_step=bad)

    # {"責務":"time_budget の下限を検査することを確かめる","処理":["負の値で比較する","ValueError が出ることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_negative_time_budget_raises_value_error(self):
        with self.assertRaises(ValueError):
            self._compare(self.FLAT, time_budget=-1.0)


if __name__ == "__main__":
    unittest.main()
