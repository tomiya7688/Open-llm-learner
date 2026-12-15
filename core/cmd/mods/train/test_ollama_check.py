# Ollama の確認と Modelfile からの作成（U3908）の試験。偽の which と run を使い、実際の ollama は使わない。
import os
import subprocess
import tempfile
import unittest

import ollama_check as m


# {"責務":{"_proc":"偽の実行結果（終了コード・標準出力・標準エラー）を作る"},
#  "引数":{"code":"終了コード","out":"標準出力","err":"標準エラー"},"戻り値":{"proc":"subprocess.CompletedProcess 風の値"}}
def _proc(code=0, out="", err=""):
    return subprocess.CompletedProcess(args=[], returncode=code, stdout=out, stderr=err)


class OllamaCheckTest(unittest.TestCase):
    # {"責務":{"test_missing_binary_does_not_run":"ollama が無い時は理由を返し、run を呼ばないことを確かめる"}}
    def test_missing_binary_does_not_run(self):
        calls = []

        def run(*a, **k):
            calls.append(a)
            return _proc()

        res = m.check_ollama(which=lambda name: None, run=run)
        self.assertEqual(res, {"available": False, "reason": "ollama が見つかりません"})
        self.assertEqual(calls, [])

    # {"責務":{"test_present_binary_returns_first_stdout_line":"ollama があれば --version を 10 秒の時限で実行し、標準出力の最初の行を返すことを確かめる"}}
    def test_present_binary_returns_first_stdout_line(self):
        seen = {}

        def run(args, **k):
            seen["args"] = args
            seen["kwargs"] = k
            return _proc(0, "ollama version 0.5.1\nextra\n")

        res = m.check_ollama(which=lambda name: "/usr/bin/ollama", run=run)
        self.assertEqual(res, {"available": True, "version": "ollama version 0.5.1"})
        self.assertEqual(seen["args"], ["ollama", "--version"])
        self.assertEqual(seen["kwargs"]["timeout"], 10)
        self.assertTrue(seen["kwargs"]["capture_output"])
        self.assertTrue(seen["kwargs"]["text"])

    # {"責務":{"test_nonzero_exit_returns_first_stderr_line":"終了コードが 0 以外なら標準エラーの最初の行を理由にすることを確かめる"}}
    def test_nonzero_exit_returns_first_stderr_line(self):
        res = m.check_ollama(
            which=lambda name: "/usr/bin/ollama",
            run=lambda args, **k: _proc(1, "", "\n  broken server\nmore\n"),
        )
        self.assertEqual(res, {"available": False, "reason": "broken server"})

    # {"責務":{"test_timeout_propagates":"時限を超えた時は例外を呼び出し側へ返すことを確かめる"}}
    def test_timeout_propagates(self):
        def run(args, **k):
            raise subprocess.TimeoutExpired(args, k["timeout"])

        with self.assertRaises(subprocess.TimeoutExpired):
            m.check_ollama(which=lambda name: "/usr/bin/ollama", run=run)

    # {"責務":{"test_create_model_runs_expected_command":"正しい名前と存在する Modelfile なら ollama create を正しい引数で実行することを確かめる"}}
    def test_create_model_runs_expected_command(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "Modelfile")
            with open(path, "w", encoding="utf-8") as f:
                f.write("FROM base\n")
            seen = []

            def run(args, **k):
                seen.append(args)
                return _proc(0)

            res = m.create_model("my-model.1", path, run=run)
        self.assertEqual(res, {"created": True, "name": "my-model.1"})
        self.assertEqual(seen, [["ollama", "create", "my-model.1", "-f", path]])

    # {"責務":{"test_create_model_reports_failure":"ollama create が失敗したら created を false にし、標準エラーの最初の行を理由にすることを確かめる"}}
    def test_create_model_reports_failure(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "Modelfile")
            open(path, "w").close()
            res = m.create_model("ok", path, run=lambda args, **k: _proc(1, "", "bad FROM\n"))
        self.assertEqual(res, {"created": False, "reason": "bad FROM"})

    # {"責務":{"test_create_model_rejects_bad_names":"名前の形が合わない時は ValueError を出し、run を呼ばないことを確かめる"}}
    def test_create_model_rejects_bad_names(self):
        bad = ["", "Upper", "-lead", ".dot", "a" * 65, "sp ace", "a/b", "日本語"]
        calls = []
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "Modelfile")
            open(path, "w").close()
            for name in bad:
                with self.subTest(name=name):
                    with self.assertRaises(ValueError):
                        m.create_model(name, path, run=lambda *a, **k: calls.append(a) or _proc())
        self.assertEqual(calls, [])

    # {"責務":{"test_create_model_accepts_64_char_name":"64 文字の名前は通ることを確かめる（境界値）"}}
    def test_create_model_accepts_64_char_name(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "Modelfile")
            open(path, "w").close()
            name = "a" * 64
            res = m.create_model(name, path, run=lambda *a, **k: _proc())
        self.assertEqual(res["name"], name)

    # {"責務":{"test_create_model_rejects_missing_modelfile":"Modelfile が無い時は ValueError を出し、run を呼ばないことを確かめる"}}
    def test_create_model_rejects_missing_modelfile(self):
        calls = []
        with tempfile.TemporaryDirectory() as d:
            missing = os.path.join(d, "none")
            with self.assertRaises(ValueError):
                m.create_model("ok", missing, run=lambda *a, **k: calls.append(a) or _proc())
        self.assertEqual(calls, [])


if __name__ == "__main__":
    unittest.main()
