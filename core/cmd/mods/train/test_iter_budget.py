"""iter_budget.py の単体試験です。"""

import unittest

import iter_budget


# {"責務":"iter_budget の見積もり・判定・選択・説明の挙動を検証する","処理":["既知の数値で式の結果を確かめる","型・範囲の誤りで例外が出ることを確かめる","境界値と文言を確かめる"],"引数":{},"戻り値":"なし（unittest の結果で判定）","エラー":"検証に失敗した場合は unittest が失敗として報告する"}
class IterBudgetTest(unittest.TestCase):
    # 共通の既知値です：params=1,000,000、fp16（2 バイト）、batch=1、seq_len=1000、hidden=100。
    BASE = dict(params=1_000_000, bytes_per_param=2, batch=1, seq_len=1000, hidden=100)

    # {"責務":"共有重みの式を既知値で検証する","処理":["共有時は重みを1回分として計算する","活性化は3ステップ分として計算する","合計が 3,200,000 になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_shared_weights_formula_with_known_numbers(self):
        # 重み 2,000,000（1回分）＋ 活性化 400,000 × 3 = 3,200,000 です。
        got = iter_budget.estimate_peak_bytes(**self.BASE, steps_in_memory=3, shared_weights=True)
        self.assertEqual(got, 3_200_000)

    # {"責務":"非共有重みの式を既知値で検証する","処理":["非共有時は重みをステップ数分として計算する","合計が 7,200,000 になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_unshared_weights_formula_with_known_numbers(self):
        # 重み 2,000,000 × 3 ＋ 活性化 400,000 × 3 = 7,200,000 です。
        got = iter_budget.estimate_peak_bytes(**self.BASE, steps_in_memory=3, shared_weights=False)
        self.assertEqual(got, 7_200_000)

    # {"責務":"共有時の方が非共有時より小さいことを確かめる","処理":["同じ条件で共有と非共有を比べる","ステップ数が2以上なら共有の方が小さいことを確かめる"],"引数":{},"戻り値":"なし","エラー":"共有の方が小さくない場合は失敗する"}
    def test_shared_is_smaller_than_unshared_for_multiple_steps(self):
        shared = iter_budget.estimate_peak_bytes(**self.BASE, steps_in_memory=4, shared_weights=True)
        unshared = iter_budget.estimate_peak_bytes(**self.BASE, steps_in_memory=4, shared_weights=False)
        self.assertLess(shared, unshared)

    # {"責務":"1ステップでは共有と非共有の結果が同じになることを確かめる","処理":["ステップ数1で両方の結果を求める","2,400,000 で一致することを確かめる"],"引数":{},"戻り値":"なし","エラー":"結果が一致しない場合は失敗する"}
    def test_shared_equals_unshared_for_one_step(self):
        shared = iter_budget.estimate_peak_bytes(**self.BASE, steps_in_memory=1, shared_weights=True)
        unshared = iter_budget.estimate_peak_bytes(**self.BASE, steps_in_memory=1, shared_weights=False)
        self.assertEqual(shared, unshared)
        self.assertEqual(shared, 2_400_000)

    # {"責務":"推定値が int 型で返ることを確かめる","処理":["小数の bytes_per_param で計算する","戻り値が int であることを確かめる"],"引数":{},"戻り値":"なし","エラー":"int でない場合は失敗する"}
    def test_returns_int_type_for_float_bytes_per_param(self):
        args = dict(self.BASE, bytes_per_param=0.5)
        got = iter_budget.estimate_peak_bytes(**{**args}, steps_in_memory=2, shared_weights=True)
        self.assertIsInstance(got, int)

    # {"責務":"小数の bytes_per_param を切り上げて見積もることを確かめる","処理":["bytes_per_param=0.5 で重みが 500,000 となることを確かめる","活性化 800,000 を加えて 1,300,000 になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"値が一致しない場合は失敗する"}
    def test_fractional_bytes_per_param_is_rounded_up(self):
        args = dict(self.BASE, bytes_per_param=0.5)
        got = iter_budget.estimate_peak_bytes(**args, steps_in_memory=2, shared_weights=True)
        # 重み 500,000 ＋ 活性化 400,000 × 2 = 1,300,000 です。
        self.assertEqual(got, 1_300_000)

    # {"責務":"保持ステップ数に対して推定値が増えることを確かめる","処理":["非共有でステップ数を1から4まで変える","推定値が単調に増えることを確かめる"],"引数":{},"戻り値":"なし","エラー":"単調増加でない場合は失敗する"}
    def test_estimate_increases_with_steps(self):
        values = [
            iter_budget.estimate_peak_bytes(**self.BASE, steps_in_memory=s, shared_weights=False)
            for s in range(1, 5)
        ]
        self.assertEqual(values, sorted(values))
        self.assertEqual(len(set(values)), 4)

    # {"責務":"パラメータ数に float を渡すと TypeError になることを確かめる","処理":["params に 1.5 を渡す","TypeError が送出されることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_float_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            iter_budget.estimate_peak_bytes(1.5, 2, 1, 1, 1, 1, True)

    # {"責務":"パラメータ数に bool を渡すと TypeError になることを確かめる","処理":["params に True を渡す","TypeError が送出されることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_bool_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            iter_budget.estimate_peak_bytes(True, 2, 1, 1, 1, 1, True)

    # {"責務":"shared_weights に bool 以外を渡すと TypeError になることを確かめる","処理":["shared_weights に 1 を渡す","TypeError が送出されることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_non_bool_shared_weights_raises_type_error(self):
        with self.assertRaises(TypeError):
            iter_budget.estimate_peak_bytes(**self.BASE, steps_in_memory=1, shared_weights=1)

    # {"責務":"bytes_per_param に文字列を渡すと TypeError になることを確かめる","処理":["bytes_per_param に文字列を渡す","TypeError が送出されることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_string_bytes_per_param_raises_type_error(self):
        args = dict(self.BASE, bytes_per_param="2")
        with self.assertRaises(TypeError):
            iter_budget.estimate_peak_bytes(**args, steps_in_memory=1, shared_weights=True)

    # {"責務":"パラメータ数0で ValueError になることを確かめる","処理":["params に 0 を渡す","ValueError が送出されることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_zero_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            iter_budget.estimate_peak_bytes(0, 2, 1, 1, 1, 1, True)

    # {"責務":"bytes_per_param が 0 以下で ValueError になることを確かめる","処理":["bytes_per_param に -1 を渡す","ValueError が送出されることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_negative_bytes_per_param_raises_value_error(self):
        args = dict(self.BASE, bytes_per_param=-1)
        with self.assertRaises(ValueError):
            iter_budget.estimate_peak_bytes(**args, steps_in_memory=1, shared_weights=True)

    # {"責務":"ステップ数0で ValueError になることを確かめる","処理":["steps_in_memory に 0 を渡す","ValueError が送出されることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_zero_steps_raises_value_error(self):
        with self.assertRaises(ValueError):
            iter_budget.estimate_peak_bytes(**self.BASE, steps_in_memory=0, shared_weights=True)

    # {"責務":"上限と推定値が等しいときに収まると判定することを確かめる","処理":["推定値と上限に同じ値を渡す","True が返ることを確かめる"],"引数":{},"戻り値":"なし","エラー":"False が返った場合は失敗する"}
    def test_fits_equal_is_fits(self):
        self.assertTrue(iter_budget.fits(3_200_000, 3_200_000))

    # {"責務":"上限を超える推定値は収まらないと判定することを確かめる","処理":["推定値を上限より1大きくする","False が返ることを確かめる"],"引数":{},"戻り値":"なし","エラー":"True が返った場合は失敗する"}
    def test_fits_over_limit_is_not_fits(self):
        self.assertFalse(iter_budget.fits(3_200_001, 3_200_000))

    # {"責務":"fits が負の値を ValueError で拒否することを確かめる","処理":["推定値に負の値を渡す","ValueError が送出されることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_fits_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            iter_budget.fits(-1, 10)

    # {"責務":"fits が int 以外を ValueError で拒否することを確かめる","処理":["上限に float を渡す","ValueError が送出されることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_fits_non_int_raises_value_error(self):
        with self.assertRaises(ValueError):
            iter_budget.fits(10, 10.0)

    # {"責務":"choose_steps が上限に収まる最大のステップ数を選ぶことを確かめる","処理":["共有重み・上限 3,200,000 で探索する","3 ステップが選ばれることを確かめる","非共有・同じ上限では 1 ステップが選ばれることを確かめる"],"引数":{},"戻り値":"なし","エラー":"選ばれた値が違う場合は失敗する"}
    def test_choose_steps_picks_largest_that_fits(self):
        shared = iter_budget.choose_steps(3_200_000, **self.BASE, shared_weights=True, max_steps=10)
        unshared = iter_budget.choose_steps(3_200_000, **self.BASE, shared_weights=False, max_steps=10)
        self.assertEqual(shared, 3)
        self.assertEqual(unshared, 1)

    # {"責務":"共有重みの方が同じ上限で多くのステップを保持できることを確かめる","処理":["上限 7,200,000 で共有と非共有を比べる","共有の方が大きいステップ数になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"共有の方が大きくない場合は失敗する"}
    def test_choose_steps_shared_allows_more_steps(self):
        shared = iter_budget.choose_steps(7_200_000, **self.BASE, shared_weights=True, max_steps=10)
        unshared = iter_budget.choose_steps(7_200_000, **self.BASE, shared_weights=False, max_steps=10)
        self.assertGreater(shared, unshared)

    # {"責務":"1ステップも収まらないとき choose_steps が ValueError を送出することを確かめる","処理":["上限 2,000,000 で 1 ステップの 2,400,000 は収まらないことを確かめる","ValueError が送出されることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_choose_steps_raises_when_one_step_does_not_fit(self):
        with self.assertRaises(ValueError):
            iter_budget.choose_steps(2_000_000, **self.BASE, shared_weights=True, max_steps=5)

    # {"責務":"上限に十分余裕があるとき max_steps が返ることを確かめる","処理":["上限を大きくして max_steps=6 を指定する","6 が返ることを確かめる"],"引数":{},"戻り値":"なし","エラー":"6 以外が返った場合は失敗する"}
    def test_choose_steps_returns_max_steps_when_all_fit(self):
        got = iter_budget.choose_steps(10**12, **self.BASE, shared_weights=True, max_steps=6)
        self.assertEqual(got, 6)

    # {"責務":"max_steps が 0 のとき ValueError になることを確かめる","処理":["max_steps に 0 を渡す","ValueError が送出されることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_choose_steps_zero_max_steps_raises_value_error(self):
        with self.assertRaises(ValueError):
            iter_budget.choose_steps(10**12, **self.BASE, shared_weights=True, max_steps=0)

    # {"責務":"max_steps に float を渡すと TypeError になることを確かめる","処理":["max_steps に 2.0 を渡す","TypeError が送出されることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_choose_steps_float_max_steps_raises_type_error(self):
        with self.assertRaises(TypeError):
            iter_budget.choose_steps(10**12, **self.BASE, shared_weights=True, max_steps=2.0)

    # {"責務":"収まる場合の説明文に収まると書かれることを確かめる","処理":["推定 1.5 GB、上限 2.0 GB を渡す","GB 表示と「以内に収まります」を含むことを確かめる"],"引数":{},"戻り値":"なし","エラー":"文言が含まれない場合は失敗する"}
    def test_explain_fits_text(self):
        text = iter_budget.explain(1_500_000_000, 2_000_000_000)
        self.assertIn("1.50 GB", text)
        self.assertIn("2.00 GB", text)
        self.assertIn("以内に収まります", text)

    # {"責務":"収まらない場合の説明文に収まらないと書かれることを確かめる","処理":["推定 3.0 GB、上限 2.0 GB を渡す","「収まりません」を含むことを確かめる"],"引数":{},"戻り値":"なし","エラー":"文言が含まれない場合は失敗する"}
    def test_explain_not_fits_text(self):
        text = iter_budget.explain(3_000_000_000, 2_000_000_000)
        self.assertIn("3.00 GB", text)
        self.assertIn("収まりません", text)

    # {"責務":"説明文の GB 表示が小数第2位で丸められることを確かめる","処理":["推定 1,234,567,890 バイトを渡す","1.23 GB と表示されることを確かめる"],"引数":{},"戻り値":"なし","エラー":"表示が一致しない場合は失敗する"}
    def test_explain_rounds_to_two_decimals(self):
        text = iter_budget.explain(1_234_567_890, 2_000_000_000)
        self.assertIn("1.23 GB", text)

    # {"責務":"explain が負の値を ValueError で拒否することを確かめる","処理":["推定値に負の値を渡す","ValueError が送出されることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_explain_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            iter_budget.explain(-1, 10)


if __name__ == "__main__":
    unittest.main()
