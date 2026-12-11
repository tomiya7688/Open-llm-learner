#!/usr/bin/env python3
# img2txt の config の image_size（U476）の試験。学習が一辺を書き、配信の capabilities がそれを返すことを確かめる。
# {"責務":{"Img2TxtImageSizeTest":"image_size の書込みと、capabilities への反映（無い成果物は従来どおり）を確かめる"},
#  "処理":["正方形で大きさが揃う学習は image_size を書く","大きさが揃わない・正方形でない学習は書かない","書かれた成果物を package に入れ、capabilities が image_size を返す","image_size の無い config は従来どおり省かれる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに成果物を書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import img2txt  # noqa: E402
import package  # noqa: E402
import serve_package  # noqa: E402


# {"責務":{"_train":"小さな学習を一回行い、成果物の config.json を辞書で返す"},
#  "引数":{"root":"一時フォルダ","images":"画素の配列の一覧"},"戻り値":{"cfg":"config.json の辞書","out":"成果物のフォルダ"},"副作用":{"ファイル":"データと成果物を書く"}}
def _train(root, images):
    data = root / "d.json"
    data.write_text(json.dumps([{"pixels": px, "text": "ab"} for px in images]), encoding="utf-8")
    out = root / "m"
    img2txt.img2txt_train({"dataset": str(data), "out_dir": str(out), "d_model": 8, "steps": 1})
    return json.loads((out / "config.json").read_text(encoding="utf-8")), out


class Img2TxtImageSizeTest(unittest.TestCase):
    # {"責務":{"Img2TxtImageSizeTest":"image_size の試験"},"処理":["書込み","配信への反映"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def test_square_images_write_image_size(self):
        with tempfile.TemporaryDirectory() as t:
            cfg, _ = _train(Path(t), [[[0] * 8 for _ in range(8)]] * 2)
        self.assertEqual(cfg["image_size"], 8)

    def test_non_square_or_mixed_do_not_write(self):
        with tempfile.TemporaryDirectory() as t:
            cfg, _ = _train(Path(t), [[[0] * 8 for _ in range(4)]])
        self.assertNotIn("image_size", cfg)
        with tempfile.TemporaryDirectory() as t:
            cfg, _ = _train(Path(t), [[[0] * 8 for _ in range(8)], [[0] * 4 for _ in range(4)]])
        self.assertNotIn("image_size", cfg)

    def test_capabilities_returns_image_size(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            _, out = _train(root, [[[0] * 8 for _ in range(8)]])
            pkg = root / "pkg"
            package.package_build({"out_dir": str(pkg), "roles": {"image_describe": str(out)}})
            self.assertEqual(serve_package.capabilities(str(pkg))["image_size"], 8)
            # 古い成果物（image_size 無し）は従来どおり省かれる
            cfg_path = out / "config.json"
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            cfg.pop("image_size")
            cfg_path.write_text(json.dumps(cfg), encoding="utf-8")
            doc = serve_package.capabilities(str(pkg))
            self.assertTrue(doc["image_describe"])
            self.assertNotIn("image_size", doc)


if __name__ == "__main__":
    unittest.main()
