"""bench_suite の単体試験。

実行: cd core/cmd/mods/train && python3 -m unittest test_bench_suite -q
"""

import unittest

import bench_suite as bs


class ValidateRecordTest(unittest.TestCase):
    # 正常な入力が正規化されたコピーとして返ることを確認する
    def test_happy_path_returns_normalized_copy(self):
        rec = {"task": " qa ", "metric": "accuracy", "value": 1}
        out = bs.validate_record(rec)
        self.assertEqual(out, {"task": "qa", "metric": "accuracy", "value": 1.0})
        self.assertIsInstance(out["value"], float)
        # 元の dict は変更されないこと
        self.assertEqual(rec["task"], " qa ")

    # dict 以外は TypeError になることを確認する
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            bs.validate_record(["qa", "accuracy", 1.0])

    # task が無い・空・非文字列の場合に ValueError になることを確認する
    def test_bad_task_raises(self):
        for task in [None, "", "   ", 3]:
            with self.subTest(task=task):
                with self.assertRaises(ValueError):
                    bs.validate_record({"task": task, "metric": "accuracy", "value": 0.5})

    # 未知の指標・非文字列の指標が ValueError になることを確認する
    def test_bad_metric_raises(self):
        for metric in ["f1", None, ["accuracy"]]:
            with self.subTest(metric=metric):
                with self.assertRaises(ValueError):
                    bs.validate_record({"task": "qa", "metric": metric, "value": 0.5})

    # bool・文字列・欠損の value が ValueError になることを確認する
    def test_bad_value_type_raises(self):
        for value in [True, False, "0.5", None]:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    bs.validate_record({"task": "qa", "metric": "bleu", "value": value})

    # NaN と無限大が ValueError になることを確認する
    def test_non_finite_value_raises(self):
        for value in [float("nan"), float("inf"), float("-inf")]:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    bs.validate_record({"task": "qa", "metric": "perplexity", "value": value})


class SummarizeTest(unittest.TestCase):
    # 大きいほど良い指標で平均・件数・最良（最大）が求まることを確認する
    def test_higher_metric_mean_n_best(self):
        records = [
            {"task": "qa", "metric": "accuracy", "value": 0.2},
            {"task": "qa", "metric": "accuracy", "value": 0.6},
            {"task": "qa", "metric": "accuracy", "value": 0.4},
        ]
        s = bs.summarize(records)
        self.assertEqual(s["qa"]["accuracy"]["n"], 3)
        self.assertAlmostEqual(s["qa"]["accuracy"]["mean"], 0.4)
        self.assertAlmostEqual(s["qa"]["accuracy"]["best"], 0.6)

    # 小さいほど良い指標で最良（最小）が選ばれることを確認する
    def test_lower_metric_best_is_min(self):
        records = [
            {"task": "lm", "metric": "perplexity", "value": 12.0},
            {"task": "lm", "metric": "perplexity", "value": 8.0},
            {"task": "lm", "metric": "perplexity", "value": 10.0},
        ]
        s = bs.summarize(records)
        self.assertEqual(s["lm"]["perplexity"]["n"], 3)
        self.assertAlmostEqual(s["lm"]["perplexity"]["mean"], 10.0)
        self.assertAlmostEqual(s["lm"]["perplexity"]["best"], 8.0)

    # タスクと指標が別々に集計されることを確認する
    def test_groups_by_task_and_metric(self):
        records = [
            {"task": "qa", "metric": "accuracy", "value": 0.5},
            {"task": "mt", "metric": "bleu", "value": 20.0},
            {"task": "lm", "metric": "perplexity", "value": 9.0},
        ]
        s = bs.summarize(records)
        self.assertEqual(set(s), {"qa", "mt", "lm"})
        self.assertEqual(set(s["mt"]), {"bleu"})
        self.assertEqual(s["mt"]["bleu"]["n"], 1)

    # 空リストは ValueError になることを確認する
    def test_empty_list_raises(self):
        with self.assertRaises(ValueError):
            bs.summarize([])

    # 不正なレコードが混ざると集計が失敗することを確認する
    def test_invalid_record_in_list_raises(self):
        with self.assertRaises(ValueError):
            bs.summarize([{"task": "qa", "metric": "f1", "value": 0.1}])


class BetterTest(unittest.TestCase):
    # 向きが higher の指標で大きい方が良いと判定されることを確認する
    def test_higher_direction(self):
        self.assertTrue(bs.better("accuracy", 0.7, 0.5))
        self.assertFalse(bs.better("accuracy", 0.5, 0.7))
        # 同値は厳密に良くないので False
        self.assertFalse(bs.better("bleu", 0.3, 0.3))

    # 向きが lower の指標で小さい方が良いと判定されることを確認する
    def test_lower_direction(self):
        self.assertTrue(bs.better("perplexity", 8.0, 10.0))
        self.assertFalse(bs.better("perplexity", 10.0, 8.0))
        self.assertFalse(bs.better("perplexity", 9.0, 9.0))

    # 未知の指標は ValueError になることを確認する
    def test_unknown_metric_raises(self):
        with self.assertRaises(ValueError):
            bs.better("f1", 0.5, 0.4)


class ToMarkdownTableTest(unittest.TestCase):
    # 見出し行と列名が仕様どおりであることを確認する
    def test_header_line(self):
        s = bs.summarize([{"task": "qa", "metric": "accuracy", "value": 0.5}])
        lines = bs.to_markdown_table(s).splitlines()
        self.assertEqual(lines[0], "| タスク | 指標 | 平均 | 件数 | 最良 |")
        self.assertEqual(lines[1], "|---|---|---|---|---|")

    # 行の内容が4桁丸めで出力され、タスク・指標の順に並ぶことを確認する
    def test_rows_sorted_and_rounded(self):
        records = [
            {"task": "qa", "metric": "accuracy", "value": 1 / 3},
            {"task": "lm", "metric": "perplexity", "value": 10.0},
            {"task": "lm", "metric": "bleu", "value": 2.0},
        ]
        lines = bs.to_markdown_table(bs.summarize(records)).splitlines()
        self.assertEqual(lines[2], "| lm | bleu | 2.0000 | 1 | 2.0000 |")
        self.assertEqual(lines[3], "| lm | perplexity | 10.0000 | 1 | 10.0000 |")
        self.assertEqual(lines[4], "| qa | accuracy | 0.3333 | 1 | 0.3333 |")
        self.assertEqual(len(lines), 5)

    # タスク名の | がエスケープされることを確認する
    def test_pipe_in_task_is_escaped(self):
        s = bs.summarize([{"task": "a|b", "metric": "accuracy", "value": 0.9}])
        row = bs.to_markdown_table(s).splitlines()[2]
        self.assertTrue(row.startswith("| a\\|b | accuracy |"))


if __name__ == "__main__":
    unittest.main()
