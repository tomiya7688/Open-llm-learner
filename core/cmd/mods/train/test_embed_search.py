# 埋め込み検索の試験。決定性・関連文書の順位・入力の拒否・保存後の再読込を確かめる。
# {"責務":{"module":"embed_build と embed_search の動きと、入力や成果物の誤りの拒否を確かめる"},
#  "処理":["同じ入力で同じ埋め込みになるか","関連する文書が上位に来るか","不正な入力を拒否するか","保存して読み直しても結果が同じか"]}
import json
import os
import tempfile
import unittest

import embed_search

DOCS = [
    {"id": "cat", "text": "the cat sat on the soft mat"},
    {"id": "dog", "text": "a dog barked at the mailman"},
    {"id": "car", "text": "the engine of the red car started"},
]


def _write(rows, raw=None):
    d = tempfile.mkdtemp()
    p = os.path.join(d, "docs.jsonl")
    with open(p, "w", encoding="utf-8") as f:
        f.write(raw if raw is not None else "".join(json.dumps(r) + "\n" for r in rows))
    return d, p


def _build(rows, **extra):
    d, p = _write(rows)
    out = os.path.join(d, "model")
    embed_search.embed_build(dict({"dataset": p, "out_dir": out}, **extra))
    return out


class EmbedSearchTest(unittest.TestCase):
    def test_embedding_is_deterministic_and_normalized(self):
        a = embed_search.embed_text("Hello world", 64, 1)
        self.assertEqual(a, embed_search.embed_text("Hello world", 64, 1))
        self.assertAlmostEqual(sum(x * x for x in a), 1.0)
        self.assertNotEqual(a, embed_search.embed_text("Hello world", 64, 2))

    def test_related_document_ranks_first(self):
        out = _build(DOCS, dim=128)
        for q, want in [("cat on a mat", "cat"), ("barking dog", "dog"), ("car engine", "car")]:
            res = embed_search.embed_search({"model_dir": out, "query": q, "k": 2})["results"]
            self.assertEqual(res[0]["id"], want)
            self.assertEqual(len(res), 2)
            self.assertGreaterEqual(res[0]["score"], res[1]["score"])

    def test_rejects_bad_input(self):
        bad = {
            "empty": [],
            "dup": [{"id": "a", "text": "x"}, {"id": "a", "text": "y"}],
            "text": [{"id": "a", "text": 5}],
        }
        for name, rows in bad.items():
            d, p = _write(rows)
            with self.assertRaises(ValueError, msg=name):
                embed_search.embed_build({"dataset": p, "out_dir": os.path.join(d, "o")})
        out = _build(DOCS)
        for k in (0, 51, True, "3"):
            with self.assertRaises(ValueError):
                embed_search.embed_search({"model_dir": out, "query": "cat", "k": k})
        with self.assertRaises(ValueError):
            embed_search.embed_search({"model_dir": out, "query": 3})
        path = os.path.join(out, "embed.json")
        with open(path, encoding="utf-8") as f:
            body = json.load(f)
        for key, val in (("version", "99"), ("format", "other")):
            with open(path, "w", encoding="utf-8") as f:
                json.dump(dict(body, **{key: val}), f)
            with self.assertRaises(ValueError):
                embed_search.embed_search({"model_dir": out, "query": "cat"})

    def test_reload_gives_same_result(self):
        out = _build(DOCS, dim=64, seed=7)
        first = embed_search.embed_search({"model_dir": out, "query": "red car"})
        with open(os.path.join(out, "embed.json"), encoding="utf-8") as f:
            body = json.load(f)
        self.assertEqual(body["dim"], 64)
        self.assertEqual(body["seed"], 7)
        self.assertEqual(body["ids"], ["cat", "dog", "car"])
        self.assertEqual(first, embed_search.embed_search({"model_dir": out, "query": "red car"}))


if __name__ == "__main__":
    unittest.main()
