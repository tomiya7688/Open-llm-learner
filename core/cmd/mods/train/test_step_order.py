#!/usr/bin/env python3
# 作業の工程の順序の試験: 前後の関係を満たす順、入力の並びの優先、循環と不正な入力の例外。
# {"責務":{"StepOrderTest":"order_steps が前後の関係を満たす順を返し、循環と不正な入力で例外にすることを確かめる"},
#  "処理":["前後の関係を満たす順を確かめる","関係の無い作業は入力の順を保つことを確かめる","循環と不正な入力で例外になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{}}

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import step_order  # noqa: E402


class StepOrderTest(unittest.TestCase):
    # {"責務":{"StepOrderTest":"作業の順序の試験をまとめる"},"処理":["順序の試験を実行する"],"引数":{},"戻り値":{},"副作用":{}}

    def test_order_and_cycle(self):
        # {"責務":{"test_order_and_cycle":"前後の関係を満たす順を返し、循環があれば例外にする"},"処理":["関係を満たす順を確かめる","循環で ValueError になることを確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        # 洗う → 切る → 煮る の順に並ぶこと（入力は逆順）
        steps = ["煮る", "切る", "洗う"]
        rel = [("洗う", "切る"), ("切る", "煮る")]
        self.assertEqual(step_order.order_steps(steps, rel), ["洗う", "切る", "煮る"])
        # 循環（A→B→A）は例外
        with self.assertRaises(ValueError):
            step_order.order_steps(["A", "B"], [("A", "B"), ("B", "A")])
        # 自分自身への関係も循環として例外
        with self.assertRaises(ValueError):
            step_order.order_steps(["A"], [("A", "A")])

    def test_input_order_kept_when_free(self):
        # {"責務":{"test_input_order_kept_when_free":"関係の無い作業は入力の並びを保つ"},"処理":["関係の無い作業の並びを確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        # 関係が無ければ入力の順がそのまま出る
        self.assertEqual(step_order.order_steps(["C", "A", "B"], []), ["C", "A", "B"])
        # 一部だけ関係があるときも、残りは入力の順を保つ
        self.assertEqual(
            step_order.order_steps(["C", "A", "B"], [("B", "A")]),
            ["C", "B", "A"],
        )

    def test_invalid_input_raises(self):
        # {"責務":{"test_invalid_input_raises":"不正な入力で ValueError になる"},"処理":["重複・未知の名前・型の誤りを確かめる"],"引数":{},"戻り値":{},"副作用":{}}
        with self.assertRaises(ValueError):
            step_order.order_steps(["A", "A"], [])
        with self.assertRaises(ValueError):
            step_order.order_steps(["A"], [("A", "Z")])
        with self.assertRaises(ValueError):
            step_order.order_steps(["A", "B"], [("A",)])
        with self.assertRaises(ValueError):
            step_order.order_steps("AB", [])


if __name__ == "__main__":
    unittest.main()
