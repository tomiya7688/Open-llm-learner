#!/usr/bin/env python3
# フォルダの学習データを、判断・線形分類などのレシピでも読めることの試験（U231）。
# {"責務":{"DatasetFolderRecipesTest":"フォルダの .txt（ラベル<TAB>文）を線形分類で学習し、評価できることと、空のフォルダの拒否を確かめる"},
#  "処理":["一時フォルダに二つの .txt を置く（ラベル<TAB>文）","線形分類で学習し、評価する",".txt の無いフォルダを拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import datasets  # noqa: E402
import linear_text  # noqa: E402


class DatasetFolderRecipesTest(unittest.TestCase):
    # {"責務":{"DatasetFolderRecipesTest":"フォルダのデータの試験"},"処理":["一時フォルダで学習と拒否を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_linear_trains_and_evaluates_on_folder(self):
        # フォルダの二つの .txt を連結して、線形分類が学習と評価を通す
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "rows")
            os.makedirs(data)
            Path(data, "a.txt").write_text("pos\tgreat movie\npos\tlovely plot\n", encoding="utf-8")
            Path(data, "b.txt").write_text("neg\tbad acting\nneg\tdull story\n", encoding="utf-8")
            out = os.path.join(tmp, "model")
            linear_text.linear_train({"dataset": data, "out_dir": out})
            res = linear_text.linear_evaluate({"model_dir": out, "dataset": data})
            self.assertEqual(res["rows"], 4)

    def test_empty_folder_is_refused(self):
        # .txt の無いフォルダは拒否する
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                with datasets.open_dataset(tmp) as f:
                    f.read()


if __name__ == "__main__":
    unittest.main()
