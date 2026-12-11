#!/usr/bin/env python3
# 世代つきの組の保存と読込み（U517）の試験。
# {"責務":{"module":"generation 付き保存、resolve_model_pair の世代選択、kill 途中の窓での新旧不混合、世代の無い成果物の互換を確かめる"},
#  "引数":[],"戻り値":[],"副作用":"一時フォルダに書く"}
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import atomic_io  # noqa: E402
import image_label  # noqa: E402


def _w(v):
    # {"責務":{"_w":"値 v だけを持つ試験用の重みを作る"},"引数":{"v":"値"},"戻り値":{"w":"辞書"}}
    return {"weight": torch.full((2, 2), float(v)), "bias": torch.zeros(2)}


class GenerationTest(unittest.TestCase):
    # {"責務":{"GenerationTest":"世代つきの組の保存と読込みを確かめる"},"引数":[],"戻り値":[]}

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.d = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    def _load_value(self):
        # {"責務":{"_load_value":"resolve_model_pair が指す重みの値と config の値を返す"},"戻り値":{"pair":"(config の v, 重みの値)"}}
        cfg, path = atomic_io.resolve_model_pair(self.d)
        return cfg["v"], float(torch.load(path, weights_only=True)["weight"][0][0])

    def test_default_has_no_generation(self):
        atomic_io.atomic_save_model_pair(self.d, _w(1), {"v": 1})
        self.assertEqual(sorted(os.listdir(self.d)), ["config.json", "model.pt"])
        self.assertNotIn("generation", json.load(open(os.path.join(self.d, "config.json"))))
        self.assertEqual(self._load_value(), (1, 1.0))

    def test_generation_saves_and_cleans_old(self):
        cfg = {"v": 1}
        atomic_io.atomic_save_model_pair(self.d, _w(1), cfg, generation=True)
        atomic_io.atomic_save_model_pair(self.d, _w(2), {"v": 2}, generation=True)
        self.assertNotIn("generation", cfg)
        names = os.listdir(self.d)
        self.assertEqual(len([n for n in names if n.startswith("model-")]), 1)
        self.assertEqual(self._load_value(), (2, 2.0))
        self.assertEqual(float(torch.load(os.path.join(self.d, "model.pt"), weights_only=True)["weight"][0][0]), 2.0)

    def test_legacy_artifact_reads_model_pt(self):
        atomic_io.atomic_save_model_pair(self.d, _w(5), {"v": 5})
        cfg, path = atomic_io.resolve_model_pair(self.d)
        self.assertTrue(path.endswith("model.pt"))

    def test_missing_generation_file_falls_back(self):
        atomic_io.atomic_save_model_pair(self.d, _w(3), {"v": 3})
        cfgp = os.path.join(self.d, "config.json")
        cfg = json.load(open(cfgp))
        cfg["generation"] = "nope"
        json.dump(cfg, open(cfgp, "w"))
        self.assertTrue(atomic_io.resolve_model_pair(self.d)[1].endswith("model.pt"))

    def test_kill_after_model_pt_replaced_reads_old_pair(self):
        atomic_io.atomic_save_model_pair(self.d, _w(1), {"v": 1}, generation=True)
        real = os.replace
        state = {"n": 0}

        def die_before_config(src, dst):
            # config.json の置き換えの直前で kill されたことを模す（例外の巻き戻しは止める）
            if os.path.basename(dst) == "config.json":
                raise SystemExit("killed")
            return real(src, dst)

        with mock.patch("os.replace", side_effect=die_before_config), \
                mock.patch.object(atomic_io, "_remove", lambda p: None):
            with self.assertRaises(SystemExit):
                atomic_io.atomic_save_model_pair(self.d, _w(2), {"v": 2}, generation=True)
        # model.pt は新しいが、config.json は旧世代のまま。世代つきの読込みは旧世代の組を返す
        self.assertEqual(self._load_value(), (1, 1.0))
        del state

    def test_image_label_loads_generation_pair(self):
        cfg = {"format": image_label.FORMAT, "format_version": image_label.FORMAT_VERSION,
               "labels": ["a", "b"], "channels": 1, "arch": "image-label"}
        atomic_io.atomic_save_model_pair(self.d, _w(4), cfg, generation=True)
        labels, weight, bias, channels, vit = image_label._load(self.d)
        self.assertEqual((labels, channels, vit, float(weight[0][0])), (["a", "b"], 1, None, 4.0))


if __name__ == "__main__":
    unittest.main()
