# 埋め込み検索の npy 保存の試験。保存・読み戻しの一致と、不一致・壊れたファイルの拒否を確かめる。
# {"責務":{"module":"embed.npy の保存と読み戻し、形状・版の検査、既存 embed.json 経路の不変を確かめる"},
#  "処理":["npy 指定で embed.npy が書かれるか","json と npy で検索結果が同じか","形状違い・壊れた・pickle・版違いを拒否するか"]}
import json
import os
import tempfile
import unittest

import numpy as np

import embed_search

DOCS = [{"id": "d%d" % i, "text": "sample text number %d about topic %d" % (i, i % 3)} for i in range(12)]


def _build(npy=True):
    d = tempfile.mkdtemp()
    p = os.path.join(d, "docs.jsonl")
    with open(p, "w", encoding="utf-8") as f:
        f.write("".join(json.dumps(r) + "\n" for r in DOCS))
    out = os.path.join(d, "model")
    res = embed_search.embed_build({"dataset": p, "out_dir": out, "dim": 32, "npy": npy})
    return out, res


class EmbedSearchNpyTest(unittest.TestCase):
    def test_default_build_writes_no_npy(self):
        out, res = _build(npy=False)
        self.assertNotIn("npy", res)
        self.assertFalse(os.path.exists(os.path.join(out, "embed.npy")))
        self.assertTrue(os.path.exists(os.path.join(out, "embed.json")))

    def test_npy_roundtrip_matches_json(self):
        out, res = _build()
        self.assertEqual(res["npy"], "embed.npy")
        arr = np.load(os.path.join(out, "embed.npy"), allow_pickle=False)
        self.assertEqual(arr.shape, (12, 32))
        self.assertEqual(embed_search.load_npy(out), json.load(open(os.path.join(out, "embed.json")))["vectors"])
        a = embed_search.embed_search({"model_dir": out, "query": "topic 1", "k": 5})
        b = embed_search.embed_search({"model_dir": out, "query": "topic 1", "k": 5, "source": "npy"})
        self.assertEqual(a, b)

    def test_shape_mismatch_rejected(self):
        out, _ = _build()
        np.save(os.path.join(out, "embed.npy"), np.zeros((11, 32)), allow_pickle=False)
        with self.assertRaises(ValueError):
            embed_search.load_npy(out)
        np.save(os.path.join(out, "embed.npy"), np.zeros((12, 31)), allow_pickle=False)
        with self.assertRaises(ValueError):
            embed_search.load_npy(out)

    def test_wrong_rank_dtype_and_nan_rejected(self):
        out, _ = _build()
        path = os.path.join(out, "embed.npy")
        for bad in (np.zeros(12 * 32), np.zeros((12, 32), dtype=np.float32), np.full((12, 32), np.nan)):
            np.save(path, bad, allow_pickle=False)
            with self.assertRaises(ValueError):
                embed_search.load_npy(out)

    def test_corrupt_and_missing_rejected(self):
        out, _ = _build()
        path = os.path.join(out, "embed.npy")
        with open(path, "wb") as f:
            f.write(b"not a npy file")
        with self.assertRaises(ValueError):
            embed_search.load_npy(out)
        os.remove(path)
        with self.assertRaises(ValueError):
            embed_search.load_npy(out)

    def test_truncated_file_rejected(self):
        out, _ = _build()
        path = os.path.join(out, "embed.npy")
        data = open(path, "rb").read()
        with open(path, "wb") as f:
            f.write(data[:len(data) // 2])
        with self.assertRaises(ValueError):
            embed_search.load_npy(out)

    def test_pickle_object_array_rejected(self):
        out, _ = _build()
        np.save(os.path.join(out, "embed.npy"), np.array([{"a": 1}] * 3, dtype=object), allow_pickle=True)
        with self.assertRaises(ValueError):
            embed_search.load_npy(out)

    def test_version_mismatch_rejected(self):
        out, _ = _build()
        p = os.path.join(out, "embed.json")
        doc = json.load(open(p))
        doc["version"] = "99"
        json.dump(doc, open(p, "w"))
        with self.assertRaises(ValueError):
            embed_search.load_npy(out)

    def test_invalid_source_rejected(self):
        out, _ = _build()
        with self.assertRaises(ValueError):
            embed_search.embed_search({"model_dir": out, "query": "x", "source": "bin"})


if __name__ == "__main__":
    unittest.main()
