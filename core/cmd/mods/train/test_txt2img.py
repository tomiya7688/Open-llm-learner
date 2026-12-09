# 文から画像を作る（txt2img）の試験。学習・生成の形・再現性・評価・不正入力を確かめる。
# {"責務":{"module":"txt2img の学習と生成と評価を、小さな例で確かめる"}}
import json
import os
import tempfile
import unittest

import judgment
import txt2img


def _rows():
    # 明るい画像と暗い画像を、文と結び付けたデータ（2×2）
    bright = [[250, 250], [250, 250]]
    dark = [[5, 5], [5, 5]]
    return [{"text": "sun", "pixels": bright}, {"text": "night", "pixels": dark}] * 4


class Txt2ImgTest(unittest.TestCase):
    # {"責務":{"test_train_generate_and_evaluate":"学習・生成・評価が往復し、生成した画像の形と値の範囲を確かめる"}}
    def test_train_generate_and_evaluate(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "data.json")
            with open(data, "w", encoding="utf-8") as f:
                json.dump(_rows(), f)
            out = os.path.join(tmp, "model")
            res = txt2img.txt2img_train({"dataset": data, "out_dir": out, "steps": 150, "d_model": 16,
                                         "n_layer": 1, "n_head": 2, "lr": 0.01, "seed": 0})
            self.assertEqual(res["size"], [2, 2])
            img = txt2img.txt2img_generate({"model_dir": out, "prompt": "sun", "temperature": 0, "seed": 0})
            self.assertEqual((img["height"], img["width"]), (2, 2))
            self.assertEqual(len(img["pixels"]), 2)
            self.assertTrue(all(0 <= v <= 255 for r in img["pixels"] for v in r))
            ev = txt2img.txt2img_evaluate({"model_dir": out, "dataset": data})
            self.assertEqual(ev["pixels"], 4 * 2 * 4)
            self.assertGreater(ev["perplexity"], 1.0)

    # {"責務":{"test_generation_is_reproducible":"同じ seed と温度 0 の生成が一致することを確かめる"}}
    def test_generation_is_reproducible(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "data.json")
            with open(data, "w", encoding="utf-8") as f:
                json.dump(_rows(), f)
            out = os.path.join(tmp, "model")
            txt2img.txt2img_train({"dataset": data, "out_dir": out, "steps": 20, "d_model": 16, "n_layer": 1, "n_head": 2})
            a = txt2img.txt2img_generate({"model_dir": out, "prompt": "sun", "seed": 7})
            b = txt2img.txt2img_generate({"model_dir": out, "prompt": "sun", "seed": 7})
            self.assertEqual(a, b)

    # {"責務":{"test_invalid_inputs":"不正な画素・大きさの違う行・文の長さ・成果物なしを ValueError にすることを確かめる"}}
    def test_invalid_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = os.path.join(tmp, "bad.json")
            with open(bad, "w", encoding="utf-8") as f:
                json.dump([{"text": "a", "pixels": [[300]]}], f)
            with self.assertRaises(ValueError):
                txt2img.txt2img_train({"dataset": bad, "out_dir": tmp})
            mixed = os.path.join(tmp, "mixed.json")
            with open(mixed, "w", encoding="utf-8") as f:
                json.dump([{"text": "a", "pixels": [[1, 2]]}, {"text": "b", "pixels": [[1], [2]]}], f)
            with self.assertRaises(ValueError):
                txt2img.txt2img_train({"dataset": mixed, "out_dir": tmp})
            long_text = os.path.join(tmp, "long.json")
            with open(long_text, "w", encoding="utf-8") as f:
                json.dump([{"text": "x" * 100, "pixels": [[1]]}], f)
            with self.assertRaises(ValueError):
                txt2img.txt2img_train({"dataset": long_text, "out_dir": tmp})
            with self.assertRaises(ValueError):
                txt2img.txt2img_generate({"model_dir": os.path.join(tmp, "none"), "prompt": "a"})


if __name__ == "__main__":
    unittest.main()


class Txt2ImgSaveTest(unittest.TestCase):
    # {"責務":{"Txt2ImgSaveTest":"文から作った画像が PGM として保存され、大きさと画素の数が合うことを確かめる"},"処理":["学習して保存する","ヘッダと画素の数を読んで確かめる","保存先の親が無い時は拒否する"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}

    def test_saved_image_matches_the_generated_size(self):
        # {"責務":{"test_saved_image_matches_the_generated_size":"PGM の大きさと画素数が一致することを確かめる"},"処理":["学習・保存する","ヘッダを読む","画素数を数える"],"引数":[],"戻り値":[],"副作用":{}}
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "d.json")
            with open(data, "w", encoding="utf-8") as f:
                json.dump(_rows(), f)
            model = os.path.join(tmp, "m")
            txt2img.txt2img_train({"dataset": data, "out_dir": model, "steps": 20, "d_model": 16, "n_layer": 1, "n_head": 2})
            out = os.path.join(tmp, "img.pgm")
            res = txt2img.txt2img_save({"model_dir": model, "prompt": "sun", "temperature": 0, "out_path": out})
            with open(out, encoding="ascii") as f:
                tokens = f.read().split()
        self.assertEqual(res["format"], "pgm")
        self.assertEqual(tokens[0], "P2")
        w, h = int(tokens[1]), int(tokens[2])
        self.assertEqual(tokens[3], "255")
        self.assertEqual(len(tokens) - 4, w * h)

    def test_missing_folder_is_rejected(self):
        # {"責務":{"test_missing_folder_is_rejected":"保存先の親フォルダが無い要求を拒否することを確かめる"},"処理":["存在しない親のパスを渡す"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            txt2img.txt2img_save({"model_dir": "x", "prompt": "a", "out_path": "/nonexistent-dir-xyz/a.pgm"})


class Txt2ImgRequestTest(unittest.TestCase):
    # {"責務":{"Txt2ImgTest":"txt2img の要求の検査"},
    #  "処理":["組み立ての成功と拒否を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_valid_request_is_built(self):
        # 正しい指示は、image-gen 向けの要求になる
        res = txt2img.build_request({"prompt": "a red bicycle", "width": 256, "height": 128, "seed": 3})
        self.assertEqual(res["runtime"], "image-gen")
        self.assertEqual(res["request"], {"prompt": "a red bicycle", "width": 256, "height": 128, "seed": 3})

    def test_empty_or_long_prompt_is_rejected(self):
        # 空の指示と長すぎる指示は拒否
        with self.assertRaises(ValueError):
            txt2img.build_request({"prompt": "   "})
        with self.assertRaises(ValueError):
            txt2img.build_request({"prompt": "x" * (txt2img.MAX_PROMPT + 1)})

    def test_bad_size_and_seed_are_rejected(self):
        # 8 の倍数でない大きさ・範囲外・真偽値の大きさ・負の seed は拒否
        for bad in ({"width": 100}, {"height": 32}, {"width": 2048}, {"width": True}):
            with self.assertRaises(ValueError):
                txt2img.build_request({"prompt": "p", **bad})
        with self.assertRaises(ValueError):
            txt2img.build_request({"prompt": "p", "seed": -1})

    def test_image_output_on_text_runtime_is_rejected(self):
        # 画像を返せない Runtime に画像の出力を割り当てると矛盾
        with self.assertRaises(ValueError):
            judgment.check_task({"input": "text", "output": "image"}, "native")


if __name__ == "__main__":
    unittest.main()
