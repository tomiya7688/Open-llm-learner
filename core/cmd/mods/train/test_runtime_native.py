#!/usr/bin/env python3
# 純正 Runtime（読込み前の照合・生成・評価）の試験。実際に学習した小さな GRU の成果物を使う。
# {"責務":{"RuntimeNativeTest":"照合の成功と拒否、生成と評価が学習MODの結果と一致することを確かめる"},
#  "処理":["小さな GRU を学習し、manifest を書く","照合の成功・改ざん・形式違いの拒否を確かめる","生成・評価が学習MODの結果と一致するか確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに学習の成果物を書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

try:
    import torch  # noqa: F401
except ImportError:  # PyTorch が無い環境では、この試験を飛ばす
    torch = None


@unittest.skipIf(torch is None, "PyTorch が無いため飛ばす")
class RuntimeNativeTest(unittest.TestCase):
    # {"責務":{"RuntimeNativeTest":"純正 Runtime の照合と、生成・評価の一致を確かめる"},
    #  "処理":["成果物と一覧を作る","改ざん・形式違い・一覧の無い成果物を試す","生成と評価を学習MODと比べる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.corpus = root / "corpus.txt"
        self.corpus.write_text("the quick brown fox jumps over the lazy dog. " * 40, encoding="utf-8")
        self.model_dir = root / "gru"
        trainer.train({"dataset": str(self.corpus), "out_dir": str(self.model_dir), "arch": "gru",
                       "d_model": 16, "n_layer": 1, "context": 16, "batch_size": 4, "steps": 2, "device": "cpu"})
        trainer.export_manifest({"model_dir": str(self.model_dir), "out_path": str(self.model_dir / "manifest.json")})

    def tearDown(self):
        self.tmp.cleanup()

    def gen_req(self):
        return {"model_dir": str(self.model_dir), "prompt": "the ", "max_new_tokens": 8,
                "temperature": 0.0, "seed": 1}

    def test_verified_generate_matches_trainer(self):
        # 照合が通った成果物の生成は、学習MODの生成と同じ結果になる
        self.assertEqual(trainer.runtime_generate(self.gen_req()), trainer.generate(self.gen_req()))

    def test_verified_evaluate_matches_trainer(self):
        # 照合が通った成果物の評価は、学習MODの評価と同じ結果になる
        req = {"model_dir": str(self.model_dir), "dataset": str(self.corpus), "device": "cpu"}
        self.assertEqual(trainer.runtime_evaluate(req), trainer.evaluate(req))

    def test_tampered_weights_are_rejected(self):
        # 重みを書き換えたら、読込み前に INVALID_INPUT として止まる
        with open(self.model_dir / "model.pt", "ab") as f:
            f.write(b"x")
        with self.assertRaises(trainer.InputError):
            trainer.runtime_generate(self.gen_req())

    def test_unknown_manifest_format_is_rejected(self):
        # 形式名や版が違う manifest は読まない
        path = self.model_dir / "manifest.json"
        doc = json.loads(path.read_text(encoding="utf-8"))
        doc["format_version"] = "99"
        path.write_text(json.dumps(doc), encoding="utf-8")
        with self.assertRaises(trainer.InputError):
            trainer.runtime_generate(self.gen_req())

    def test_artifact_without_manifest_still_loads(self):
        # manifest の無い古い成果物は照合せずに生成できる
        (self.model_dir / "manifest.json").unlink()
        self.assertEqual(trainer.verify_manifest(str(self.model_dir)), 0)
        self.assertEqual(trainer.runtime_generate(self.gen_req()), trainer.generate(self.gen_req()))

    def test_batch_generates_each_prompt_in_order(self):
        # バッチは prompts と同じ順に結果を返し、件数の誤りは拒否する
        res = trainer.runtime_generate_batch({"model_dir": str(self.model_dir), "prompts": ["the ", "fox "],
                                              "max_new_tokens": 4, "temperature": 0, "device": "cpu"})
        self.assertEqual(len(res["results"]), 2)
        single = trainer.generate({"model_dir": str(self.model_dir), "prompt": "the ", "max_new_tokens": 4,
                                   "temperature": 0, "device": "cpu"})
        self.assertEqual(res["results"][0]["text"], single["text"])
        with self.assertRaises(trainer.InputError):
            trainer.runtime_generate_batch({"model_dir": str(self.model_dir), "prompts": []})

    def test_stream_text_matches_generate_continuation(self):
        # 逐次生成の連結は、同じ条件の生成の続き（continuation）と一致し、index は増える
        req = {"model_dir": str(self.model_dir), "prompt": "the ", "max_new_tokens": 12,
               "temperature": 0.0, "device": "cpu"}
        res = trainer.runtime_generate_stream(req)
        full = trainer.generate(req)
        self.assertEqual(res["text"], full["continuation"])
        self.assertEqual(res["new_tokens"], 12)
        indexes = [c["index"] for c in res["chunks"]]
        self.assertEqual(indexes, sorted(indexes))
        self.assertTrue(all(c["text"] for c in res["chunks"]))

    def test_stream_emits_each_chunk_as_an_event(self):
        # 逐次生成は、選んだ文字列ごとに EVENT 行を出す（Core へ逐次届く）。最後の結果は連結と一致する
        import io
        import contextlib
        import json as _json
        req = {"model_dir": str(self.model_dir), "prompt": "the ", "max_new_tokens": 10,
               "temperature": 0.0, "device": "cpu"}
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            res = trainer.runtime_generate_stream(req)
        events = [_json.loads(line[len("EVENT: "):]) for line in buf.getvalue().splitlines()
                  if line.startswith("EVENT: ")]
        self.assertEqual([e["name"] for e in events], ["token"] * len(events))
        self.assertEqual(len(events), len(res["chunks"]))
        self.assertEqual("".join(e["data"]["text"] for e in events), res["text"])

    def test_stream_index_is_one_based_and_ends_at_new_tokens(self):
        # 逐次配信の規約: index は 1 から始まって増え、最後の index は生成したトークン数と一致する
        req = {"model_dir": str(self.model_dir), "prompt": "the ", "max_new_tokens": 12,
               "temperature": 0.0, "device": "cpu"}
        res = trainer.runtime_generate_stream(req)
        indexes = [c["index"] for c in res["chunks"]]
        self.assertGreaterEqual(indexes[0], 1)
        self.assertEqual(indexes[-1], res["new_tokens"])
        self.assertEqual(indexes, sorted(set(indexes)))

    def test_stream_invalid_request_emits_no_events(self):
        # 規約: 要求が不正なら、一つも EVENT を出さずに INVALID_INPUT で止まる（途中の結果を残さない）
        import io
        import contextlib
        req = {"model_dir": str(self.model_dir), "prompt": "the ", "max_new_tokens": 0,
               "temperature": 0.0, "device": "cpu"}
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            with self.assertRaises(trainer.InputError):
                trainer.runtime_generate_stream(req)
        self.assertNotIn("EVENT: ", buf.getvalue())

    def test_stream_rejects_tampered_weights(self):
        # 逐次生成も、読込み前の照合で改ざんを拒否する
        path = self.model_dir / "model.pt"
        with open(path, "ab") as f:
            f.write(b"x")
        req = {"model_dir": str(self.model_dir), "prompt": "the ", "max_new_tokens": 4,
               "temperature": 0.0, "device": "cpu"}
        with self.assertRaises(trainer.InputError):
            trainer.runtime_generate_stream(req)

    def test_determinism_is_reported_for_fixed_seed(self):
        # 同じ seed で温度を使っても、二回の結果は一致する
        res = trainer.runtime_determinism({"model_dir": str(self.model_dir), "prompt": "the ",
                                           "max_new_tokens": 6, "temperature": 0.8, "seed": 3, "device": "cpu"})
        self.assertTrue(res["same"])
        self.assertIn("text", res)


if __name__ == "__main__":
    unittest.main()
