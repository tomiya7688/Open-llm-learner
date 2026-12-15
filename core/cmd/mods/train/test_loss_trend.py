# 損失の傾き判定（loss_trend.py・U3204）の試験。
import unittest

import loss_trend as lt


# {"責務":{"LossTrendTest":"判定の四つの結果・データ不足・境界・入力の拒否を確かめる"}}
class LossTrendTest(unittest.TestCase):
    # {"責務":{"test_down":"直近の平均が前より小さい時は「下がっている」になり、傾きが負になる"},
    #  "処理":["[4,4,2,2] を window 2 で判定する","判定・直近の平均・傾きを確かめる"],"引数":{},"戻り値":[]}
    def test_down(self):
        result = lt.judge_loss_trend([4, 4, 2, 2], 2, 0.1)
        self.assertEqual(result["verdict"], lt.VERDICT_DOWN)
        self.assertEqual(result["recent_mean"], 2.0)
        self.assertEqual(result["slope"], -1.0)

    # {"責務":{"test_up":"直近の平均が前より大きい時は「上がっている」になり、傾きが正になる"},
    #  "処理":["[2,2,4,4] を window 2 で判定する","判定・直近の平均・傾きを確かめる"],"引数":{},"戻り値":[]}
    def test_up(self):
        result = lt.judge_loss_trend([2, 2, 4, 4], 2, 0.1)
        self.assertEqual(result["verdict"], lt.VERDICT_UP)
        self.assertEqual(result["recent_mean"], 4.0)
        self.assertEqual(result["slope"], 1.0)

    # {"責務":{"test_flat":"相対変化が flat_ratio 以下なら「止まった」になる"},
    #  "処理":["同じ値の列を判定する","「止まった」になることを確かめる"],"引数":{},"戻り値":[]}
    def test_flat(self):
        result = lt.judge_loss_trend([1.0, 1.0, 1.0, 1.0], 2, 0.1)
        self.assertEqual(result["verdict"], lt.VERDICT_FLAT)
        self.assertEqual(result["slope"], 0.0)

    # {"責務":{"test_flat_boundary_is_inclusive":"相対変化が flat_ratio ちょうどなら「止まった」に含まれる"},
    #  "処理":["[5,5,4,4] の相対変化 0.2 を flat_ratio 0.2 で判定する","「止まった」になることを確かめる","flat_ratio を少し小さくすると「下がっている」になることを確かめる"],"引数":{},"戻り値":[]}
    def test_flat_boundary_is_inclusive(self):
        losses = [5, 5, 4, 4]
        self.assertEqual(lt.judge_loss_trend(losses, 2, 0.2)["verdict"], lt.VERDICT_FLAT)
        self.assertEqual(lt.judge_loss_trend(losses, 2, 0.19)["verdict"], lt.VERDICT_DOWN)

    # {"責務":{"test_insufficient_data":"列の長さが window * 2 未満ならデータ不足になり、値は 0.0 になる"},
    #  "処理":["3 個の列を window 2 で判定する","データ不足と 0.0 の値を確かめる"],"引数":{},"戻り値":[]}
    def test_insufficient_data(self):
        result = lt.judge_loss_trend([1, 2, 3], 2, 0.1)
        self.assertEqual(result, {"verdict": lt.VERDICT_INSUFFICIENT, "recent_mean": 0.0, "slope": 0.0})

    # {"責務":{"test_exact_minimum_length":"列の長さがちょうど window * 2 なら判定できる"},
    #  "処理":["[4,2] を window 1 で判定する","「下がっている」と傾き -2.0 を確かめる"],"引数":{},"戻り値":[]}
    def test_exact_minimum_length(self):
        result = lt.judge_loss_trend([4, 2], 1, 0.1)
        self.assertEqual(result["verdict"], lt.VERDICT_DOWN)
        self.assertEqual(result["slope"], -2.0)

    # {"責務":{"test_uses_only_last_windows":"判定は末尾の 2 区間だけを使い、前の値は影響しない"},
    #  "処理":["先頭に大きな値がある列を判定する","末尾の区間から「上がっている」になることを確かめる"],"引数":{},"戻り値":[]}
    def test_uses_only_last_windows(self):
        result = lt.judge_loss_trend([100, 100, 2, 2, 4, 4], 2, 0.1)
        self.assertEqual(result["verdict"], lt.VERDICT_UP)
        self.assertEqual(result["recent_mean"], 4.0)

    # {"責務":{"test_tuple_is_accepted":"損失の列は tuple でも受け付ける"},
    #  "処理":["tuple の列を判定する","list と同じ結果になることを確かめる"],"引数":{},"戻り値":[]}
    def test_tuple_is_accepted(self):
        self.assertEqual(lt.judge_loss_trend((4, 2), 1, 0.1), lt.judge_loss_trend([4, 2], 1, 0.1))

    # {"責務":{"test_loss_rejections":"列でない・要素が数でない・NaN や無限大を含む時は ValueError になる"},
    #  "処理":["不正な列を順に与える","すべて ValueError になることを確かめる"],"引数":{},"戻り値":[]}
    def test_loss_rejections(self):
        bad_lists = [
            None,
            "1234",
            {"a": 1},
            [1, "2", 3, 4],
            [1, True, 3, 4],
            [1, None, 3, 4],
            [1, float("nan"), 3, 4],
            [1, float("inf"), 3, 4],
        ]
        for bad in bad_lists:
            with self.subTest(losses=bad):
                with self.assertRaises(ValueError):
                    lt.judge_loss_trend(bad, 1, 0.1)

    # {"責務":{"test_window_rejections":"window が 1 未満・int でない（bool を含む）時は ValueError になる"},
    #  "処理":["不正な window を順に与える","すべて ValueError になることを確かめる"],"引数":{},"戻り値":[]}
    def test_window_rejections(self):
        for bad in [0, -1, 1.0, "2", None, True]:
            with self.subTest(window=bad):
                with self.assertRaises(ValueError):
                    lt.judge_loss_trend([1, 2, 3, 4], bad, 0.1)

    # {"責務":{"test_flat_ratio_rejections":"flat_ratio が 0 以下・有限でない・数でない（bool を含む）時は ValueError になる"},
    #  "処理":["不正な flat_ratio を順に与える","すべて ValueError になることを確かめる"],"引数":{},"戻り値":[]}
    def test_flat_ratio_rejections(self):
        for bad in [0, -0.1, float("nan"), float("inf"), "0.1", None, True]:
            with self.subTest(flat_ratio=bad):
                with self.assertRaises(ValueError):
                    lt.judge_loss_trend([1, 2, 3, 4], 2, bad)

    # {"責務":{"test_result_keys_and_types":"戻り値は verdict・recent_mean・slope の 3 つで、数は float である"},
    #  "処理":["正常な列を判定する","キーの集合と数の型を確かめる"],"引数":{},"戻り値":[]}
    def test_result_keys_and_types(self):
        result = lt.judge_loss_trend([4, 3, 2, 1], 2, 0.01)
        self.assertEqual(set(result), {"verdict", "recent_mean", "slope"})
        self.assertIsInstance(result["recent_mean"], float)
        self.assertIsInstance(result["slope"], float)


    # window が 1 のとき、同じ値の列は「止まった」、傾きは 0 になることを確かめる
    def test_window_one_flat(self):
        result = lt.judge_loss_trend([2, 2, 2], 1, 0.1)
        self.assertEqual(result["verdict"], lt.VERDICT_FLAT)
        self.assertEqual(result["slope"], 0.0)

    # window が 3 で長さがちょうど 2 * window の時に判定でき、傾きが 1.0 になることを確かめる
    def test_window_three_exact_length(self):
        result = lt.judge_loss_trend([1, 1, 1, 4, 4, 4], 3, 0.1)
        self.assertEqual(result["verdict"], lt.VERDICT_UP)
        self.assertEqual(result["recent_mean"], 4.0)
        self.assertEqual(result["slope"], 1.0)

    # 長さが 2 * window より 1 少ない時は、データ不足になることを確かめる
    def test_one_short_of_two_windows(self):
        result = lt.judge_loss_trend([1, 1, 1, 4, 4], 3, 0.1)
        self.assertEqual(result, {"verdict": lt.VERDICT_INSUFFICIENT, "recent_mean": 0.0, "slope": 0.0})

    # 相対変化がちょうど flat_ratio（0.5）の時は「止まった」、わずかに小さい値なら「下がっている」を確かめる
    def test_flat_ratio_exact_half_boundary(self):
        losses = [4, 4, 2, 2]
        self.assertEqual(lt.judge_loss_trend(losses, 2, 0.5)["verdict"], lt.VERDICT_FLAT)
        self.assertEqual(lt.judge_loss_trend(losses, 2, 0.4999)["verdict"], lt.VERDICT_DOWN)


if __name__ == "__main__":
    unittest.main()
