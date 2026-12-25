# assist_ops_issue_c の試験。3 件の操作の規格（dict の入力・dict の出力・型と欠落の誤り）と、登録の名前を確かめる
import unittest

import assist_ops_issue_c


class TestIssueCOpsRegistry(unittest.TestCase):
    # {"責務":"登録の名前が固定の 3 件であることを確かめる","処理":["OPS の鍵を並べて比べる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_names_are_fixed(self):
        self.assertEqual(
            sorted(assist_ops_issue_c.OPS.keys()),
            sorted([
                "utility_op_chain",
                "utility_preset_hw",
                "utility_logic_gate",
            ]),
        )


class TestOpChainOp(unittest.TestCase):
    # {"責務":"演算の連結操作の規格を確かめる","処理":["正しい連結で結果が返ることを確かめる","型の不一致と未登録の名前で結果が None になることを確かめる","dict 以外と欠落の誤りを確かめる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_happy_path(self):
        out = assist_ops_issue_c.run_op_chain({"names": ["split", "count", "double"], "value": "a b c"})
        self.assertEqual(out, {"errors": [], "result": 6})

    def test_type_mismatch_gives_errors_and_none(self):
        out = assist_ops_issue_c.run_op_chain({"names": ["count", "split"], "value": "a b"})
        self.assertEqual(len(out["errors"]), 1)
        self.assertIsNone(out["result"])

    def test_unknown_name_gives_error(self):
        out = assist_ops_issue_c.run_op_chain({"names": ["split", "nope"], "value": "a"})
        self.assertTrue(any("未登録" in e for e in out["errors"]))
        self.assertIsNone(out["result"])

    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            assist_ops_issue_c.run_op_chain(["split"])

    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_c.run_op_chain({"names": ["split"]})
        with self.assertRaises(ValueError):
            assist_ops_issue_c.run_op_chain({"value": "a"})


class TestPresetHwOp(unittest.TestCase):
    # {"責務":"ハードウェア推薦の操作の規格を確かめる","処理":["正しい入力で推薦の dict が返ることを確かめる","dict 以外と欠落と不正な目的の誤りを確かめる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_happy_path_returns_recommend_dict(self):
        out = assist_ops_issue_c.run_preset_hw({"ram_gb": 32, "vram_gb": 24, "goal": "train_small"})
        expected = preset_recommend_hw_recommend(32, 24, "train_small")
        self.assertEqual(out, expected)
        self.assertIn("preset", out)
        self.assertIn("reason", out)
        self.assertIn("warnings", out)

    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            assist_ops_issue_c.run_preset_hw("32,24,train_small")

    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_c.run_preset_hw({"ram_gb": 32, "vram_gb": 24})

    def test_unknown_goal_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_c.run_preset_hw({"ram_gb": 32, "vram_gb": 24, "goal": "no_such_goal"})


class TestLogicGateOp(unittest.TestCase):
    # {"責務":"論理ゲートネットの操作の規格を確かめる","処理":["正しい入力で出力の 0/1 リストが返ることを確かめる","同じ seed なら同じ出力になることを確かめる","dict 以外・欠落・不正なビットの誤りを確かめる"],"引数":{},"戻り値":"なし","エラー":"不一致は AssertionError"}
    def test_happy_path_returns_output(self):
        params = {"n_inputs": 2, "layers": [["AND"]], "seed": 0, "bits": [1, 1]}
        out = assist_ops_issue_c.run_logic_gate(params)
        self.assertEqual(set(out.keys()), {"output"})
        self.assertEqual(len(out["output"]), 1)
        self.assertIn(out["output"][0], (0, 1))

    def test_same_seed_gives_same_output(self):
        params = {"n_inputs": 3, "layers": [["XOR", "OR"], ["AND"]], "seed": 7, "bits": [1, 0, 1]}
        self.assertEqual(
            assist_ops_issue_c.run_logic_gate(params),
            assist_ops_issue_c.run_logic_gate(dict(params)),
        )

    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            assist_ops_issue_c.run_logic_gate([1, 0])

    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_c.run_logic_gate({"n_inputs": 2, "layers": [["AND"]], "seed": 0})

    def test_invalid_bit_raises_value_error(self):
        with self.assertRaises(ValueError):
            assist_ops_issue_c.run_logic_gate(
                {"n_inputs": 2, "layers": [["AND"]], "seed": 0, "bits": [1, 2]}
            )


# 推薦の期待値を元モジュールから直接求める（比較用）
def preset_recommend_hw_recommend(ram_gb, vram_gb, goal):
    import preset_recommend_hw
    return preset_recommend_hw.recommend(ram_gb, vram_gb, goal)


if __name__ == "__main__":
    unittest.main()
