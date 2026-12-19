# 学習画面の train-all の op（W25。cli_pipeline.train_all_op）の試験。trainer.pipeline_run_op を偽物に差し替え、
# 確かめること: (a) 必須の欄が空なら ValueError、(b) 配信なしの手順が学習・パッケージ化の順になり、成果物の場所を返す、
# (c) 配信の形式と書き出し先があれば配信の手順が付く、(d) 配信の書き出し先が無い時は ValueError、(e) serve_main の許可リストに train_all がある。
# 標準ライブラリ unittest のみ。実際の学習は行わず、一時フォルダだけを使う。
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cli_pipeline  # noqa: E402
import serve_main  # noqa: E402
import trainer  # noqa: E402


class TrainAllOpTest(unittest.TestCase):
    # {"責務":{"TrainAllOpTest":"学習画面の train-all の op が検査し、既存の pipeline_run_op に手順を渡して成果物の場所を返すことを確かめる"},
    #  "処理":["pipeline_run_op を偽物に差し替えて渡された手順を記録する","検査の誤りと正常な手順の両方を確かめる"],"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダ"}}

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        root = Path(self._tmp.name)
        self.req = {
            "dataset": str(root / "c.txt"),
            "out_dir": str(root / "model"),
            "package_dir": str(root / "pkg"),
        }
        self.calls = []
        self.train_result = None  # 学習の段階の結果（None なら空の結果。止まりの試験で辞書を入れる）
        self.train_ok = True  # False なら学習の段階を失敗させる

        def fake_run(payload):
            # {"責務":{"fake_run":"pipeline_run_op の偽物。渡された手順を記録し、学習の段階は設定どおり、それ以外は成功の結果を返す"},"引数":{"payload":"{spec}"},"戻り値":"{ok, steps}"}
            self.calls.append(payload["spec"])
            out = []
            for s in payload["spec"]["steps"]:
                if s["op"] in (cli_pipeline.TRAIN_OP, cli_pipeline.NEURAL_TRAIN_OP):
                    if not self.train_ok:
                        out.append({"op": s["op"], "ok": False, "error": "学習に失敗"})
                        return {"ok": False, "steps": out}
                    out.append({"op": s["op"], "ok": True, "result": self.train_result or {}})
                else:
                    out.append({"op": s["op"], "ok": True, "result": {}})
            return {"ok": True, "steps": out}

        self._patch = mock.patch.object(trainer, "pipeline_run_op", side_effect=fake_run)
        self._patch.start()

    def tearDown(self):
        self._patch.stop()
        self._tmp.cleanup()

    def test_empty_required_field_is_rejected_without_running(self):
        # 必須の欄が空なら、手順を実行せずに ValueError にする
        bad = dict(self.req, dataset="  ")
        with self.assertRaises(ValueError):
            cli_pipeline.train_all_op(bad)
        self.assertEqual(self.calls, [])

    def _ops(self):
        # 呼び出しの手順（学習とパッケージ化は二回に分けて渡る）を順に連結した op の名前一覧
        return [s["op"] for c in self.calls for s in c["steps"]]

    def test_without_export_runs_train_then_package_and_reports_artifacts(self):
        # 配信なしは学習とパッケージ化の二手順。成果物の場所と配信なし（None）を返す
        res = cli_pipeline.train_all_op(self.req)
        ops = self._ops()
        self.assertEqual(ops, [cli_pipeline.TRAIN_OP, cli_pipeline.PACKAGE_OP])
        self.assertTrue(res["ok"])
        self.assertEqual(res["artifacts"]["model_dir"], self.req["out_dir"])
        self.assertEqual(res["artifacts"]["package_dir"], self.req["package_dir"])
        self.assertIsNone(res["artifacts"]["export_dir"])

    def test_export_target_adds_export_step(self):
        # 配信の形式と書き出し先があれば、配信の手順が最後に付く
        export_dir = str(Path(self._tmp.name) / "export")
        res = cli_pipeline.train_all_op(dict(self.req, export_target="ollama", export_dir=export_dir))
        ops = self._ops()
        self.assertEqual(ops[-1], cli_pipeline.EXPORT_OP)
        self.assertEqual(res["artifacts"]["export_dir"], export_dir)
        self.assertTrue(res["ok"])
        self.assertEqual([e["index"] for e in res["steps"]], [1, 2, 3])  # 二回に分けても番号は通し番号

    def test_export_target_without_dir_is_rejected(self):
        # 配信の形式だけで書き出し先が無い時は ValueError（手順は実行しない）
        with self.assertRaises(ValueError):
            cli_pipeline.train_all_op(dict(self.req, export_target="ollama"))
        self.assertEqual(self.calls, [])

    def test_ngram_paused_outside_window_skips_package_and_reports_reason(self):
        # N-gram が時間帯の外で止まったら、パッケージ化と配信を作らず、理由 outside_window を結果に出す
        self.train_result = {"paused_by_gate": True, "paused": True, "reason": "outside_window", "out_dir": self.req["out_dir"]}
        export_dir = str(Path(self._tmp.name) / "export")
        res = cli_pipeline.train_all_op(dict(self.req, export_target="ollama", export_dir=export_dir))
        self.assertEqual(self._ops(), [cli_pipeline.TRAIN_OP])  # 学習だけが動き、後続は渡されない
        self.assertFalse(res["ok"])
        self.assertTrue(res["paused"])
        self.assertEqual(res["reason"], "outside_window")
        self.assertEqual(res["skipped"], [cli_pipeline.PACKAGE_OP, cli_pipeline.EXPORT_OP])
        self.assertIsNone(res["artifacts"]["package_dir"])
        self.assertIsNone(res["artifacts"]["export_dir"])
        self.assertEqual(res["artifacts"]["model_dir"], self.req["out_dir"])
        self.assertFalse(Path(self.req["package_dir"]).exists())  # パッケージのフォルダも作られない

    def test_gru_paused_by_window_skips_package(self):
        # gru が時間帯（枠）の境界で止まった時も同じく、パッケージ化は作らず理由を返す
        self.train_result = {"paused_by_window": True, "reason": "resume_wait"}
        res = cli_pipeline.train_all_op(dict(self.req, arch="gru"))
        self.assertEqual(self._ops(), [cli_pipeline.NEURAL_TRAIN_OP])
        self.assertTrue(res["paused"])
        self.assertEqual(res["reason"], "resume_wait")
        self.assertIsNone(res["artifacts"]["package_dir"])

    def test_train_failure_does_not_run_package(self):
        # 学習が失敗したら、従来どおり止めて報告する。パッケージ化は動かず、止まりとは扱わない
        self.train_ok = False
        res = cli_pipeline.train_all_op(self.req)
        self.assertEqual(self._ops(), [cli_pipeline.TRAIN_OP])
        self.assertFalse(res["ok"])
        self.assertNotIn("paused", res)
        self.assertEqual(len(res["steps"]), 1)

    def test_paused_reason_reads_only_pause_markers(self):
        # 止まりの印（paused_by_gate・paused_by_window）が無い結果や辞書以外は理由を返さない
        self.assertIsNone(cli_pipeline.paused_reason({"out_dir": "x"}))
        self.assertIsNone(cli_pipeline.paused_reason(None))
        self.assertEqual(cli_pipeline.paused_reason({"paused_by_gate": True, "reason": "outside_window"}), "outside_window")
        self.assertEqual(cli_pipeline.paused_reason({"paused_by_window": True}), "paused")

    def test_window_text_is_passed_to_train_step_as_run_window(self):
        # 画面の window（文字列 22-7）は学習の段階の run_window {start, end} に変わり、実行される（Z92）
        cli_pipeline.train_all_op(dict(self.req, window=" 22-7 "))
        self.assertEqual(self.calls[0]["steps"][0]["args"]["run_window"], {"start": 22, "end": 7})

    def test_invalid_window_is_rejected_with_reason_before_running(self):
        # 範囲外・開始と終了が同じ・形の誤りは、理由つきの ValueError にし、手順を一つも実行しない（Z92）
        cases = {"24-3": "0〜23", "5-5": "別の時", "22時": "開始-終了", "99-1": "0〜23"}
        for text, reason in cases.items():
            with self.subTest(window=text):
                with self.assertRaises(ValueError) as cm:
                    cli_pipeline.train_all_op(dict(self.req, window=text))
                self.assertIn(reason, str(cm.exception))
        self.assertEqual(self.calls, [])

    def test_run_window_dict_is_checked_too(self):
        # 従来の辞書の形（run_window）も範囲外と同じ時を拒否し、正しい値は通す（既存の正しい値の動作は変えない）
        with self.assertRaises(ValueError):
            cli_pipeline.train_all_op(dict(self.req, run_window={"start": 25, "end": 3}))
        with self.assertRaises(ValueError):
            cli_pipeline.train_all_op(dict(self.req, run_window={"start": 4, "end": 4}))
        self.assertEqual(self.calls, [])
        cli_pipeline.train_all_op(dict(self.req, run_window={"start": 22, "end": 7}))
        self.assertEqual(self.calls[0]["steps"][0]["args"]["run_window"], {"start": 22, "end": 7})

    def test_empty_window_keeps_old_behavior(self):
        # 時間帯が空（window が空文字・無し）なら手順は変えない（従来どおり run_window を入れない）
        cli_pipeline.train_all_op(dict(self.req, window="  "))
        self.assertNotIn("run_window", self.calls[0]["steps"][0]["args"])

    def test_learn_op_allowlist_contains_train_all(self):
        # 学習画面の許可リストに train_all があり、op の関数が呼べる
        self.assertIn("train_all", serve_main.LEARN_OPS)
        self.assertTrue(callable(cli_pipeline.train_all_op))


if __name__ == "__main__":
    unittest.main()
