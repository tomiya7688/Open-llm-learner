"""wire_eta の配信 op の試験です。"""

import unittest

from wire_eta import OP_NAME, run


class WireEtaTest(unittest.TestCase):
    # 試験の共通の前提を確かめる

    def test_op_name(self):
        # 配信 op の名前が仕様どおりか確かめる
        self.assertEqual(OP_NAME, "utility_eta_op")

    def test_basic_result(self):
        # 経過時間から残り秒数を求める正常系を確かめる
        # 4 ステップに 20 秒、残り 6 ステップなので 30 秒
        self.assertEqual(
            run({"done_steps": 4, "total_steps": 10, "elapsed_s": 20.0}),
            {"eta_seconds": 30.0},
        )

    def test_zero_done_returns_none(self):
        # 完了ステップが 0 なら None をそのまま返すか確かめる
        self.assertEqual(
            run({"done_steps": 0, "total_steps": 10, "elapsed_s": 0.0}),
            {"eta_seconds": None},
        )

    def test_all_done_returns_zero(self):
        # 全ステップ完了なら 0.0 を返すか確かめる
        self.assertEqual(
            run({"done_steps": 10, "total_steps": 10, "elapsed_s": 50}),
            {"eta_seconds": 0.0},
        )

    def test_result_matches_estimate_eta(self):
        # 配信 op の結果が純粋関数の結果と一致するか確かめる
        from eta_estimate import estimate_eta

        expected = estimate_eta(3, 7, 9.0)
        self.assertEqual(run({"done_steps": 3, "total_steps": 7, "elapsed_s": 9.0}), {"eta_seconds": expected})

    def test_params_not_dict_raises_type_error(self):
        # params が dict でなければ TypeError にするか確かめる
        with self.assertRaises(TypeError):
            run([("done_steps", 1), ("total_steps", 2), ("elapsed_s", 1.0)])
        with self.assertRaises(TypeError):
            run(None)

    def test_missing_required_key_raises_value_error(self):
        # 必須キーが一つでも欠ければ ValueError にするか確かめる
        with self.assertRaises(ValueError):
            run({"total_steps": 10, "elapsed_s": 1.0})
        with self.assertRaises(ValueError):
            run({"done_steps": 1, "elapsed_s": 1.0})
        with self.assertRaises(ValueError):
            run({"done_steps": 1, "total_steps": 10})

    def test_invalid_value_propagates_value_error(self):
        # done_steps が total_steps を超える誤りは ValueError のまま伝えるか確かめる
        with self.assertRaises(ValueError):
            run({"done_steps": 11, "total_steps": 10, "elapsed_s": 1.0})

    def test_bool_value_propagates_type_error(self):
        # bool は整数として扱わず TypeError のまま伝えるか確かめる
        with self.assertRaises(TypeError):
            run({"done_steps": True, "total_steps": 10, "elapsed_s": 1.0})


if __name__ == "__main__":
    unittest.main()
