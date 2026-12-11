#!/usr/bin/env python3
# Dataset MOD の宣言（mods/official.dataset/mod.json）の試験。実ファイルは読むだけで書かない。
# {"責務":{"DatasetModManifestTest":"宣言の形と、宣言した操作に対応する実在の関数を確かめる"},
#  "処理":["JSON として読む","必須キーと id を確かめる","capability の接頭辞を確かめる","操作に対応する関数の定義があることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"読むだけ"}}
import json
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
MOD = HERE.parents[3] / "mods" / "official.dataset" / "mod.json"

# 操作名 -> (実装ファイル, 関数名)
IMPLS = {
    "open": ("datasets.py", "open_dataset"),
    "preflight": ("datasets.py", "preflight_folder"),
    "map": ("dataset_map.py", "dataset_map"),
    "split_check": ("split_check.py", "split_check"),
}


class DatasetModManifestTest(unittest.TestCase):
    def setUp(self):
        self.mod = json.loads(MOD.read_text(encoding="utf-8"))

    def test_required_keys_and_id(self):
        for key in ("format", "format_version", "id", "provides", "permissions"):
            self.assertIn(key, self.mod)
        self.assertEqual(self.mod["id"], "official.dataset")
        self.assertEqual(self.mod["format"], "open-llm-learner.mod")

    def test_capabilities_prefix(self):
        for op, spec in self.mod["provides"].items():
            self.assertTrue(spec["capability"].startswith("dataset."), op)

    def test_every_operation_has_real_function(self):
        self.assertEqual(set(self.mod["provides"]), set(IMPLS))
        for op, (fname, func) in IMPLS.items():
            src = (HERE / fname).read_text(encoding="utf-8")
            self.assertIn(f"def {func}(", src, f"{op}: {fname}")


if __name__ == "__main__":
    unittest.main()
