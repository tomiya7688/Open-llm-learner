# 合成処理の成果物への部品の同梱（U813）の試験。
# {"責務":{"module":"save_composite の同梱と相対パス、load_composite の相対パス解決と拒否を確かめる"}}
import json
import os
import shutil
import tempfile
import unittest

import composite
from test_composite import _fixture


class CompositeBundleTest(unittest.TestCase):
    def _save(self):
        rule_dir, idx = _fixture()
        spec = {"stages": [
            {"kind": "rule", "model_dir": rule_dir, "reply": "こんにちは"},
            {"kind": "bm25", "index_dir": idx, "k": 2},
            {"kind": "template", "template": "A={top}"},
        ]}
        out_dir = os.path.join(tempfile.mkdtemp(), "art")
        composite.save_composite(out_dir, spec)
        return spec, out_dir, rule_dir, idx

    def _raw(self, out_dir):
        with open(os.path.join(out_dir, "pipeline.json"), encoding="utf-8") as f:
            return json.load(f)

    def test_paths_are_relative_and_copied(self):
        _, out_dir, _, _ = self._save()
        for st in self._raw(out_dir)["spec"]["stages"][:2]:
            key = composite.PART_KEYS[st["kind"]]
            self.assertFalse(os.path.isabs(st[key]))
            self.assertTrue(os.path.isdir(os.path.join(out_dir, st[key])))

    def test_works_after_originals_removed(self):
        spec, out_dir, rule_dir, idx = self._save()
        direct = composite.run_composite(spec, "car engine")
        shutil.rmtree(rule_dir)
        shutil.rmtree(idx)
        self.assertEqual(composite.composite_run({"model_dir": out_dir, "query": "car engine"}), direct)

    def test_rejects_dotdot_and_escape(self):
        _, out_dir, _, _ = self._save()
        doc = self._raw(out_dir)
        for bad in ("../outside", "parts/../../x", "a/.."):
            doc["spec"]["stages"][1]["index_dir"] = bad
            with open(os.path.join(out_dir, "pipeline.json"), "w", encoding="utf-8") as f:
                json.dump(doc, f)
            with self.assertRaises(ValueError):
                composite.load_composite(out_dir)

    def test_absolute_path_still_loads(self):
        rule_dir, idx = _fixture()
        d = tempfile.mkdtemp()
        spec = {"stages": [{"kind": "bm25", "index_dir": idx, "k": 1}]}
        with open(os.path.join(d, "pipeline.json"), "w", encoding="utf-8") as f:
            json.dump({"format_version": composite.FORMAT_VERSION, "spec": spec}, f)
        self.assertEqual(composite.load_composite(d), spec)


if __name__ == "__main__":
    unittest.main()
