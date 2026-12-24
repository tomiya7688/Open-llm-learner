"""wire_task_mapping.run と assist_ops_task.OPS の単体試験。

三つの action（validate・recommend・map）の正常系、params の型の誤り、action と必須キーの欠落、
配信の鍵（utility_dataset_mapping）が trainer.OPS に登録されることを確かめる。
試験はネットワークと学習の状態には触れない（map は一時フォルダを使うだけ）。
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import trainer  # noqa: E402
import assist_ops_task  # noqa: E402
from wire_task_mapping import OP_NAME, run  # noqa: E402

CONTRACT = {
    "inputs": {"text": {"type": "string"}},
    "targets": {"label": {"type": "string"}},
}
TASK = {"name": "分類", "input_kind": "text", "output_kind": "label"}


class WireTaskMappingTest(unittest.TestCase):
    # 操作の名前が規格どおりで、配信の鍵として登録されていることを確かめる
    def test_op_name_registered(self):
        self.assertEqual(OP_NAME, "utility_dataset_mapping")
        self.assertIn(OP_NAME, assist_ops_task.OPS)

    # validate は正規化した Task を返す
    def test_validate_returns_normalized_task(self):
        got = run({"action": "validate", "task": TASK})
        self.assertEqual(got, {"result": TASK})

    # recommend は種類の一致するプリセットの id を一覧で返す（一致が無ければ空）
    def test_recommend_returns_preset_ids(self):
        got = run({"action": "recommend", "task": TASK})
        self.assertIsInstance(got["result"]["presets"], list)
        self.assertIn("classify-short", got["result"]["presets"])
        none = run({"action": "recommend", "task": {"name": "x", "input_kind": "image", "output_kind": "image"}})
        self.assertEqual(none["result"]["presets"], [])

    # map は移した行と Contract の検査の結果を返す
    def test_map_moves_rows_and_checks_contract(self):
        rows = [{"q": "hi", "a": "yes"}, {"q": "bye", "a": "no"}]
        got = run({"action": "map", "rows": rows, "mapping": {"q": "inputs.text", "a": "targets.label"}, "contract": CONTRACT})
        self.assertEqual(got["result"]["rows"], [{"text": "hi", "label": "yes"}, {"text": "bye", "label": "no"}])
        self.assertTrue(got["result"]["check"]["ok"])

    # params が dict でない時は TypeError
    def test_non_dict_params_is_type_error(self):
        with self.assertRaises(TypeError):
            run(["validate"])

    # 未知の action と必須キーの欠落は ValueError
    def test_unknown_action_and_missing_key_are_value_errors(self):
        with self.assertRaises(ValueError):
            run({"action": "delete", "task": TASK})
        with self.assertRaises(ValueError):
            run({"action": "map", "rows": [], "mapping": {}})

    # 配信の op は検査の誤りを trainer.InputError にして投げる
    def test_wrapped_op_raises_input_error(self):
        with self.assertRaises(trainer.InputError):
            assist_ops_task.OPS[OP_NAME]({"action": "validate", "task": {"name": "x"}})


if __name__ == "__main__":
    unittest.main()
