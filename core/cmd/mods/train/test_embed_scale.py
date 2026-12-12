# 埋め込み検索の決定性と、文書が数千件の時の順位の一致の試験（U670）。
# {"責務":{"module":"別の実行でも同じベクトルになること、数千件でも上位 k 件の並びが全件の再計算と一致することを数秒で確かめる"}}
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import embed_search

HERE = os.path.dirname(os.path.abspath(__file__))
N_DOCS = 3000
DIM = 64
WORDS = ["cat", "dog", "car", "tree", "river", "stone", "cloud", "light", "wind", "salt", "iron", "moss"]


# {"責務":{"_doc_text":"番号から決定的に文書の文を作る"},"引数":{"i":"文書の番号"},"戻り値":"文字列"}
def _doc_text(i):
    return " ".join(WORDS[(i * p + i // 7) % len(WORDS)] + str(i % 13) for p in (1, 3, 5, 7))


# {"責務":{"EmbedScaleTest":"埋め込みの決定性と数千件での順位の一致を確かめる試験群"}}
class EmbedScaleTest(unittest.TestCase):
    # {"責務":{"setUpClass":"数千件の文書を一度だけ埋め込む"},"副作用":"一時フォルダに書く"}
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        data = os.path.join(cls.tmp, "docs.jsonl")
        with open(data, "w", encoding="utf-8") as f:
            for i in range(N_DOCS):
                f.write(json.dumps({"id": "d%d" % i, "text": _doc_text(i)}) + "\n")
        cls.out = os.path.join(cls.tmp, "model")
        cls.built = embed_search.embed_build({"dataset": data, "out_dir": cls.out, "dim": DIM, "seed": 3})

    # {"責務":{"tearDownClass":"一時フォルダを消す"},"副作用":"一時フォルダを削除する"}
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    # {"責務":{"test_vector_same_in_other_process":"別のプロセスで作ったベクトルが完全に一致することを確かめる（ハッシュ乱数に依らない）"}}
    def test_vector_same_in_other_process(self):
        code = "import json,sys,embed_search;print(json.dumps(embed_search.embed_text('Hello  World cat', 64, 3)))"
        env = dict(os.environ, PYTHONHASHSEED="12345")
        res = subprocess.run([sys.executable, "-c", code], cwd=HERE, env=env, capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(res.stdout), embed_search.embed_text("hello world cat", 64, 3))

    # {"責務":{"test_build_twice_same_file":"同じ入力で二度作った embed.json が同じ内容になることを確かめる"}}
    def test_build_twice_same_file(self):
        out2 = os.path.join(self.tmp, "model2")
        embed_search.embed_build({"dataset": os.path.join(self.tmp, "docs.jsonl"), "out_dir": out2, "dim": DIM, "seed": 3})
        with open(os.path.join(self.out, "embed.json"), "rb") as a, open(os.path.join(out2, "embed.json"), "rb") as b:
            self.assertEqual(a.read(), b.read())

    # {"責務":{"test_top_k_matches_bruteforce":"数千件の検索結果が、全件を直接並べ替えた上位 k 件と一致し、同点は番号順であることを確かめる"}}
    def test_top_k_matches_bruteforce(self):
        self.assertEqual(self.built["docs"], N_DOCS)
        for query in ("cat3 car5 tree", "river1 moss", "zzzz", _doc_text(1234)):
            qv = embed_search.embed_text(query, DIM, 3)
            expect = sorted(
                ((sum(a * b for a, b in zip(qv, embed_search.embed_text(_doc_text(i), DIM, 3))), i) for i in range(N_DOCS)),
                key=lambda t: (-t[0], t[1]),
            )
            for k in (1, 5, 50):
                got = embed_search.embed_search({"model_dir": self.out, "query": query, "k": k})["results"]
                self.assertEqual([r["id"] for r in got], ["d%d" % i for _, i in expect[:k]], msg=(query, k))
                for r, (s, _) in zip(got, expect[:k]):
                    self.assertAlmostEqual(r["score"], s, places=9)
                self.assertTrue(all(got[j]["score"] >= got[j + 1]["score"] for j in range(len(got) - 1)))

    # {"責務":{"test_exact_document_ranks_first":"文書そのものを質問にすると、その文書（同じ文の中では最も早い番号）が先頭に来ることを確かめる"}}
    def test_exact_document_ranks_first(self):
        for i in (0, 777, 2999):
            res = embed_search.embed_search({"model_dir": self.out, "query": _doc_text(i), "k": 5})["results"]
            self.assertAlmostEqual(res[0]["score"], 1.0, places=9)
            first_same = min(j for j in range(N_DOCS) if _doc_text(j) == _doc_text(i))
            self.assertEqual(res[0]["id"], "d%d" % first_same)

    # {"責務":{"test_ties_keep_input_order":"同じ文の文書が複数ある時、同点は番号の早い順に並ぶことを確かめる"}}
    def test_ties_keep_input_order(self):
        groups = {}
        for i in range(N_DOCS):
            groups.setdefault(_doc_text(i), []).append(i)
        text, members = next((t, m) for t, m in groups.items() if len(m) >= 3)
        res = embed_search.embed_search({"model_dir": self.out, "query": text, "k": 3})["results"]
        self.assertEqual([r["id"] for r in res], ["d%d" % i for i in members[:3]])


if __name__ == "__main__":
    unittest.main()
