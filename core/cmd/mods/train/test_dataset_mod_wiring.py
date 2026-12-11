#!/usr/bin/env python3
# Dataset MOD の操作（mods/official.dataset/mod.json の provides）と、実装の関数の配線の試験（U361）。各操作の capability に対応する関数を import して、callable であることを確かめる。trainer.py の OPS 辞書は重いので読まない。一時フォルダは使わない。
# {"責務":{"DatasetModWiringTest":"mod.json の各 capability が、実在する callable な関数に配線されていることを確かめる"},
#  "処理":["mod.json を読む","操作ごとに、対応する（モジュール, 関数）を import する","関数が callable であることを確かめる","capability が dataset.<操作名> であることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"読むだけ（一時フォルダは使わない）"}}
import importlib
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
MOD = HERE.parents[3] / "mods" / "official.dataset" / "mod.json"
sys.path.insert(0, str(HERE))

# 操作名 -> (モジュール名, 関数名)。mod.json の既存の記述に対応する
WIRING = {
    "open": ("datasets", "open_dataset"),
    "preflight": ("datasets", "preflight_folder"),
    "map": ("dataset_map", "dataset_map"),
    "split_check": ("split_check", "split_check"),
}


class DatasetModWiringTest(unittest.TestCase):
    # {"責務":{"DatasetModWiringTest":"mod.json の操作と、実装の関数の配線の試験"},"処理":["mod.json を読んで各操作を試す"],"引数":[],"戻り値":[],"副作用":{}}

    def setUp(self):
        # mod.json を読み込んで、provides を保持する
        self.provides = json.loads(MOD.read_text(encoding="utf-8"))["provides"]

    def test_operations_match_wiring_table(self):
        # 宣言された操作と、配線の表の操作が一致することを確かめる
        self.assertEqual(set(self.provides), set(WIRING))

    def test_capability_names_follow_operation(self):
        # capability は dataset.<操作名> の形であることを確かめる
        for op, spec in self.provides.items():
            self.assertEqual(spec["capability"], f"dataset.{op}", op)

    def test_each_capability_maps_to_callable(self):
        # 各操作の（モジュール, 関数）を import し、関数が callable であることを確かめる
        for op, (module_name, func_name) in WIRING.items():
            with self.subTest(op=op):
                module = importlib.import_module(module_name)
                func = getattr(module, func_name, None)
                self.assertIsNotNone(func, f"{module_name}.{func_name} がありません")
                self.assertTrue(callable(func), f"{module_name}.{func_name} は callable ではありません")


if __name__ == "__main__":
    unittest.main()
