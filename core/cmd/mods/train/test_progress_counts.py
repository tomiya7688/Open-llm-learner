# 進み具合の補助関数（progress_snapshot）と、ranker_evaluate の進捗通知の試験。入力の誤りの拒否、割合の値、1 問ごとの通知を確かめる。
# {"責務":{"module":"progress_snapshot の検査と割合、ranker_evaluate の progress 呼び出しを確かめる"},
#  "処理":["不正な件数（非整数・負数・bool・done が total 超過）を拒否するか確かめる","割合が 0.0 から 1.0 の正しい値になるか確かめる","ranker_evaluate が問いごとに progress を呼び、既定の戻り値が変わらないか確かめる"]}
import os
import tempfile
import unittest

import progress_counts
import ranker

PAIRS = [
    "猫の餌 は何\t天気予報\t0",
    "猫の餌 は何\t猫の餌の種類\t1",
    "犬の散歩 コース\t犬の散歩道\t1",
    "犬の散歩 コース\t株価\t0",
    "株価 の 推移\t株価の推移表\t1",
    "株価 の 推移\t猫の餌\t0",
]


def _data(lines):
    d = tempfile.mkdtemp()
    path = os.path.join(d, "pairs.tsv")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return path


class ProgressSnapshotValidationTest(unittest.TestCase):
    # 不正な入力は ValueError で拒否する
    def test_rejects_non_int(self):
        with self.assertRaises(ValueError):
            progress_counts.progress_snapshot(1.0, 2)
        with self.assertRaises(ValueError):
            progress_counts.progress_snapshot(1, "2")

    def test_rejects_bool(self):
        with self.assertRaises(ValueError):
            progress_counts.progress_snapshot(True, 2)

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            progress_counts.progress_snapshot(-1, 2)
        with self.assertRaises(ValueError):
            progress_counts.progress_snapshot(0, -2)

    def test_rejects_done_over_total(self):
        with self.assertRaises(ValueError):
            progress_counts.progress_snapshot(3, 2)

    def test_error_messages_are_japanese(self):
        with self.assertRaises(ValueError) as cm:
            progress_counts.progress_snapshot(3, 2)
        self.assertIn("以下", str(cm.exception))


class ProgressSnapshotValueTest(unittest.TestCase):
    # 割合と件数の値を確かめる
    def test_fraction_values(self):
        self.assertEqual(progress_counts.progress_snapshot(1, 4),
                         {"done": 1, "total": 4, "fraction": 0.25})
        self.assertEqual(progress_counts.progress_snapshot(4, 4)["fraction"], 1.0)

    def test_zero_total_gives_zero_fraction(self):
        self.assertEqual(progress_counts.progress_snapshot(0, 0)["fraction"], 0.0)

    def test_fraction_is_float_in_range(self):
        snap = progress_counts.progress_snapshot(2, 3)
        self.assertIsInstance(snap["fraction"], float)
        self.assertTrue(0.0 <= snap["fraction"] <= 1.0)


class RankerEvaluateProgressTest(unittest.TestCase):
    # ranker_evaluate が問いごとに progress を呼ぶことと、既定の戻り値を確かめる
    def _train(self):
        d = tempfile.mkdtemp()
        out = os.path.join(d, "model")
        ranker.ranker_train({"dataset": _data(PAIRS), "out_dir": out, "epochs": 30, "lr": 0.5})
        return out

    def test_callback_called_once_per_query(self):
        out = self._train()
        seen = []
        ranker.ranker_evaluate({"model_dir": out, "dataset": _data(PAIRS)}, progress=seen.append)
        # 問いは 3 件（猫・犬・株）なので、通知も 3 回
        self.assertEqual(len(seen), 3)
        self.assertEqual([s["done"] for s in seen], [1, 2, 3])
        self.assertEqual(seen[-1], {"done": 3, "total": 3, "fraction": 1.0})

    def test_default_return_unchanged_with_callback(self):
        out = self._train()
        path = _data(PAIRS)
        plain = ranker.ranker_evaluate({"model_dir": out, "dataset": path})
        with_cb = ranker.ranker_evaluate({"model_dir": out, "dataset": path}, progress=lambda s: None)
        self.assertEqual(plain, with_cb)
        self.assertEqual(set(plain.keys()), {"queries", "top1_accuracy"})

    def test_no_callback_by_default(self):
        out = self._train()
        # progress を省略しても例外にならず、既存の戻り値の形を保つ
        res = ranker.ranker_evaluate({"model_dir": out, "dataset": _data(PAIRS)})
        self.assertEqual(res["queries"], 3)


if __name__ == "__main__":
    unittest.main()
