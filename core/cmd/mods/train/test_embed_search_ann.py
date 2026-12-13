# 埋め込み検索の近似経路（ANN）の試験。全件走査との上位 k 件の一致率（再現率）を種固定で確かめる。
# {"責務":{"module":"ann 指定の検索が全件走査と整合し、再現率が 0.9 以上であることを確かめる"},
#  "処理":["既定は全件走査のままか","少数なら ann でも全件走査と同じか","多数で再現率 0.9 以上か","同じ種で結果が決定的か","不正な ann 引数を拒否するか"]}
import json
import os
import random
import tempfile
import unittest

import embed_search

TOPICS = ["cat", "dog", "engine", "ocean", "piano", "garden", "market", "rocket", "forest", "castle"]
WORDS = ["alpha", "bravo", "delta", "gamma", "sigma", "omega", "lambda", "kappa", "theta", "zeta", "river", "stone"]


# {"責務":{"_make_model":"話題ごとに偏った合成文書 n 件の埋め込みを作り、model_dir を返す"},
#  "引数":{"n":"文書数","seed":"文書生成の乱数の種"},"戻り値":"model_dir"}
def _make_model(n, seed=7):
    rng = random.Random(seed)
    d = tempfile.mkdtemp()
    p = os.path.join(d, "docs.jsonl")
    with open(p, "w", encoding="utf-8") as f:
        for i in range(n):
            topic = TOPICS[i % len(TOPICS)]
            text = " ".join([topic] * 3 + [rng.choice(WORDS) for _ in range(6)] + [topic + str(rng.randint(0, 5))])
            f.write(json.dumps({"id": "d%d" % i, "text": text}) + "\n")
    out = os.path.join(d, "model")
    embed_search.embed_build({"dataset": p, "out_dir": out, "dim": 128})
    return out


class EmbedSearchAnnTest(unittest.TestCase):
    def test_default_is_exact_full_scan(self):
        out = _make_model(300)
        a = embed_search.embed_search({"model_dir": out, "query": "cat alpha", "k": 5})
        b = embed_search.embed_search({"model_dir": out, "query": "cat alpha", "k": 5, "ann": False})
        self.assertEqual(a, b)

    def test_small_collection_falls_back_to_exact(self):
        out = _make_model(50)
        a = embed_search.embed_search({"model_dir": out, "query": "dog beta", "k": 5})
        b = embed_search.embed_search({"model_dir": out, "query": "dog beta", "k": 5, "ann": True})
        self.assertEqual(a, b)

    def test_recall_at_least_09_with_fixed_seed(self):
        out = _make_model(1000)
        rng = random.Random(123)
        hit = total = 0
        for _ in range(60):
            query = "%s %s %s" % (rng.choice(TOPICS), rng.choice(WORDS), rng.choice(WORDS))
            k = 5
            exact = embed_search.embed_search({"model_dir": out, "query": query, "k": k})["results"]
            approx = embed_search.embed_search({"model_dir": out, "query": query, "k": k, "ann": True,
                                                "ann_seed": 42})["results"]
            hit += len({r["id"] for r in exact} & {r["id"] for r in approx})
            total += k
        recall = hit / total
        print("ANN recall@5 = %.4f" % recall)
        self.assertGreaterEqual(recall, 0.9)

    def test_deterministic_and_scores_exact(self):
        out = _make_model(400)
        req = {"model_dir": out, "query": "rocket gamma", "k": 5, "ann": True, "ann_seed": 3}
        a = embed_search.embed_search(req)
        self.assertEqual(a, embed_search.embed_search(req))
        exact = {r["id"]: r["score"] for r in embed_search.embed_search(
            {"model_dir": out, "query": "rocket gamma", "k": 50})["results"]}
        for r in a["results"]:
            if r["id"] in exact:
                self.assertEqual(r["score"], exact[r["id"]])

    def test_full_probe_equals_exact(self):
        out = _make_model(300)
        a = embed_search.embed_search({"model_dir": out, "query": "piano zeta", "k": 5})
        b = embed_search.embed_search({"model_dir": out, "query": "piano zeta", "k": 5, "ann": True,
                                       "ann_nprobe": 10000})
        self.assertEqual(a, b)

    def test_invalid_ann_args_rejected(self):
        out = _make_model(250)
        for extra in ({"ann_seed": "x"}, {"ann_seed": True}, {"ann_nprobe": 0}, {"ann_nprobe": "2"}):
            with self.assertRaises(ValueError):
                embed_search.embed_search(dict({"model_dir": out, "query": "cat", "ann": True}, **extra))


if __name__ == "__main__":
    unittest.main()
