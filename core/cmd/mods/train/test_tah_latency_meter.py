# tah_latency_meter の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"計測値の要約（四分位の線形補間）、time_call の実行回数と戻り値、不正な入力を試験する"}}
import unittest

from tah_latency_meter import summarize_latency, time_call


class TahLatencyMeterTest(unittest.TestCase):
    # {"責務":{"TahLatencyMeterTest":"summarize_latency と time_call の正常・境界・不正の入力を試験する"}}

    # 正常な例: 奇数件の中央値と四分位が線形補間で求まる
    def test_summarize_odd_count(self):
        out = summarize_latency([1, 2, 3, 4, 5])
        self.assertEqual(out["n"], 5)
        self.assertEqual(out["median"], 3.0)
        self.assertEqual(out["q1"], 2.0)
        self.assertEqual(out["q3"], 4.0)
        self.assertEqual(out["min"], 1.0)
        self.assertEqual(out["max"], 5.0)

    # 正常な例: 偶数件の四分位は線形補間（位置 0.25 × 3 = 0.75 など）で求まる
    def test_summarize_even_count_interpolates(self):
        out = summarize_latency([4.0, 1.0, 3.0, 2.0])
        self.assertEqual(out["median"], 2.5)
        self.assertAlmostEqual(out["q1"], 1.75)
        self.assertAlmostEqual(out["q3"], 3.25)

    # 境界の例: 1 件だけなら全ての値がその 1 件になる
    def test_summarize_single_sample(self):
        out = summarize_latency((7,))
        self.assertEqual(out["n"], 1)
        self.assertEqual(out["median"], 7.0)
        self.assertEqual(out["q1"], 7.0)
        self.assertEqual(out["q3"], 7.0)

    # 境界の例: 0 は有効な計測値
    def test_summarize_accepts_zero(self):
        out = summarize_latency([0, 0])
        self.assertEqual(out["min"], 0.0)

    # 不正な例: 空の列は ValueError
    def test_summarize_rejects_empty(self):
        with self.assertRaises(ValueError):
            summarize_latency([])

    # 不正な例: bool・NaN・負の値は ValueError
    def test_summarize_rejects_bool_nan_negative(self):
        with self.assertRaises(ValueError):
            summarize_latency([True, 1])
        with self.assertRaises(ValueError):
            summarize_latency([float("nan")])
        with self.assertRaises(ValueError):
            summarize_latency([-1.0])

    # 不正な例: 列でない・要素が数値でない時は TypeError
    def test_summarize_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            summarize_latency(5)
        with self.assertRaises(TypeError):
            summarize_latency(["1"])

    # 正常な例: time_call は助走を除いて repeat 回ぶんのミリ秒を返す
    def test_time_call_returns_repeat_timings(self):
        counter = {"n": 0}

        def work():
            counter["n"] += 1

        times = time_call(work, repeat=3, warmup=2)
        self.assertEqual(len(times), 3)
        self.assertEqual(counter["n"], 5)
        for t in times:
            self.assertGreaterEqual(t, 0.0)

    # 境界の例: repeat=1 で warmup=0 なら 1 回だけ実行する
    def test_time_call_minimum_values(self):
        counter = {"n": 0}

        def work():
            counter["n"] += 1

        times = time_call(work, repeat=1, warmup=0)
        self.assertEqual(len(times), 1)
        self.assertEqual(counter["n"], 1)

    # 不正な例: repeat が 0 以下、warmup が負、関数が呼べない時の例外
    def test_time_call_rejects_invalid_values(self):
        with self.assertRaises(ValueError):
            time_call(lambda: None, repeat=0)
        with self.assertRaises(ValueError):
            time_call(lambda: None, warmup=-1)
        with self.assertRaises(TypeError):
            time_call("not callable")
        with self.assertRaises(TypeError):
            time_call(lambda: None, repeat=True)


if __name__ == "__main__":
    unittest.main()
