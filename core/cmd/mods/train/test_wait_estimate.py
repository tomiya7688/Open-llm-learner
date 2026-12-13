# 順番待ちの見積もり時間（U1318）の試験。速度の記録がある時は推定が出ること、無い時は None になること、件数 0 の時は 0 秒になること、文言に「推定」が入ること を確かめる。
# {"責務":{"module":"速度の取得と待ち時間の推定の関数の振る舞いを確かめる"},
#  "処理":["progress の並びから速度を求める","速度と件数から推定を求め、待ち行列の表示関数に渡して文言を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
import unittest

import gpu_queue
import wait_estimate


# {"責務":{"WaitEstimateTest":"速度の記録の有無による推定・None・件数 0・文言の「推定」を確かめる"},"引数":{},"戻り値":{},"副作用":"なし"}
class WaitEstimateTest(unittest.TestCase):
    # {"責務":{"test_estimate_appears_when_speed_recorded":"速度の記録がある時は、件数に応じた推定の秒数が出る"}}
    def test_estimate_appears_when_speed_recorded(self):
        progress = [{"step": 10, "elapsed_seconds": 5.0}, {"step": 20, "elapsed_seconds": 11.0}]
        speed = wait_estimate.seconds_per_iter_from_progress(progress)
        self.assertAlmostEqual(speed, 0.6)
        seconds = wait_estimate.estimate_wait_seconds(speed, 3)
        self.assertIsNotNone(seconds)
        self.assertAlmostEqual(seconds, 1.8)

    # {"責務":{"test_none_when_no_speed_record":"速度の記録が無い時（None・点が足りない・step が進まない）は None になり、表示は「不明」のまま"}}
    def test_none_when_no_speed_record(self):
        self.assertIsNone(wait_estimate.estimate_wait_seconds(None, 2))
        self.assertIsNone(wait_estimate.seconds_per_iter_from_progress([]))
        self.assertIsNone(wait_estimate.seconds_per_iter_from_progress([{"step": 1, "elapsed_seconds": 1.0}]))
        same_step = [{"step": 5, "elapsed_seconds": 1.0}, {"step": 5, "elapsed_seconds": 2.0}]
        self.assertIsNone(wait_estimate.seconds_per_iter_from_progress(same_step))
        self.assertEqual(gpu_queue._format_estimate(wait_estimate.estimate_wait_seconds(None, 2)), "不明")

    # {"責務":{"test_zero_waiting_is_zero_seconds":"件数が 0 の時は 0 秒になる（速度の有無を問わない）"}}
    def test_zero_waiting_is_zero_seconds(self):
        self.assertEqual(wait_estimate.estimate_wait_seconds(0.6, 0), 0.0)
        self.assertEqual(wait_estimate.estimate_wait_seconds(None, 0), 0.0)

    # {"責務":{"test_text_marks_estimate":"推定の表示文言に「推定」が含まれる"}}
    def test_text_marks_estimate(self):
        seconds = wait_estimate.estimate_wait_seconds(60.0, 4)
        self.assertIn("推定", gpu_queue._format_estimate(seconds))
        self.assertIn("推定", wait_estimate.ESTIMATE_NOTE)

    # {"責務":{"test_invalid_inputs_raise":"件数が整数でない・負、速度が 0 以下や有限でない時は誤りにする"}}
    def test_invalid_inputs_raise(self):
        with self.assertRaises(ValueError):
            wait_estimate.estimate_wait_seconds(1.0, -1)
        with self.assertRaises(ValueError):
            wait_estimate.estimate_wait_seconds(1.0, 1.5)
        with self.assertRaises(ValueError):
            wait_estimate.estimate_wait_seconds(0.0, 2)
        with self.assertRaises(ValueError):
            wait_estimate.estimate_wait_seconds(float("inf"), 2)


if __name__ == "__main__":
    unittest.main()
