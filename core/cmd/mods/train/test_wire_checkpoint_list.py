"""wire_checkpoint_list.run の正常系・必須キーの欠落・dict でない入力を確かめる試験です。"""

import unittest

from wire_checkpoint_list import OP_NAME, run


class WireCheckpointListTest(unittest.TestCase):
    # 正常系：容量の大きい順、同じ大きさは名前の昇順に並ぶことを確かめる
    def test_run_returns_sorted_checkpoints(self):
        result = run({"sizes": {"b": 10, "a": 10, "c": 30}})
        self.assertEqual(
            result,
            {
                "checkpoints": [
                    {"name": "c", "size": 30},
                    {"name": "a", "size": 10},
                    {"name": "b", "size": 10},
                ]
            },
        )

    # 正常系：空の辞書なら空の一覧を返すことを確かめる
    def test_run_empty_sizes_returns_empty_list(self):
        self.assertEqual(run({"sizes": {}}), {"checkpoints": []})

    # 正常系：op 名の定数を確かめる
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_checkpoint_list_op")

    # 必須キーの欠落：sizes が無ければ ValueError になることを確かめる
    def test_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # 必須キーの欠落：別のキーだけでは ValueError になることを確かめる
    def test_unrelated_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"other": 1})

    # dict でない入力：None・list・str のいずれも TypeError になることを確かめる
    def test_non_dict_params_raise_type_error(self):
        for bad in (None, [("sizes", {})], "sizes"):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    run(bad)

    # 公開関数由来の検査：容量が bool のときは ValueError をそのまま伝えることを確かめる
    def test_invalid_size_propagates_value_error(self):
        with self.assertRaises(ValueError):
            run({"sizes": {"a": True}})


if __name__ == "__main__":
    unittest.main()
