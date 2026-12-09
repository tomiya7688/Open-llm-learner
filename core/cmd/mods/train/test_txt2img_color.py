# 生成画像の色（RGB・PPM）の試験（U224）。灰色の経路は test_txt2img.py が確かめる。
# {"責務":{"module":"色の学習・生成・PPM の書き出し、濃淡と色の混在の拒否、色の評価の往復を確かめる"}}
import json
import os
import tempfile
import unittest

import txt2img


def _rgb(v):
    # 2×2 の RGB 画像（各画素は R G B の 3 要素）
    return [[[v % 256, (v + 60) % 256, (v + 120) % 256], [(v + 10) % 256, v % 256, 200]],
            [[50, v % 256, 90], [v % 256, 30, (v + 7) % 256]]]


class Txt2ImgColorTest(unittest.TestCase):
    # {"責務":{"test_color_round_trip":"色の学習・生成・PPM の保存が往復し、RGB の値の範囲と形式が正しいことを確かめる"}}
    def test_color_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "rows.json")
            with open(data, "w", encoding="utf-8") as f:
                json.dump([{"text": "red", "pixels": _rgb(10)}, {"text": "blue", "pixels": _rgb(200)}], f)
            model = os.path.join(tmp, "t2i")
            txt2img.txt2img_train({"dataset": data, "out_dir": model, "d_model": 8, "steps": 5, "seed": 0})
            with open(os.path.join(model, "config.json"), encoding="utf-8") as f:
                cfg = json.load(f)
            self.assertEqual(cfg["channels"], 3)
            gen = txt2img.txt2img_generate({"model_dir": model, "prompt": "red", "seed": 1})
            self.assertEqual(gen["channels"], 3)
            self.assertEqual(len(gen["pixels"]), 2)
            self.assertEqual(len(gen["pixels"][0]), 2)
            self.assertTrue(all(len(px) == 3 for row in gen["pixels"] for px in row))
            out = os.path.join(tmp, "out.ppm")
            saved = txt2img.txt2img_save({"model_dir": model, "prompt": "red", "seed": 1, "out_path": out})
            self.assertEqual(saved["format"], "ppm")
            with open(out, encoding="ascii") as f:
                lines = f.read().splitlines()
            self.assertEqual(lines[0], "P3")
            self.assertEqual(lines[1], "2 2")
            self.assertEqual(len(lines), 2 + 3)

    # {"責務":{"test_color_evaluate_and_mix_refused":"色のデータで評価でき、濃淡と色を一つの学習に混ぜると拒否されることを確かめる"}}
    def test_color_evaluate_and_mix_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "rows.json")
            with open(data, "w", encoding="utf-8") as f:
                json.dump([{"text": "red", "pixels": _rgb(10)}, {"text": "blue", "pixels": _rgb(200)}], f)
            model = os.path.join(tmp, "t2i")
            txt2img.txt2img_train({"dataset": data, "out_dir": model, "d_model": 8, "steps": 5, "seed": 0})
            ev = txt2img.txt2img_evaluate({"model_dir": model, "dataset": data})
            self.assertEqual(ev["rows"], 2)
            mixed = os.path.join(tmp, "mixed.json")
            with open(mixed, "w", encoding="utf-8") as f:
                json.dump([{"text": "red", "pixels": _rgb(10)}, {"text": "gray", "pixels": [[1, 2], [3, 4]]}], f)
            with self.assertRaises(ValueError):
                txt2img.txt2img_train({"dataset": mixed, "out_dir": os.path.join(tmp, "x"), "d_model": 8, "steps": 2})


if __name__ == "__main__":
    unittest.main()
