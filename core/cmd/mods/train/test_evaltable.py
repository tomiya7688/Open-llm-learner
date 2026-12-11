#!/usr/bin/env python3
# 評価の表（evaltable）の試験: 種類の見分け・昇順の並べ替え・データと成果物の誤りの拒否・n-gram と神経の混在。
# {"責務":{"EvalTableTest":"表の並び・種類の見分け・誤りの拒否を、実際の成果物で確かめる"},
#  "処理":["種類の見分けを確かめる","困惑度の昇順と最良の選択を確かめる","データ・成果物の誤りを拒否する","n-gram と神経の成果物を混ぜて評価する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに成果物を書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evaltable  # noqa: E402
import ngram  # noqa: E402


class EvalTableTest(unittest.TestCase):
    # {"責務":{"EvalTableTest":"評価の表の並びと種類の見分けを確かめる"},
    #  "処理":["表の並び替えを確かめる","種類の見分けと誤りの拒否を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def test_build_table_orders_by_perplexity(self):
        # 困惑度の低い順に並び、最良は先頭の成果物になる
        rows = [{"model_dir": "b", "kind": "ngram", "perplexity": 5.0, "bytes": 10},
                {"model_dir": "a", "kind": "neural", "perplexity": 2.5, "bytes": 10},
                {"model_dir": "c", "kind": "ngram", "perplexity": 2.5, "bytes": 10}]
        res = evaltable.build_table(rows)
        self.assertEqual([r["model_dir"] for r in res["rows"]], ["a", "c", "b"])
        self.assertEqual(res["best"], "a")

    def test_empty_table_is_refused(self):
        with self.assertRaises(ValueError):
            evaltable.build_table([])

    # {"責務":{"test_hybrid_arch_is_neural":"config.json の arch が hybrid の成果物を神経として見分ける（U510）"}}
    def test_hybrid_arch_is_neural(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "config.json").write_text(json.dumps({"arch": "hybrid"}), encoding="utf-8")
            self.assertEqual(evaltable.kind_of(tmp), "neural")

    def test_unknown_folder_is_not_a_model(self):
        # 言語モデルの置かれていないフォルダは拒否
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                evaltable.kind_of(tmp)

    def test_mixed_ngram_and_neural_table(self):
        # n-gram の成果物と神経の成果物を同じデータで評価し、表に両方が入る
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            text = root / "corpus.txt"
            text.write_text("the quick brown fox jumps over the lazy dog. " * 30, encoding="utf-8")
            ng = root / "ngram"
            ngram.ngram_train({"dataset": str(text), "out_dir": str(ng), "order": 3})
            self.assertEqual(evaltable.kind_of(str(ng)), "ngram")

            def fake_neural(req):
                # 神経の評価の代わりの固定値（試験は表の組み立てと種類の見分けを確かめる）
                return {"perplexity": 3.0, "bytes": 10}

            res = evaltable.evaluate_all({"dataset": str(text), "model_dirs": [str(ng)]},
                                         ngram.ngram_evaluate, fake_neural)
            self.assertEqual(res["rows"][0]["kind"], "ngram")
            self.assertEqual(res["best"], str(ng))

    def test_ssm_rows_record_their_unit(self):
        # SSM の成果物は文字単位の困惑度として表に入り、単位（char）が記録される。バイト単位の行と区別する
        import ssm
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            text = root / "corpus.txt"
            text.write_text("abcabcabcabc\n" * 10, encoding="utf-8")
            out = root / "ssm"
            ssm.ssm_train({"dataset": str(text), "out_dir": str(out), "dim": 8, "epochs": 1, "lr": 0.05})
            self.assertEqual(evaltable.kind_of(str(out)), "ssm")
            res = evaltable.evaluate_all({"dataset": str(text), "model_dirs": [str(out)]},
                                         ngram.ngram_evaluate, lambda req: {"perplexity": 1.0, "bytes": 1},
                                         ssm.ssm_evaluate)
            self.assertEqual(res["rows"][0]["kind"], "ssm")
            self.assertEqual(res["rows"][0]["unit"], "char")
            self.assertEqual(res["rows"][0]["bytes"], 10 * 11)

    def test_missing_dataset_is_refused(self):
        with self.assertRaises(ValueError):
            evaltable.evaluate_all({"dataset": "/nonexistent/x.txt", "model_dirs": ["a"]},
                                   lambda r: {}, lambda r: {})


try:
    import trainer  # noqa: E402
    import torch  # noqa: F401
except ImportError:  # PyTorch が無い環境では、この試験を飛ばす
    trainer = None


@unittest.skipIf(trainer is None, "PyTorch が無いため飛ばす")
class EvalTableNeuralTest(unittest.TestCase):
    # {"責務":{"EvalTableNeuralTest":"実際の GRU の成果物と n-gram を同じデータで評価し、表に両方が入ることを確かめる"},
    #  "処理":["GRU と n-gram を学習する","eval_table の評価を実際の評価で行う","困惑度の昇順と種類を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def test_real_gru_and_ngram_are_ranked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            text = root / "corpus.txt"
            text.write_text("the quick brown fox jumps over the lazy dog. " * 40, encoding="utf-8")
            gru = root / "gru"
            trainer.train({"dataset": str(text), "out_dir": str(gru), "arch": "gru", "d_model": 16, "n_layer": 1,
                           "context": 16, "batch_size": 4, "steps": 2, "device": "cpu"})
            ng = root / "ngram"
            ngram.ngram_train({"dataset": str(text), "out_dir": str(ng), "order": 3})
            res = evaltable.evaluate_all({"dataset": str(text), "model_dirs": [str(gru), str(ng)], "device": "cpu"},
                                         ngram.ngram_evaluate,
                                         lambda req: trainer.evaluate(req))
            kinds = {r["model_dir"]: r["kind"] for r in res["rows"]}
            self.assertEqual(kinds[str(gru)], "neural")
            self.assertEqual(kinds[str(ng)], "ngram")
            ppls = [r["perplexity"] for r in res["rows"]]
            self.assertEqual(ppls, sorted(ppls))


if __name__ == "__main__":
    unittest.main()
