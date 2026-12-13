# 合成処理の成果物（pipeline.json）の保存・読込みの試験。往復の一致と、各拒否を確かめる。
# {"責務":{"module":"save_composite・load_composite・composite_run(model_dir) の正常系と拒否を確かめる"},
#  "処理":["小さな規則と BM25 索引を作る","保存→読込み→実行が直接実行と一致することを確かめる","壊れた成果物と不正な spec の拒否を確かめる"]}
import json
import os
import tempfile
import unittest

import composite
from test_composite import _fixture


class CompositeArtifactTest(unittest.TestCase):
    def _spec(self):
        rule_dir, idx = _fixture()
        return {"stages": [
            {"kind": "rule", "model_dir": rule_dir, "reply": "こんにちは"},
            {"kind": "bm25", "index_dir": idx, "k": 2},
            {"kind": "template", "template": "Q={query} N={count} A={top}"},
        ]}

    def test_roundtrip_same_result(self):
        spec = self._spec()
        out_dir = os.path.join(tempfile.mkdtemp(), "art")
        composite.save_composite(out_dir, spec)
        with open(os.path.join(out_dir, "pipeline.json"), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["format_version"], composite.FORMAT_VERSION)
        loaded = composite.load_composite(out_dir)
        self.assertEqual([st["kind"] for st in loaded["stages"]], [st["kind"] for st in spec["stages"]])
        direct = composite.run_composite(spec, "car engine")
        self.assertEqual(composite.composite_run({"model_dir": out_dir, "query": "car engine"}), direct)

    def test_rejections(self):
        spec = self._spec()
        d = tempfile.mkdtemp()
        with self.assertRaises(ValueError):  # pipeline.json が無い
            composite.load_composite(d)
        with self.assertRaises(ValueError):  # spec も model_dir も無い
            composite.composite_run({"query": "q"})
        path = os.path.join(d, "pipeline.json")
        with open(path, "w", encoding="utf-8") as f:
            f.write("{broken")
        with self.assertRaises(ValueError):  # JSON が壊れている
            composite.load_composite(d)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"format_version": 99, "spec": spec}, f)
        with self.assertRaises(ValueError):  # 版が違う
            composite.load_composite(d)
        missing = {"stages": [{"kind": "bm25", "index_dir": os.path.join(d, "none")}]}
        with self.assertRaises(ValueError):  # 存在しない部品
            composite.save_composite(os.path.join(d, "o1"), missing)
        loop = {"stages": [{"kind": "template", "template": "x", "id": "a", "ref": "a"}]}
        with self.assertRaises(ValueError):  # 自分自身への参照
            composite.save_composite(os.path.join(d, "o2"), loop)
        with self.assertRaises(ValueError):  # 空の段
            composite.save_composite(os.path.join(d, "o3"), {"stages": []})
        # 保存済みでも、後から部品が消えれば読込みで拒否する
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"format_version": composite.FORMAT_VERSION, "spec": missing}, f)
        with self.assertRaises(ValueError):
            composite.load_composite(d)


if __name__ == "__main__":
    unittest.main()
