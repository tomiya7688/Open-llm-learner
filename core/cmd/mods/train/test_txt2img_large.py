# txt2img の高解像度生成（タイル分割）の試験（U734）。
# {"責務":{"module":"上限内の大きい指定が正しい大きさの画像を返すこと、上限超え・8 の倍数でない指定の拒否を確かめる"}}
import json
import os
import shutil
import tempfile
import unittest

import txt2img


# {"責務":{"Txt2ImgLargeTest":"タイル分割の生成の試験群"}}
class Txt2ImgLargeTest(unittest.TestCase):
    # {"責務":{"setUpClass":"2×2 の小さなモデルを一度だけ学習する"},"副作用":"一時フォルダに成果物を書く"}
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        data = os.path.join(cls.tmp, "d.json")
        rows = [{"text": "sun", "pixels": [[250, 250], [250, 250]]}, {"text": "night", "pixels": [[5, 5], [5, 5]]}] * 2
        with open(data, "w", encoding="utf-8") as f:
            json.dump(rows, f)
        cls.model = os.path.join(cls.tmp, "m")
        txt2img.txt2img_train({"dataset": data, "out_dir": cls.model, "steps": 5, "d_model": 16, "n_layer": 1, "n_head": 2, "seed": 0})

    # {"責務":{"tearDownClass":"一時フォルダを消す"},"副作用":"一時フォルダを削除する"}
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    # {"責務":{"_gen":"生成を呼ぶ"},"引数":{"kw":"追加の引数"},"戻り値":"結果の辞書"}
    def _gen(self, **kw):
        return txt2img.txt2img_generate_large(dict({"model_dir": self.model, "prompt": "sun", "temperature": 0}, **kw))

    # {"責務":{"test_size_is_exact":"指定どおりの縦横の画像が返り、値が 0〜255 であることを確かめる"}}
    def test_size_is_exact(self):
        for w, h in ((64, 64), (96, 64), (64, 80)):
            with self.subTest(w=w, h=h):
                r = self._gen(width=w, height=h)
                self.assertEqual((r["width"], r["height"]), (w, h))
                self.assertEqual(len(r["pixels"]), h)
                self.assertTrue(all(len(row) == w for row in r["pixels"]))
                self.assertTrue(all(0 <= v <= 255 for row in r["pixels"] for v in row))
                self.assertEqual(r["tiles"], (h // 2) * (w // 2))

    # {"責務":{"test_reproducible":"同じ seed で同じ画像になることを確かめる"}}
    def test_reproducible(self):
        a = self._gen(width=64, height=64, temperature=1.0, seed=7)
        self.assertEqual(a["pixels"], self._gen(width=64, height=64, temperature=1.0, seed=7)["pixels"])

    # {"責務":{"test_rejections":"上限超え・8 の倍数でない・範囲未満・型違いを拒否することを確かめる"}}
    def test_rejections(self):
        for kw in ({"width": 1032}, {"height": 2048}, {"width": 100}, {"height": 65}, {"width": 56},
                   {"width": 64.0}, {"height": True}, {"width": "64"}):
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                self._gen(**kw)

    # {"責務":{"test_limit_accepted_by_validation":"上限（1024）ちょうどが検査を通ることを、生成を始める前の拒否で確かめる"}}
    def test_limit_accepted_by_validation(self):
        with self.assertRaises(ValueError) as cm:
            self._gen(width=1024, height=64, prompt="")
        self.assertIn("prompt", str(cm.exception))


if __name__ == "__main__":
    unittest.main()
