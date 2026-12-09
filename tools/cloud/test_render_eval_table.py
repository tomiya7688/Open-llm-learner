#!/usr/bin/env python3
# 評価の表（render_eval_table.sh）の並べ方と書式を確かめる試験（U79）。
# {"責務":{"RenderEvalTableTest":"失敗を先頭に並べ、通過と参考は入れた順のまま、参考の時間は秒を付けないことを確かめる"},
#  "処理":["行の TSV を一時フォルダに書き、表の出力を、期待する行と照らす"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダだけを書く"}}
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "render_eval_table.sh"


# {"責務":{"render":"行の TSV から表の行（見出しの後）を作る"},"引数":{"rows":"行の TSV の文字列"},
#  "戻り値":{"lines":"表の行の一覧（見出し二行を除く）"},"エラー":"スクリプトが失敗すると例外にする"}
def render(rows):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "rows.tsv"
        path.write_text(rows, encoding="utf-8")
        out = subprocess.run(["bash", str(SCRIPT), str(path)], capture_output=True, text=True, check=True).stdout
    return out.splitlines()[2:]


class RenderEvalTableTest(unittest.TestCase):
    # {"責務":{"test_failures_come_first":"失敗の行は、通過や参考より先に並ぶことを確かめる"}}
    def test_failures_come_first(self):
        lines = render("PASS\ta\t1\tok\n失敗\tb\t2\tboom\n参考\tc\t-\tref\n")
        self.assertIn("失敗", lines[0])
        self.assertEqual([line.split(" | ")[0].lstrip("| ") for line in lines], ["b", "a", "c"])

    # {"責務":{"test_passes_keep_order":"通過の行は、入れた順のまま並ぶことを確かめる"}}
    def test_passes_keep_order(self):
        lines = render("PASS\tfirst\t1\tok\nPASS\tsecond\t3\tok\n")
        self.assertEqual([line.split(" | ")[0].lstrip("| ") for line in lines], ["first", "second"])

    # {"責務":{"test_reference_has_no_seconds":"参考の行は、時間に「秒」を付けず「-」と書くことを確かめる"}}
    def test_reference_has_no_seconds(self):
        lines = render("参考\tsize\t-\tdiff\n")
        self.assertIn("| - |", lines[0])
        self.assertNotIn("-秒", lines[0])

    # {"責務":{"test_failure_shows_seconds":"失敗の行は、時間を「秒」付きで書くことを確かめる"}}
    def test_failure_shows_seconds(self):
        lines = render("失敗\tx\t7\tboom\n")
        self.assertIn("| 7秒 |", lines[0])


if __name__ == "__main__":
    unittest.main()
