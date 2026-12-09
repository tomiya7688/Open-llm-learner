# 停止の文字列（stop）の試験。検査・切り方・字の流れでの持ち越し・n-gram の生成と神経の配信での停止を確かめる。
# {"責務":{"module":"stopping の検査と切り方、字の流れでの停止、n-gram と GRU の配信での停止を確かめる"},
#  "処理":["停止の一覧の検査を確かめる","文字列の切り方を確かめる","字ごとに流しても、全体の切り方と同じになるかを確かめる","n-gram の生成で停止すると、停止の手前までになるかを確かめる","GRU の配信で、停止が応答に出ないかを確かめる"]}
import json
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path

import ngram
import stopping


class StoppingUnitTest(unittest.TestCase):
    # {"責務":{"StoppingUnitTest":"停止の部品の単体の試験"}}

    def test_check_stops_accepts_and_refuses(self):
        self.assertEqual(stopping.check_stops(None), [])
        self.assertEqual(stopping.check_stops(["a", "bb"]), ["a", "bb"])
        for bad in ["a", [""], [3], ["x" * 33], ["a"] * 9]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                stopping.check_stops(bad)

    def test_cut_at_first_stop(self):
        self.assertEqual(stopping.cut_at_stop("abcXdeYf", ["Y", "X"]), {"text": "abc", "stopped": True})
        self.assertEqual(stopping.cut_at_stop("abc", ["z"]), {"text": "abc", "stopped": False})

    def test_stream_across_pieces_matches_whole_cut(self):
        text = "hello STOP world"
        for stops in (["STOP"], ["wo", "STOP"], ["zzz"]):
            for chunk in (1, 2, 5):
                with self.subTest(stops=stops, chunk=chunk):
                    st = stopping.StreamStopper(stops)
                    out = []
                    for i in range(0, len(text), chunk):
                        out.append(st.feed(text[i:i + chunk]))
                        if st.done:
                            break
                    out.append(st.finish())
                    want = stopping.cut_at_stop(text, stops)["text"]
                    self.assertEqual("".join(out), want)

    def test_no_stop_gives_everything(self):
        st = stopping.StreamStopper([])
        self.assertEqual(st.feed("abc") + st.finish(), "abc")
        self.assertFalse(st.done)


class NgramStopTest(unittest.TestCase):
    # {"責務":{"NgramStopTest":"n-gram の生成で停止の文字列の手前までを返すことを確かめる"}}

    def test_ngram_generate_stops_before_the_stop_string(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "data.txt"
            data.write_text("xab xab xab xab " * 20, encoding="utf-8")
            out = Path(tmp) / "m"
            ngram.ngram_train({"dataset": str(data), "out_dir": str(out), "order": 3})
            # 次数 3 の表では直前の二字で次を決まるので、接頭句は「xa」にして「b」「 」「x」と続くようにする
            res = ngram.ngram_generate({"model_dir": str(out), "prompt": "xa", "max_new_tokens": 40,
                                        "seed": 0, "stop": ["x"]})
            self.assertTrue(res["stopped"])
            self.assertNotIn("x", res["text"])
            plain = ngram.ngram_generate({"model_dir": str(out), "prompt": "xa", "max_new_tokens": 40, "seed": 0})
            self.assertFalse(plain["stopped"])
            self.assertTrue(plain["text"].startswith(res["text"]))


class ServeNeuralStopTest(unittest.TestCase):
    # {"責務":{"ServeNeuralStopTest":"GRU の配信で停止の文字列が応答に出ないことを確かめる"}}

    def test_stream_stops_and_reports_it(self):
        import serve_neural
        import trainer
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus.txt"
            corpus.write_text("the quick brown fox jumps over the lazy dog. " * 40, encoding="utf-8")
            model_dir = root / "gru"
            trainer.train({"dataset": str(corpus), "out_dir": str(model_dir), "arch": "gru",
                           "d_model": 16, "n_layer": 1, "context": 16, "batch_size": 4,
                           "steps": 2, "device": "cpu"})
            trainer.export_manifest({"model_dir": str(model_dir), "out_path": str(model_dir / "manifest.json")})
            full = trainer.generate({"model_dir": str(model_dir), "prompt": "the ", "max_new_tokens": 12,
                                     "temperature": 0.0, "seed": 1, "device": "cpu"})["continuation"]
            stop_char = full[4]
            srv = serve_neural.start_neural(str(model_dir), "127.0.0.1", 0)
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            try:
                url = f"http://127.0.0.1:{srv.server_address[1]}/generate"
                body = {"prompt": "the ", "max_new_tokens": 12, "temperature": 0.0, "seed": 1,
                        "stop": [stop_char]}
                req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"),
                                             headers={"Content-Type": "application/json"}, method="POST")
                with urllib.request.urlopen(req, timeout=120) as resp:
                    lines = [json.loads(x) for x in resp.read().decode("utf-8").splitlines()]
                self.assertTrue(lines[-1].get("done"))
                self.assertTrue(lines[-1].get("stopped"))
                text = "".join(x["text"] for x in lines if "text" in x)
                self.assertEqual(text, full[:full.index(stop_char)])
            finally:
                srv.shutdown()
                srv.server_close()


if __name__ == "__main__":
    unittest.main()
