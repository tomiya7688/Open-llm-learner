#!/usr/bin/env python3
# 学習ループからの再配分の周期の呼び出し（U920）の試験。省略時の同一性、every ごとの呼び出し、開始前の拒否、失敗の非伝播を確かめる。
# {"責務":{"RecycleLoopTest":"train の recycle 要求が、既定で無効・every ごとに run_cycle を呼ぶ・不正を開始前に拒否・周期の失敗で止まらないことを確かめる"},
#  "処理":["recycle 省略時の結果を二回の学習で比べる","run_cycle を数える関数に差し替えて呼ばれた反復を見る","不正な every・周期の入力で out_dir が作られないことを見る","run_cycle を失敗させても学習の結果が変わらないことを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recycle  # noqa: E402
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 32, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "steps": 6}


class RecycleLoopTest(unittest.TestCase):
    # {"責務":{"RecycleLoopTest":"train への recycle の接続を確かめる"},"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"学習データを作る"},"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "data.txt"
        self.data.write_text("the cat sat on the mat. " * 40, encoding="utf-8")

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def run_train(self, name, **extra):
        # {"責務":{"run_train":"out_dir を name にして学習し、結果と成果物の重みのバイト列を返す"},"引数":{"name":"フォルダ名","extra":"追加の要求"},"戻り値":{"pair":"(結果, 重みのバイト列)"}}
        out = self.root / name
        res = trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(out), **extra})
        return res, (out / "model.pt").read_bytes()

    def test_default_unchanged(self):
        # recycle を省略した学習は、結果・重みが同じで、recycle の記録も出ない
        a, wa = self.run_train("a")
        b, wb = self.run_train("b")
        for key in ("valid_loss", "final_train_loss", "parameters", "steps"):
            self.assertEqual(a[key], b[key])
        self.assertEqual(wa, wb)
        self.assertNotIn("recycle", a)
        log = json.loads((self.root / "a" / "train_log.json").read_text(encoding="utf-8"))
        self.assertNotIn("recycle", log)

    def test_every_calls_cycle_at_fixed_steps(self):
        # every=2・steps=6 なら 2 と 4 の反復で呼ばれ（最後の反復では呼ばない）、結果と重みは省略時と同じ
        calls = []

        def fake(req):
            calls.append(dict(req))
            return {"verdict": "rollback", "reason": "x", "reinit_channels": 0}

        base, wbase = self.run_train("base")
        with mock.patch.object(recycle, "run_cycle", fake):
            res, w = self.run_train("on", recycle={"every": 2, "budget": 3})
        self.assertEqual(len(calls), 2)
        self.assertEqual([r["step"] for r in res["recycle"]], [2, 4])
        self.assertTrue(all(r["ok"] for r in res["recycle"]))
        self.assertEqual(calls[0]["budget"], 3)
        self.assertEqual(calls[0]["dataset"], str(self.data))
        self.assertEqual(res["valid_loss"], base["valid_loss"])
        self.assertEqual(w, wbase)
        log = json.loads((self.root / "on" / "train_log.json").read_text(encoding="utf-8"))
        self.assertEqual(len(log["recycle"]), 2)
        self.assertEqual([p.name for p in (self.root / "on").glob("recycle_work_*")], [])

    def test_real_cycle_runs(self):
        # 実物の run_cycle も一回まわり、記録に判定が入り、学習の重みは変わらない
        base, wbase = self.run_train("base")
        res, w = self.run_train("real", recycle={"every": 3})
        self.assertEqual(len(res["recycle"]), 1)
        self.assertEqual(res["recycle"][0]["step"], 3)
        self.assertEqual(w, wbase)

    def test_bad_settings_rejected_before_training(self):
        # 不正な every・不正な周期の入力は、out_dir を作る前に InputError で拒否する
        cases = [{"every": 0}, {"every": -1}, {"every": True}, {"every": 1.5}, {"every": "2"}, {},
                 {"every": 2, "budget": -1}, {"every": 2, "budget": True}, {"every": 2, "budget": "x"},
                 {"every": 2, "focus_steps": 5}, {"every": 2, "seed": 1}, {"every": 2, "dataset": "x"}]
        for i, spec in enumerate(cases + ["str", 3]):
            out = self.root / f"bad{i}"
            with self.subTest(spec=spec):
                with self.assertRaises(trainer.InputError):
                    trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(out), "recycle": spec})
                self.assertFalse(out.exists())

    def test_bad_cycle_input_rejected(self):
        # 周期の入力が recycle_cycle 操作と同じ検査で拒否される（dataset が空・seed が不正）
        for extra in ({"dataset": ""}, {"seed": "x"}):
            out = self.root / "badc"
            with self.subTest(extra=extra):
                with self.assertRaises(trainer.InputError):
                    trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(out), "recycle": {"every": 2}, **extra})
                self.assertFalse(out.exists())

    def test_cycle_failure_does_not_stop_training(self):
        # 周期が例外を出しても学習は最後まで進み、理由が記録に残り、結果は省略時と同じ
        base, wbase = self.run_train("base")

        def boom(req):
            raise RuntimeError("cycle exploded")

        with mock.patch.object(recycle, "run_cycle", boom):
            res, w = self.run_train("fail", recycle={"every": 2})
        self.assertEqual([r["ok"] for r in res["recycle"]], [False, False])
        self.assertEqual(res["recycle"][0]["error"], "RuntimeError")
        self.assertIn("cycle exploded", res["recycle"][0]["reason"])
        self.assertEqual(res["valid_loss"], base["valid_loss"])
        self.assertEqual(w, wbase)


if __name__ == "__main__":
    unittest.main()
