#!/usr/bin/env python3
# 手順の実行器（pipeline）の試験: 結果の受け渡し、失敗での停止、許されない op の拒否、実際の op の連結。
# {"責務":{"PipelineTest":"手順の実行器が、前の結果を後の引数へ渡し、失敗で止まり、許されない op を拒否することを確かめる"},
#  "処理":["ダミーの op で受け渡しと停止を確かめる","許されない op と形の誤りを拒否する","実際の n-gram の学習と評価を連結する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに成果物を書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pipeline  # noqa: E402

ALLOWED = {"make", "use"}


def fake_call(op, args):
    # make は値を作り、use は受け取った値を返す。fail は失敗させる
    if op == "make":
        return {"value": "v" + str(args.get("n", 0))}
    if op == "use":
        return {"got": args.get("x")}
    if op == "fail":
        raise ValueError("失敗しました")
    raise AssertionError(op)


class PipelineTest(unittest.TestCase):
    # {"責務":{"PipelineTest":"手順の実行器の受け渡し・停止・拒否を確かめる"},
    #  "処理":["受け渡し","失敗での停止","形と許可の拒否"],"引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}

    def test_result_flows_into_the_next_argument(self):
        # save_as で保存した結果を ${名前.キー} で後の引数に渡せる
        spec = {"steps": [{"op": "make", "args": {"n": 3}, "save_as": "m"},
                          {"op": "use", "args": {"x": "${m.value}"}}]}
        res = pipeline.run(spec, ALLOWED, fake_call)
        self.assertTrue(res["ok"])
        self.assertEqual(res["steps"][1]["result"], {"got": "v3"})

    def test_run_stops_at_the_first_failure(self):
        # 失敗した手順で止まり、後の手順は実行されない
        spec = {"steps": [{"op": "make"}, {"op": "fail"}, {"op": "use"}]}
        res = pipeline.run(spec, ALLOWED | {"fail"}, fake_call)
        self.assertFalse(res["ok"])
        self.assertEqual(len(res["steps"]), 2)
        self.assertFalse(res["steps"][1]["ok"])

    def test_unallowed_op_and_bad_shape_are_refused(self):
        with self.assertRaises(ValueError):
            pipeline.validate({"steps": [{"op": "rm_everything"}]}, ALLOWED)
        with self.assertRaises(ValueError):
            pipeline.validate({"steps": [{"op": "pipeline_run"}]}, ALLOWED | {"pipeline_run"})
        with self.assertRaises(ValueError):
            pipeline.validate({"steps": [{"op": "make", "save_as": "a"}, {"op": "use", "save_as": "a"}]}, ALLOWED)
        with self.assertRaises(ValueError):
            pipeline.validate({"steps": []}, ALLOWED)

    def test_missing_reference_is_a_failed_step(self):
        # 参照先が無ければ、その手順が失敗として報告される
        spec = {"steps": [{"op": "use", "args": {"x": "${nothing.value}"}}]}
        res = pipeline.run(spec, ALLOWED, fake_call)
        self.assertFalse(res["ok"])
        self.assertIn("参照先", res["steps"][0]["error"])


class PipelineRealOpsTest(unittest.TestCase):
    # {"責務":{"PipelineRealOpsTest":"実際の n-gram の学習と評価を、手順の中で連結できることを確かめる"},
    #  "処理":["n-gram を学習し、その出力 out_dir を評価の表へ渡す"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def test_ngram_train_then_table_in_one_pipeline(self):
        import trainer
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "c.txt"
            corpus.write_text("the quick brown fox jumps over the lazy dog. " * 20, encoding="utf-8")
            spec = {"steps": [
                {"op": "ngram_train", "args": {"dataset": str(corpus), "out_dir": str(root / "ng"), "order": 3}, "save_as": "ng"},
                {"op": "eval_table", "args": {"dataset": str(corpus), "model_dirs": ["${ng.out_dir}"]}},
            ]}
            res = trainer.pipeline_run_op({"spec": spec})
            self.assertTrue(res["ok"])
            self.assertEqual(res["steps"][1]["result"]["best"], str(root / "ng"))


if __name__ == "__main__":
    unittest.main()
