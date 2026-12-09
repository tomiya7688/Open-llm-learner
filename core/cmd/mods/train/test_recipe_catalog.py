#!/usr/bin/env python3
# 公式カタログの照合（catalog_match）を確かめる試験（U04）。
# {"責務":{"RecipeCatalogTest":"カタログの id と版・arch の食い違い・カタログに無い id を、関数の直接の呼び出しで確かめる"},
#  "処理":["catalog_match を、カタログの id・食い違う arch・未知の id で呼んで照らす"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402


class RecipeCatalogTest(unittest.TestCase):
    # {"責務":{"test_catalog_id_returns_version":"カタログの id は、arch が合えば版を付けて返すことを確かめる"}}
    def test_catalog_id_returns_version(self):
        self.assertEqual(trainer.catalog_match("rnn-gru-lstm", "lstm"), {"id": "rnn-gru-lstm", "version": 1})

    # {"責務":{"test_mismatched_arch_is_invalid":"カタログの id と arch が食い違うと、入力の誤りになることを確かめる"}}
    def test_mismatched_arch_is_invalid(self):
        with self.assertRaises(trainer.InputError):
            trainer.catalog_match("small-decoder-generator", "lstm")

    # {"責務":{"test_unknown_id_is_not_matched":"カタログに無い id は照合せず None を返すことを確かめる"}}
    def test_unknown_id_is_not_matched(self):
        self.assertIsNone(trainer.catalog_match("lm-my-own-v1", "transformer"))
        self.assertIsNone(trainer.catalog_match(None, "transformer"))


class CatalogGruAndLinearTest(unittest.TestCase):
    # {"責務":{"CatalogGruAndLinearTest":"GRU が同じ節の構造として照合され、線形分類が linear-tfidf の版を残すことを確かめる"},
    #  "処理":["rnn-gru-lstm が gru を受け入れる","linear-tfidf の学習が版を linear.json に残す","線形分類に神経の id を渡すと拒否する"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def test_gru_matches_the_rnn_section(self):
        # GRU はカタログ 16（rnn-gru-lstm）の版 1 として照合される
        self.assertEqual(trainer.catalog_match("rnn-gru-lstm", "gru"), {"id": "rnn-gru-lstm", "version": 1})

    def test_linear_training_records_the_catalog_version(self):
        # 線形分類で linear-tfidf を指定すると、成果物の recipe_catalog に版が残る
        import json as _json
        import linear_text
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "d.tsv"
            data.write_text("good\tgreat\nbad\tawful\n", encoding="utf-8")
            out = root / "lin"
            linear_text.linear_train({"dataset": str(data), "out_dir": str(out), "dim": 64, "ngram_max": 2,
                                      "epochs": 2, "seed": 0, "recipe_id": "linear-tfidf"})
            body = _json.loads((out / "linear.json").read_text(encoding="utf-8"))
            self.assertEqual(body["recipe_catalog"], {"id": "linear-tfidf", "version": 1})

    def test_neural_id_is_refused_for_linear(self):
        # 線形分類に神経の id（rnn-gru-lstm）を渡すと、arch の食い違いで拒否
        import linear_text
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "d.tsv"
            data.write_text("good\tgreat\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                linear_text.linear_train({"dataset": str(data), "out_dir": str(root / "x"), "dim": 64,
                                          "ngram_max": 2, "epochs": 1, "recipe_id": "rnn-gru-lstm"})


if __name__ == "__main__":
    unittest.main()
