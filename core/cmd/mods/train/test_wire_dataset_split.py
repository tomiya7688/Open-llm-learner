# wire_dataset_split の操作（run）の試験。
# {"責務":{"module":"run の成功・失敗の振る舞いと OP_NAME を確かめる"},
#  "処理":["OP_NAME を確かめる","ratios だけ・units つきの呼び出しを確かめる","不正な入力を確かめる","params が書き換わらないことを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import copy
import unittest

from wire_dataset_split import OP_NAME, run


class WireDatasetSplitTest(unittest.TestCase):
    # 操作名が仕様どおりであることを確かめる
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_dataset_split_op")

    # ratios だけの呼び出しは分割を作らず ok だけ返すことを確かめる
    def test_ratios_only_returns_ok(self):
        self.assertEqual(run({"ratios": (0.8, 0.1, 0.1)}), {"ok": True})

    # units を渡すと split を含み、三つの分割に全行が入ることを確かめる
    def test_units_returns_split(self):
        units = [f"row{i}" for i in range(10)]
        out = run({"ratios": (0.8, 0.1, 0.1), "units": units})
        self.assertTrue(out["ok"])
        self.assertIn("split", out)
        split = out["split"]
        self.assertEqual(set(split), {"train", "validation", "test"})
        all_rows = split["train"] + split["validation"] + split["test"]
        self.assertEqual(sorted(all_rows), sorted(units))

    # dict 以外の入力は TypeError になることを確かめる
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            run(["ratios", (1, 1, 1)])
        with self.assertRaises(TypeError):
            run(None)

    # ratios が無ければ ValueError になることを確かめる
    def test_missing_ratios_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"units": ["a", "b"]})

    # 不正な割合（負・要素数違い・合計 0）は ValueError になることを確かめる
    def test_invalid_ratio_raises_value_error(self):
        for bad in [(-0.1, 0.6, 0.5), (0.5, 0.5), (0, 0, 0)]:
            with self.subTest(ratios=bad):
                with self.assertRaises(ValueError):
                    run({"ratios": bad, "units": ["a", "b", "c"]})

    # 呼び出し前後で params が変わらないことを確かめる
    def test_input_not_mutated(self):
        params = {"ratios": [0.7, 0.2, 0.1], "units": [f"u{i}" for i in range(20)], "seed": 3}
        before = copy.deepcopy(params)
        run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
