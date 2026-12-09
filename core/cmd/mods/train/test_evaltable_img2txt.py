# 評価の表に img2txt の成果物を並べる試験（U186）。画像と説明文のデータを image_dataset で渡す。
# {"責務":{"module":"img2txt の成果物が表に並び、画像のデータが無い時は拒否されることを確かめる"},
#  "処理":["n-gram と画像の説明文の成果物を一時フォルダに作る","evaluate_all に img2txt の評価を渡して表を作る","画像のデータが無い時の拒否を確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに書く"}
import json
import os
import tempfile
import unittest

import evaltable
import img2txt
import ngram


def gray(v):
    return [[(v + r * 8 + c) % 256 for c in range(8)] for r in range(8)]


def no_neural(_req):
    # この試験は神経の成果物を含まないので、呼ばれたら失敗させる
    raise AssertionError("neural は呼ばれないはず")


class EvalTableImg2TxtTest(unittest.TestCase):
    # img2txt と n-gram を同じ表に並べる。画像のデータは image_dataset で渡す

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        d = cls.tmp.name
        cls.text = os.path.join(d, "text.txt")
        with open(cls.text, "w", encoding="utf-8") as f:
            f.write("abcabcabc\n")
        cls.ngram_dir = os.path.join(d, "ng")
        ngram.ngram_train({"dataset": cls.text, "out_dir": cls.ngram_dir, "order": 3, "k": 0.1})
        cls.images = os.path.join(d, "images.json")
        with open(cls.images, "w", encoding="utf-8") as f:
            json.dump([{"pixels": gray(0), "text": "cat"}, {"pixels": gray(9), "text": "dog"}], f)
        cls.cap_dir = os.path.join(d, "cap")
        img2txt.img2txt_train({"dataset": cls.images, "out_dir": cls.cap_dir, "d_model": 8, "steps": 2})

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def evaluate(self, req):
        return evaltable.evaluate_all(req, ngram.ngram_evaluate, no_neural, None, img2txt.img2txt_evaluate)

    def test_img2txt_row_is_in_the_table(self):
        out = self.evaluate({"dataset": self.text, "model_dirs": [self.ngram_dir, self.cap_dir],
                             "image_dataset": self.images})
        kinds = {r["kind"]: r for r in out["rows"]}
        self.assertIn("img2txt", kinds)
        self.assertEqual(kinds["img2txt"]["unit"], "byte")
        self.assertEqual(kinds["img2txt"]["bytes"], len("cat") + len("dog"))
        self.assertGreater(kinds["img2txt"]["perplexity"], 1.0)

    def test_img2txt_without_image_dataset_is_refused(self):
        with self.assertRaisesRegex(ValueError, "image_dataset"):
            self.evaluate({"dataset": self.text, "model_dirs": [self.cap_dir]})


if __name__ == "__main__":
    unittest.main()
