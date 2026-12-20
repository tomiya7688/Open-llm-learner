"""wire_adaptive_halt.run の単体試験。

正常系、型の誤り、キー欠落、params が変化しないことを確かめる。
"""

import copy
import unittest

from adaptive_halt import should_halt
from wire_adaptive_halt import OP_NAME, run


class WireAdaptiveHaltTest(unittest.TestCase):
    # 試験の前に共通の入力を用意する。
    def setUp(self):
        self.params = {
            "deltas": [0.5, 0.2, 0.01],
            "threshold": 0.1,
            "min_steps": 2,
        }

    # 正常系: 戻り値が should_halt の結果と一致することを確かめる。
    def test_run_matches_should_halt(self):
        expected = should_halt(
            self.params["deltas"],
            self.params["threshold"],
            self.params["min_steps"],
        )
        self.assertEqual(run(self.params), expected)
        self.assertEqual(OP_NAME, "utility_adaptive_halt_op")

    # dict 以外の入力は TypeError になることを確かめる。
    def test_non_dict_raises_type_error(self):
        for bad in (None, [1, 2, 3], "deltas", 3.0):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    run(bad)

    # 必須キーが欠けていれば ValueError になることを確かめる。
    def test_missing_key_raises_value_error(self):
        for key in ("deltas", "threshold", "min_steps"):
            with self.subTest(missing=key):
                partial = {k: v for k, v in self.params.items() if k != key}
                with self.assertRaises(ValueError):
                    run(partial)

    # params が run の前後で変わらないことを確かめる。
    def test_params_are_not_modified(self):
        before = copy.deepcopy(self.params)
        run(self.params)
        self.assertEqual(self.params, before)


if __name__ == "__main__":
    unittest.main()
