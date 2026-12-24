# layer_sizes_op（Z223）の試験。model_dir 直下の通常ファイルを層として名前順に大きさを返し、置き場の外や不正な入力を拒否することを確かめる。読むだけ。
import os
import tempfile
import unittest

import assist_ops_layers as al


# {"責務":{"LayerSizesTest":"layer_sizes_op が層の一覧を返し、外の参照と不正な入力を拒否することを試験する"},"処理":["直下の通常ファイルを名前順に数えることを確かめる","フォルダとリンクを層に数えないことを確かめる","置き場の外・不正な入力を拒否することを確かめる"],"引数":[],"戻り値":[],"副作用":{"対象":"一時フォルダだけを作って消す"}}
class LayerSizesTest(unittest.TestCase):
    # {"責務":"一時フォルダに置き場（models）と、その中の成果物フォルダを作る","処理":["置き場の下に成果物フォルダを作る","置き場と成果物フォルダの実パスを返す"],"引数":[],"戻り値":"(置き場, 成果物フォルダ) の実パス","副作用":{"対象":"一時フォルダの中のフォルダ"}}
    def _setup(self):
        base = os.path.realpath(tempfile.mkdtemp())
        root = os.path.join(base, "models")
        model = os.path.join(root, "m1")
        os.makedirs(model)
        return root, model

    # {"責務":"ファイルを指定の大きさで書く","処理":["指定の大きさのバイト列を書く"],"引数":{"path":"書くパス","size":"大きさ（バイト）"},"戻り値":[],"副作用":{"対象":"ファイル"}}
    def _write(self, path, size):
        with open(path, "wb") as f:
            f.write(b"x" * size)

    # {"責務":"直下の通常ファイルを名前順の層にし、大きさをバイトで返すことを確かめる","処理":["名前の順が崩れるように三つ置く","layers が名前順で大きさと一致することを確かめる"],"引数":[],"戻り値":[],"副作用":{"対象":"一時フォルダ"}}
    def test_layers_sorted_by_name_with_bytes(self):
        root, model = self._setup()
        self._write(os.path.join(model, "b.bin"), 20)
        self._write(os.path.join(model, "a.bin"), 10)
        self._write(os.path.join(model, "c.json"), 3)
        out = al.run({"model_dir": model, "root": root})
        self.assertEqual(out, {"layers": [{"name": "a.bin", "bytes": 10}, {"name": "b.bin", "bytes": 20}, {"name": "c.json", "bytes": 3}]})

    # {"責務":"空のフォルダは層が無く、サブフォルダとリンクは層に数えないことを確かめる","処理":["空のフォルダで空の一覧を返す","サブフォルダとリンクを置いて層から除くことを確かめる"],"引数":[],"戻り値":[],"副作用":{"対象":"一時フォルダ"}}
    def test_empty_dir_and_skips_subdirs_and_links(self):
        root, model = self._setup()
        self.assertEqual(al.run({"model_dir": model, "root": root}), {"layers": []})
        os.makedirs(os.path.join(model, "sub"))
        self._write(os.path.join(model, "sub", "inner.bin"), 99)
        self._write(os.path.join(model, "real.bin"), 5)
        os.symlink(os.path.join(model, "real.bin"), os.path.join(model, "link.bin"))
        out = al.run({"model_dir": model, "root": root})
        self.assertEqual(out, {"layers": [{"name": "real.bin", "bytes": 5}]})

    # {"責務":"params が dict でない時に TypeError を返すことを確かめる","処理":["文字列・リスト・None を渡して TypeError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{"対象":"なし"}}
    def test_non_dict_params_raise_type_error(self):
        for bad in ["m1", ["m1"], None]:
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    al.run(bad)

    # {"責務":"置き場の外・存在しない・空・不正な model_dir を ValueError にすることを確かめる","処理":["置き場の外（../ と置き場の隣）を拒否する","存在しないフォルダと空の文字列を拒否する","置き場そのものを拒否する"],"引数":[],"戻り値":[],"副作用":{"対象":"一時フォルダ"}}
    def test_model_dir_outside_root_or_missing_raises_value_error(self):
        root, model = self._setup()
        outside = os.path.join(os.path.dirname(root), "other")
        os.makedirs(outside)
        bad = [
            {"model_dir": outside, "root": root},
            {"model_dir": os.path.join(model, "..", "..", "other"), "root": root},
            {"model_dir": os.path.join(root, "no-such"), "root": root},
            {"model_dir": "", "root": root},
            {"model_dir": root, "root": root},
            {"root": root},
        ]
        for params in bad:
            with self.subTest(params=params):
                with self.assertRaises(ValueError):
                    al.run(params)

    # {"責務":"層の一覧の結果に model_dir を読むだけで、ファイルが残ることを確かめる","処理":["run の後もファイルが残ることを確かめる"],"引数":[],"戻り値":[],"副作用":{"対象":"一時フォルダ"}}
    def test_does_not_modify_files(self):
        root, model = self._setup()
        path = os.path.join(model, "w.bin")
        self._write(path, 7)
        al.run({"model_dir": model, "root": root})
        self.assertEqual(os.path.getsize(path), 7)
        self.assertEqual(sorted(os.listdir(model)), ["w.bin"])


if __name__ == "__main__":
    unittest.main()
