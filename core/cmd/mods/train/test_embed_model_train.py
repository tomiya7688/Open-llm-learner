# 重みを使う埋め込み Model（対照学習の一段）の試験。
# {"責務":{"module":"train_embed_model の学習効果・決定性・保存と読み戻し・入力の拒否・既定の embed_text の不変を確かめる"},
#  "処理":["学習後に正解の類似度が上がるか","種で決定的か","npy の保存と読み戻しが一致し、版・形状の不一致を拒否するか"]}
import json
import os
import tempfile
import unittest

import numpy as np

import embed_search

PAIRS = [
    ("how to bake bread", "bread baking needs flour yeast and an oven"),
    ("capital of france", "paris is the capital city of france"),
    ("python list sort", "sorting a list in python uses sorted or sort"),
    ("weather in tokyo", "tokyo weather forecast rain and temperature"),
    ("train schedule", "timetable of the train departures and arrivals"),
    ("learn guitar chords", "guitar chords for beginners and practice tips"),
]


def _mean_pos(w):
    return float(np.mean([embed_search.project_embed(w, q) @ embed_search.project_embed(w, d) for q, d in PAIRS]))


class EmbedModelTrainTest(unittest.TestCase):
    def test_training_raises_positive_similarity(self):
        w0 = embed_search.train_embed_model(PAIRS, 32, 1, 1, lr=0.0)
        w = embed_search.train_embed_model(PAIRS, 32, 1, 20)
        self.assertEqual(w.shape, (32, 256))
        self.assertGreater(_mean_pos(w), _mean_pos(w0) + 0.05)

    def test_default_embed_text_unchanged(self):
        v = embed_search.embed_text("hello world")
        embed_search.train_embed_model(PAIRS, 16, 0, 2)
        self.assertEqual(v, embed_search.embed_text("hello world"))
        self.assertEqual(len(v), 256)

    def test_deterministic_by_seed(self):
        a = embed_search.train_embed_model(PAIRS, 16, 3, 5)
        b = embed_search.train_embed_model(PAIRS, 16, 3, 5)
        c = embed_search.train_embed_model(PAIRS, 16, 4, 5)
        self.assertTrue(np.array_equal(a, b))
        self.assertFalse(np.array_equal(a, c))

    def test_save_and_load_roundtrip(self):
        w = embed_search.train_embed_model(PAIRS, 16, 0, 3)
        d = tempfile.mkdtemp()
        embed_search.save_embed_model(d, w)
        self.assertTrue(np.array_equal(w, embed_search.load_embed_model(d)))

    def test_load_rejects_mismatch(self):
        w = embed_search.train_embed_model(PAIRS, 16, 0, 2)
        d = tempfile.mkdtemp()
        embed_search.save_embed_model(d, w)
        mp = os.path.join(d, "embed_model.json")
        meta = json.load(open(mp))
        for key, val in (("version", "99"), ("dim", 8), ("format", "x")):
            bad = dict(meta, **{key: val})
            json.dump(bad, open(mp, "w"))
            with self.assertRaises(ValueError):
                embed_search.load_embed_model(d)
        json.dump(meta, open(mp, "w"))
        np.save(os.path.join(d, "embed_model.npy"), np.zeros((16, 256), dtype=np.float32))
        with self.assertRaises(ValueError):
            embed_search.load_embed_model(d)
        with self.assertRaises(ValueError):
            embed_search.load_embed_model(tempfile.mkdtemp())

    def test_rejects_bad_input(self):
        t = embed_search.train_embed_model
        for args in (([], 8, 0, 1), (PAIRS, 0, 0, 1), (PAIRS, 513, 0, 1), (PAIRS, "8", 0, 1),
                     (PAIRS, 8, 0, 0), ([("a",)], 8, 0, 1), ([("a", 1)], 8, 0, 1), ("ab", 8, 0, 1)):
            with self.assertRaises(ValueError):
                t(*args)
        with self.assertRaises(ValueError):
            embed_search.save_embed_model(tempfile.mkdtemp(), np.zeros((4, 8)))


if __name__ == "__main__":
    unittest.main()
