#!/usr/bin/env python3
# Task 定義・Dataset Mapping・プリセット推薦の試験（U851）: 推薦の一致、一致が無い時の空、未知の種類の拒否、列の対応の付け替え、必須項目の欠落の拒否。
# {"責務":{"TaskMappingTest":"task_mapping の validate_task・map_dataset・recommend_presets が、決めた仕様どおりに動くことを確かめる"},
#  "処理":["推薦が種類の組の一致だけで決まり、一致が無ければ空になることを確かめる","未知の種類・必須項目の欠落・未知の項目を拒否することを確かめる","列の対応の付け替えと Contract の検査（欠け・型の違い）を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（一時フォルダは task_mapping が使って消す）"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import presets  # noqa: E402
import task_mapping  # noqa: E402
import trainer  # noqa: E402

CONTRACT = {
    "inputs": {"text": {"type": "string"}},
    "targets": {"label": {"type": "string"}},
}


class TaskMappingTest(unittest.TestCase):
    # {"責務":{"test_validate_accepts":"正しい Task を受け付け、同じ 3 項目の辞書を返すことを確かめる"},"引数":[],"戻り値":"なし","副作用":{}}
    def test_validate_accepts(self):
        task = {"name": "判断", "input_kind": "text", "output_kind": "label"}
        self.assertEqual(task_mapping.validate_task(task), task)

    # {"責務":{"test_recommend_matches_kind_pair":"種類の組が一致するプリセットだけを、プリセットの順に推薦することを確かめる"},"引数":[],"戻り値":"なし","副作用":{}}
    def test_recommend_matches_kind_pair(self):
        got = task_mapping.recommend_presets({"name": "検索", "input_kind": "text_pair", "output_kind": "ranking"})
        self.assertEqual(got, ["search-fast", "search-standard", "search-careful"])
        got = task_mapping.recommend_presets({"name": "判断", "input_kind": "text", "output_kind": "label"})
        self.assertEqual(got, ["classify-short", "game-help", "judgment-fast", "judgment-standard", "judgment-careful"])

    # {"責務":{"test_recommend_empty_when_no_match":"種類は正しいが一致するプリセットが無い時、推薦は空になることを確かめる"},"引数":[],"戻り値":"なし","副作用":{}}
    def test_recommend_empty_when_no_match(self):
        self.assertEqual(task_mapping.recommend_presets({"name": "画像説明", "input_kind": "image", "output_kind": "text"}), [])
        self.assertEqual(task_mapping.recommend_presets({"name": "画像生成", "input_kind": "text", "output_kind": "image"}), [])

    # {"責務":{"test_every_preset_has_kind":"全プリセットに種類の対応があり、種類の対応は既知の種類だけを使うことを確かめる"},"引数":[],"戻り値":"なし","副作用":{}}
    def test_every_preset_has_kind(self):
        ids = {p["id"] for p in presets.PRESETS}
        self.assertEqual(set(task_mapping.PRESET_KINDS), ids)
        for inp, out in task_mapping.PRESET_KINDS.values():
            self.assertIn(inp, task_mapping.INPUT_KINDS)
            self.assertIn(out, task_mapping.OUTPUT_KINDS)

    # {"責務":{"test_unknown_kind_rejected":"未知の入力・出力の種類を trainer.InputError で拒否することを確かめる"},"引数":[],"戻り値":"なし","副作用":{}}
    def test_unknown_kind_rejected(self):
        with self.assertRaises(trainer.InputError):
            task_mapping.validate_task({"name": "x", "input_kind": "video", "output_kind": "text"})
        with self.assertRaises(trainer.InputError):
            task_mapping.recommend_presets({"name": "x", "input_kind": "text", "output_kind": "sound"})

    # {"責務":{"test_missing_required_rejected":"必須項目の欠落・未知の項目・辞書でない入力を拒否することを確かめる"},"引数":[],"戻り値":"なし","副作用":{}}
    def test_missing_required_rejected(self):
        with self.assertRaises(trainer.InputError):
            task_mapping.validate_task({"name": "x", "input_kind": "text"})
        with self.assertRaises(trainer.InputError):
            task_mapping.validate_task({"name": " ", "input_kind": "text", "output_kind": "text"})
        with self.assertRaises(trainer.InputError):
            task_mapping.validate_task({"name": "x", "input_kind": "text", "output_kind": "text", "prompt": "y"})
        with self.assertRaises(trainer.InputError):
            task_mapping.validate_task(["text", "text"])

    # {"責務":{"test_map_renames_columns":"列名を mapping で選び直し、Contract の検査が通ることを確かめる"},"引数":[],"戻り値":"なし","副作用":{}}
    def test_map_renames_columns(self):
        rows = [{"q": "hi", "a": "yes"}, {"q": "bye", "a": "no"}]
        got = task_mapping.map_dataset(rows, {"q": "inputs.text", "a": "targets.label"}, CONTRACT)
        self.assertEqual(got["rows"], [{"text": "hi", "label": "yes"}, {"text": "bye", "label": "no"}])
        self.assertEqual(got["missing"], [])
        self.assertTrue(got["check"]["ok"])
        self.assertEqual(got["check"]["valid"], 2)

    # {"責務":{"test_map_reports_missing_and_types":"欠けた列と型に変換できない値を行番号で数え、型の違いを Contract の検査で報告することを確かめる"},"引数":[],"戻り値":"なし","副作用":{}}
    def test_map_reports_missing_and_types(self):
        contract = {"inputs": {"n": {"type": "number"}}, "targets": {"label": {"type": "string"}}}
        rows = [{"v": "1.5", "a": "ok"}, {"v": "x", "a": "ok"}, {"a": "ok"}]
        got = task_mapping.map_dataset(rows, {"v": {"to": "inputs.n", "as": "number"}, "a": "targets.label"}, contract)
        self.assertEqual(got["missing"], [3])
        self.assertEqual(got["bad_types"], [2])
        self.assertEqual(len(got["rows"]), 1)
        self.assertTrue(got["check"]["ok"])

    # {"責務":{"test_map_detects_uncovered_column":"Contract の列に対応が無い時、contract_check が誤りとして報告することを確かめる"},"引数":[],"戻り値":"なし","副作用":{}}
    def test_map_detects_uncovered_column(self):
        got = task_mapping.map_dataset([{"q": "hi"}], {"q": "inputs.text"}, CONTRACT)
        self.assertFalse(got["check"]["ok"])
        self.assertIn("列「label」がありません", got["check"]["errors"][0])

    # {"責務":{"test_map_rejects_bad_input":"宛先が Contract に無い・mapping が空・移せる行が無い時を trainer.InputError で拒否することを確かめる"},"引数":[],"戻り値":"なし","副作用":{}}
    def test_map_rejects_bad_input(self):
        with self.assertRaises(trainer.InputError):
            task_mapping.map_dataset([{"q": "hi"}], {"q": "inputs.other"}, CONTRACT)
        with self.assertRaises(trainer.InputError):
            task_mapping.map_dataset([{"q": "hi"}], {}, CONTRACT)
        with self.assertRaises(trainer.InputError):
            task_mapping.map_dataset([{"zz": "hi"}], {"q": "inputs.text"}, CONTRACT)


if __name__ == "__main__":
    unittest.main()
