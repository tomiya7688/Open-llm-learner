# パッケージの画像説明が、濃淡（二次元）と色（RGB の三次元）の両方を受け取ることを確かめる（U223）。
# {"責務":{"module":"色の画像説明を、パッケージの image_describe で実行し、説明文が返ることを確かめる"}}
import json
import os
import tempfile
import unittest

import img2txt
import package


def _rgb(v):
    # 8×8 の RGB 画像（各画素は 3 要素）
    return [[[(v + x * 8) % 256, (v + y * 8) % 256, v % 256] for x in range(8)] for y in range(8)]


class PackageColorTest(unittest.TestCase):
    # {"責務":{"test_rgb_image_describe":"色の画像を image_describe で説明でき、説明文が文字列で返ることを確かめる"}}
    def test_rgb_image_describe(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "rows.json")
            with open(data, "w", encoding="utf-8") as f:
                json.dump([{"pixels": _rgb(0), "text": "ab"}, {"pixels": _rgb(200), "text": "cd"}], f)
            model = os.path.join(tmp, "img")
            img2txt.img2txt_train({"dataset": data, "out_dir": model, "d_model": 8, "steps": 5, "lr": 0.01})
            pkg = os.path.join(tmp, "pkg")
            package.package_build({"out_dir": pkg, "roles": {"image_describe": model}})
            res = package.package_run({"package_dir": pkg, "kind": "image_describe", "pixels": _rgb(100),
                                       "max_new_tokens": 4})
            self.assertEqual(res["kind"], "image_describe")
            self.assertIsInstance(res["text"], str)

    # {"責務":{"test_describe_mentions_rgb":"説明の入力の書き方に、色（RGB）の形が書かれていることを確かめる"}}
    def test_describe_mentions_rgb(self):
        with tempfile.TemporaryDirectory() as tmp:
            model = os.path.join(tmp, "img")
            os.makedirs(model)
            with open(os.path.join(model, "config.json"), "w", encoding="utf-8") as f:
                json.dump({"format": "open-llm-learner.img2txt"}, f)
            pkg = os.path.join(tmp, "pkg")
            package.package_build({"out_dir": pkg, "roles": {"image_describe": model}})
            info = package.package_describe({"package_dir": pkg})
            self.assertIn("RGB", info["kinds"]["image_describe"]["input"]["pixels"])


if __name__ == "__main__":
    unittest.main()
