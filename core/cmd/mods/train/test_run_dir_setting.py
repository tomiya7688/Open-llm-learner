# 学習の保存先（永続フォルダ）の設定（Z146）の試験。run_dir.resolve_run_dir と、train-all の op への配線を確かめる。
# 確かめること: (a) 空や None は既定の場所を使い作る、(b) 指定があればその場所を作り、既存の中身は消さない、
# (c) 指定がファイルの場所なら ValueError、(d) 親がファイルなど作れない時は ValueError、(e) 既定の場所が空なら ValueError、
# (f) train_all_op に run_dir を渡すと、その場所が学習の出力先（model_dir）になり、run_dir が無い時は従来どおり out_dir になる。
# 標準ライブラリ unittest のみ。実際の学習は行わず、一時フォルダだけを使う。
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cli_pipeline  # noqa: E402
import run_dir  # noqa: E402
import trainer  # noqa: E402


class ResolveRunDirTest(unittest.TestCase):
    # {"責務":{"ResolveRunDirTest":"resolve_run_dir の振る舞いと、train_all_op への配線を確かめる"},
    #  "処理":["一時フォルダの中で既定の場所と指定の場所を作り、結果と副作用を確かめる","誤りの入力は ValueError になることを確かめる","pipeline_run_op を偽物に差し替えて、出力先の配線を確かめる"],"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダの中だけに書く（tearDown で消す）"}}

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.calls = []

        def fake_run(payload):
            # {"責務":{"fake_run":"pipeline_run_op の偽物。渡された手順を記録し、各手順を成功として返す"},"処理":["spec の手順を記録する","手順ごとに成功の結果を返す"],"引数":{"payload":"pipeline_run_op の引数"},"戻り値":"成功の結果の辞書"}
            self.calls.append(payload["spec"])
            return {"ok": True, "steps": [{"op": s["op"], "ok": True, "result": {}} for s in payload["spec"]["steps"]]}

        self._patch = mock.patch.object(trainer, "pipeline_run_op", side_effect=fake_run)
        self._patch.start()

    def tearDown(self):
        self._patch.stop()
        self._tmp.cleanup()

    def test_none_uses_default_and_creates_it(self):
        # 指定が None なら既定の場所を作って返す
        default = self.root / "default"
        got = run_dir.resolve_run_dir(None, str(default))
        self.assertEqual(got, os.path.abspath(str(default)))
        self.assertTrue(default.is_dir())

    def test_blank_strings_use_default(self):
        # 空文字と空白だけの指定も既定の場所を使う
        default = self.root / "default2"
        for requested in ("", "   "):
            got = run_dir.resolve_run_dir(requested, str(default))
            self.assertEqual(got, os.path.abspath(str(default)))
        self.assertTrue(default.is_dir())

    def test_requested_nested_dir_is_created_and_existing_contents_kept(self):
        # 指定の場所は親も含めて作る。既にある中身（成果物）は消さない
        target = self.root / "a" / "b" / "runs"
        target.mkdir(parents=True)
        keep = target / "model.bin"
        keep.write_text("成果物", encoding="utf-8")
        got = run_dir.resolve_run_dir(str(target), str(self.root / "default"))
        self.assertEqual(got, os.path.abspath(str(target)))
        self.assertEqual(keep.read_text(encoding="utf-8"), "成果物")
        new_nested = self.root / "x" / "y"
        run_dir.resolve_run_dir(str(new_nested), str(self.root / "default"))
        self.assertTrue(new_nested.is_dir())

    def test_requested_file_raises_value_error(self):
        # 指定がファイルの場所なら ValueError（作り直さず、ファイルも消さない）
        f = self.root / "file.txt"
        f.write_text("x", encoding="utf-8")
        with self.assertRaises(ValueError):
            run_dir.resolve_run_dir(str(f), str(self.root / "default"))
        self.assertTrue(f.is_file())

    def test_parent_is_file_raises_value_error(self):
        # 親がファイルでフォルダを作れない時も ValueError
        f = self.root / "blocker"
        f.write_text("x", encoding="utf-8")
        with self.assertRaises(ValueError):
            run_dir.resolve_run_dir(str(f / "child"), str(self.root / "default"))

    def test_blank_default_raises_value_error(self):
        # 既定の場所が空なら ValueError（指定も無い時に決められない）
        with self.assertRaises(ValueError):
            run_dir.resolve_run_dir(None, "  ")

    def test_train_all_uses_run_dir_as_model_dir(self):
        # run_dir を渡すと、その場所が学習の出力先（model_dir）になる
        run = self.root / "saved"
        req = {"dataset": str(self.root / "c.txt"), "out_dir": str(self.root / "model"),
               "package_dir": str(self.root / "pkg"), "run_dir": str(run)}
        res = cli_pipeline.train_all_op(req)
        self.assertEqual(res["artifacts"]["model_dir"], os.path.abspath(str(run)))
        self.assertTrue(run.is_dir())

    def test_train_all_without_run_dir_keeps_out_dir(self):
        # run_dir が無い時は従来どおり out_dir を使い、フォルダも勝手に作らない
        out = self.root / "model"
        req = {"dataset": str(self.root / "c.txt"), "out_dir": str(out), "package_dir": str(self.root / "pkg")}
        res = cli_pipeline.train_all_op(req)
        self.assertEqual(res["artifacts"]["model_dir"], str(out))
        self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
