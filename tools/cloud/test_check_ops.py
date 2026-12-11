#!/usr/bin/env python3
# 学習MODの op の検査（check_ops.py）の試験（U362）。
# {"責務":{"CheckOpsTest":"op の読み取り・Go の入口の検出・試験の有無の検出・main の終了コードを、一時ディレクトリの偽の入力で確かめる"},
#  "処理":["一時フォルダに偽の trainer.py・main.go・試験ファイルを書く","check_ops.ROOT を一時的に差し替えて各関数を呼ぶ","元のファイルは変えない"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけを書く"}}
import contextlib
import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_ops as c  # noqa: E402

TRAINER = """# 偽の学習モジュール
OPS = {
    "train": train,
    "tokenize": tokenize_op,
}

def other():
    pass
"""

MAIN_GO = """package main

func ops() {
	"train":    handler("train"),
	"tokenize": handler("tokenize"),
}
"""


class CheckOpsTest(unittest.TestCase):
    # {"責務":{"CheckOpsTest":"op の検査の各判定を、偽の入力を一時フォルダに置いて確かめる"}}

    def setUp(self):
        # {"責務":{"setUp":"偽の学習フォルダを一時的に作り、検査の ROOT をそこへ差し替える"},"処理":["一時フォルダを作る","ROOT を差し替える登録をする"]}
        self.dir = Path(tempfile.mkdtemp(prefix="check-ops-test-"))
        patcher = mock.patch.object(c, "ROOT", self.dir)
        patcher.start()
        self.addCleanup(patcher.stop)
        (self.dir / "trainer.py").write_text(TRAINER, encoding="utf-8")
        (self.dir / "main.go").write_text(MAIN_GO, encoding="utf-8")
        (self.dir / "test_ops.py").write_text("# train と tokenize の試験\n", encoding="utf-8")

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["作ったフォルダを消す"]}
        shutil.rmtree(self.dir, ignore_errors=True)

    def run_main(self):
        # {"責務":{"run_main":"main を呼び、標準出力と終了コードを返す"},"戻り値":{"code":"main の戻り値","out":"標準出力の文字列"}}
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = c.main()
        return code, buf.getvalue()

    def test_ops_in_trainer_reads_op_names(self):
        # {"責務":{"test_ops_in_trainer_reads_op_names":"OPS の辞書から op の名前だけを読み、関数の定義を拾わないことを確かめる"}}
        self.assertEqual(c.ops_in_trainer(), {"train", "tokenize"})

    def test_ops_in_go_reads_handler_names(self):
        # {"責務":{"test_ops_in_go_reads_handler_names":"main.go の handler(\"op\") の名前だけを読むことを確かめる"}}
        self.assertEqual(c.ops_in_go(), {"train", "tokenize"})

    def test_op_missing_in_go_is_found(self):
        # {"責務":{"test_op_missing_in_go_is_found":"trainer.OPS にあって Go の入口に無い op を見つけることを確かめる"}}
        (self.dir / "trainer.py").write_text(TRAINER.replace('"tokenize": tokenize_op,', '"tokenize": tokenize_op,\n    "bench_table": bench,'), encoding="utf-8")
        code, out = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("Go の入口が無い: bench_table", out)

    def test_op_without_test_is_found(self):
        # {"責務":{"test_op_without_test_is_found":"試験のファイルに名前が現れない op を見つけることを確かめる"}}
        (self.dir / "test_ops.py").write_text("# train だけの試験\n", encoding="utf-8")
        self.assertEqual(c.ops_with_tests({"train", "tokenize"}), {"train"})
        code, out = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("試験に現れない: tokenize", out)

    def test_go_only_op_is_found(self):
        # {"責務":{"test_go_only_op_is_found":"Go の入口だけにあって trainer.OPS に無い op を見つけることを確かめる"}}
        (self.dir / "main.go").write_text(MAIN_GO + 'var _ = handler("extra")\n', encoding="utf-8")
        code, out = self.run_main()
        self.assertEqual(code, 1)
        self.assertIn("trainer.OPS に無い（Go の入口だけ）: extra", out)

    def test_main_returns_zero_when_no_problem(self):
        # {"責務":{"test_main_returns_zero_when_no_problem":"三つの対応が揃っているとき main が 0 を返すことを確かめる"}}
        code, out = self.run_main()
        self.assertEqual(code, 0)
        self.assertIn("問題なし（2 件）", out)


if __name__ == "__main__":
    unittest.main()
