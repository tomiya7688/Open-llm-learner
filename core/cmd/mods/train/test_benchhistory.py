#!/usr/bin/env python3
# 評価の履歴（benchhistory）の試験。追記と読み戻しの順序・件数、無いファイル、壊れた行、追記の拒否を確かめる。
# {"責務":{"BenchHistoryTest":"評価の履歴の追記と読み戻しが仕様どおりに動くことを確かめる"},
#  "処理":["一時フォルダをモデルのフォルダにする","偽の評価の結果を追記して順序と項目を見る","件数の制限・無いファイル・壊れた行を見る","追記の誤りを拒否することを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import benchhistory  # noqa: E402
import trainer  # noqa: E402

# benchmark_suite の戻り値に似せた偽の結果。
FAKE_RESULT = {"pass": True, "bench": {"perplexity": 3.5, "dataset_sha256": "ab"},
               "agreement": {"reproducible_rate": 1.0}}


class BenchHistoryTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダをモデルのフォルダとして作る"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.model_dir = Path(self._tmp.name)

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def test_append_then_read_keeps_order_and_fields(self):
        # {"責務":{"test_append_then_read_keeps_order_and_fields":"2件を追記し、古い順に項目つきで読み戻せることを確かめる"}}
        benchhistory.append_history(str(self.model_dir), FAKE_RESULT, "first")
        second = {**FAKE_RESULT, "pass": False}
        benchhistory.append_history(str(self.model_dir), second, "二回目")
        got = benchhistory.read_history(str(self.model_dir), 20)
        self.assertEqual([r["label"] for r in got], ["first", "二回目"])
        self.assertEqual(got[0], {"label": "first", "pass": True, "perplexity": 3.5,
                                  "reproducible_rate": 1.0, "dataset_sha256": "ab"})
        self.assertFalse(got[1]["pass"])

    def test_limit_returns_only_the_last_one(self):
        # {"責務":{"test_limit_returns_only_the_last_one":"件数の制限で末尾の1件だけ返ることを確かめる"}}
        benchhistory.append_history(str(self.model_dir), FAKE_RESULT, "old")
        benchhistory.append_history(str(self.model_dir), FAKE_RESULT, "new")
        got = benchhistory.read_history(str(self.model_dir), 1)
        self.assertEqual([r["label"] for r in got], ["new"])

    def test_missing_file_returns_empty_list(self):
        # {"責務":{"test_missing_file_returns_empty_list":"履歴ファイルが無ければ空のリストを返すことを確かめる"}}
        self.assertEqual(benchhistory.read_history(str(self.model_dir)), [])

    def test_corrupted_line_names_the_line_number(self):
        # {"責務":{"test_corrupted_line_names_the_line_number":"壊れた行を行番号付きの InputError で拒否することを確かめる"}}
        benchhistory.append_history(str(self.model_dir), FAKE_RESULT, "ok")
        with open(self.model_dir / benchhistory.HISTORY_NAME, "a", encoding="utf-8") as f:
            f.write("not json\n")
        with self.assertRaises(trainer.InputError) as ctx:
            benchhistory.read_history(str(self.model_dir))
        self.assertIn("2", str(ctx.exception))

    def test_bad_append_inputs_are_refused(self):
        # {"責務":{"test_bad_append_inputs_are_refused":"空の名前・81字の名前・無いフォルダ・pass の無い結果を拒否することを確かめる"}}
        d = str(self.model_dir)
        with self.assertRaises(trainer.InputError):
            benchhistory.append_history(d, FAKE_RESULT, "")
        with self.assertRaises(trainer.InputError):
            benchhistory.append_history(d, FAKE_RESULT, "x" * 81)
        with self.assertRaises(trainer.InputError):
            benchhistory.append_history(str(self.model_dir / "no_such_dir"), FAKE_RESULT, "a")
        with self.assertRaises(trainer.InputError):
            benchhistory.append_history(d, {"bench": {}}, "a")
        # 拒否した場合は何も書かれないこと。
        self.assertEqual(benchhistory.read_history(d), [])


if __name__ == "__main__":
    unittest.main()
