#!/usr/bin/env python3
# 利用者像の根拠表の検査（check_persona_gaps.py）の判定を、OK・要確認・リンク切れの例で確かめる試験。
# {"責務":{"CheckPersonaGapsTest":"根拠表の検査が、正しい表を通し、形式の誤り・根拠の語の欠け・リンク切れ・実装済みの表示の欠けを見つけることを確かめる"},
#  "処理":["一時フォルダに小さな設計書と参照先を書く","検査の関数と main の結果を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけを書く（実際の docs/design は読まない）"}}
import contextlib
import io
import shutil
import tempfile
import unittest
from pathlib import Path

import check_persona_gaps as cpg

HEADER = "| 記号 | 足りない要素 | 根拠（設計書） |\n| --- | --- | --- |\n"
TARGET = "target.md"


class CheckPersonaGapsTest(unittest.TestCase):
    # {"責務":{"CheckPersonaGapsTest":"根拠表の検査の誤りの種類ごとに、判定が正しいことを確かめる"},
    #  "処理":["setUp で一時フォルダに参照先の設計書を作る","各試験で利用者像の設計書を一つ書いて検査する"]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダを用意し、参照先の設計書を一つ置く"},"処理":["一時フォルダを作る","参照先の設計書を書く","後で消す登録をする"]}
        self.dir = Path(tempfile.mkdtemp(prefix="check-persona-gaps-test-"))
        (self.dir / TARGET).write_text("# 参照先\n", encoding="utf-8")

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["作ったフォルダを消す"]}
        shutil.rmtree(self.dir, ignore_errors=True)

    def write_persona(self, body, heading_lines=True):
        # {"責務":{"write_persona":"根拠表を含む利用者像の設計書を一時フォルダに書く"},
        #  "処理":["見出しと表の本文をつなぐ","user-personas-t.md として書く"],
        #  "引数":{"body":"表の本文（行の文字列）","heading_lines":"見出しを書くかどうか"},"戻り値":"書いたファイルのパス"}
        text = "# 想定する利用者\n\n"
        if heading_lines:
            text += "## 足りない要素の根拠\n\n" + HEADER + body
        path = self.dir / "user-personas-t.md"
        path.write_text(text, encoding="utf-8")
        return path

    def run_check(self, body, heading_lines=True):
        # {"責務":{"run_check":"設計書を書き、照合の結果一覧を返す"},
        #  "処理":["write_persona で設計書を書く","check_file で照合する"],
        #  "引数":{"body":"表の本文","heading_lines":"見出しを書くかどうか"},"戻り値":"(記号, 判定, 理由, ファイル名) のリスト"}
        path = self.write_persona(body, heading_lines)
        return cpg.check_file(path, self.dir)

    def test_valid_row_is_ok(self):
        # {"責務":{"test_valid_row_is_ok":"正しい行が OK になることを確かめる"}}
        body = f"| M1（実装済み: U1401） | 保存の画面 | [参照]({TARGET})（op は実装済み、画面は未実装） |\n"
        results = self.run_check(body)
        self.assertEqual([(r[0], r[1]) for r in results], [("M1", cpg.OK)], results)

    def test_wrong_column_count_needs_check(self):
        # {"責務":{"test_wrong_column_count_needs_check":"列の数が 3 つでない行が要確認になることを確かめる"}}
        body = f"| M2 | 要素 |\n"
        results = self.run_check(body)
        self.assertEqual(results[0][1], cpg.NEEDS, results)
        self.assertIn("列が 3 つ", results[0][2])

    def test_missing_keyword_needs_check(self):
        # {"責務":{"test_missing_keyword_needs_check":"根拠に未実装・未対応・未定の語が無い行が要確認になることを確かめる"}}
        body = f"| M3 | 要素 | [参照]({TARGET})（説明のみ） |\n"
        results = self.run_check(body)
        self.assertEqual(results[0][1], cpg.NEEDS, results)
        self.assertIn("未実装", results[0][2])

    def test_broken_link_is_found(self):
        # {"責務":{"test_broken_link_is_found":"存在しない設計書へのリンクがリンク切れになることを確かめる"}}
        body = "| M4 | 要素 | [参照](no-such-doc.md)（未実装） |\n"
        results = self.run_check(body)
        self.assertEqual(results[0][1], cpg.BROKEN, results)

    def test_done_mark_without_symbol_display_needs_check(self):
        # {"責務":{"test_done_mark_without_symbol_display_needs_check":"根拠に実装済みとあるのに記号の欄に表示が無い行が要確認になることを確かめる"}}
        body = f"| M5 | 要素 | [参照]({TARGET})（実装済み。画面は未実装） |\n"
        results = self.run_check(body)
        self.assertEqual(results[0][1], cpg.NEEDS, results)
        self.assertIn("実装済み", results[0][2])

    def test_wrong_header_needs_check(self):
        # {"責務":{"test_wrong_header_needs_check":"見出しの列名が違う表が要確認になることを確かめる"}}
        text_body = f"| 番号 | 要素 | 根拠 |\n| --- | --- | --- |\n| M6 | 要素 | [参照]({TARGET})（未定） |\n"
        path = self.dir / "user-personas-t.md"
        path.write_text("## 足りない要素の根拠\n\n" + text_body, encoding="utf-8")
        results = cpg.check_file(path, self.dir)
        self.assertTrue(any(r[1] == cpg.NEEDS and "見出しの形式" in r[2] for r in results), results)

    def test_file_without_heading_is_ignored(self):
        # {"責務":{"test_file_without_heading_is_ignored":"見出しの無い設計書は検査の対象外になることを確かめる"}}
        results = self.run_check("", heading_lines=False)
        self.assertEqual(results, [])

    def test_main_exit_codes_and_one_line_per_symbol(self):
        # {"責務":{"test_main_exit_codes_and_one_line_per_symbol":"全件 OK なら 0、要確認・リンク切れがあれば 1 になり、記号ごとに一行出ることを確かめる"}}
        ok_body = f"| M1（実装済み: U1） | 要素 | [参照]({TARGET})（op は実装済み、画面は未実装） |\n"
        self.write_persona(ok_body)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = cpg.main([str(self.dir)])
        self.assertEqual(code, 0, buf.getvalue())
        self.assertIn("M1: OK", buf.getvalue())
        self.assertIn("OK 1、要確認 0、リンク切れ 0", buf.getvalue())

        bad_body = ok_body + "| M2 | 要素 | [参照](no-such-doc.md)（未定） |\n"
        self.write_persona(bad_body)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = cpg.main([str(self.dir)])
        self.assertEqual(code, 1, buf.getvalue())
        lines = [line for line in buf.getvalue().splitlines() if line.startswith("user-personas-t.md M")]
        self.assertEqual(len(lines), 2, buf.getvalue())
        self.assertIn("M2: リンク切れ", buf.getvalue())


if __name__ == "__main__":
    unittest.main()


class ReadTableSkipsIntroTests(unittest.TestCase):
    # {"責務":{"ReadTableSkipsIntroTests":"見出しと表の間の説明文を飛ばして表を読むことを確かめる"},
    #  "処理":["見出しの直後に説明文を置いた入力で表の行数を確かめる"],"引数":{},"戻り値":"なし"}
    def test_intro_paragraph_between_heading_and_table_is_skipped(self):
        # 見出しの後に説明文があっても、表の行が読めること
        from check_persona_gaps import read_table, HEADING
        lines = [HEADING, "", "確かめ方の説明。", "", "| 記号 | 足りない要素 | 根拠（設計書） |", "| --- | --- | --- |", "| M1 | a | b |"]
        result = read_table(lines)
        self.assertIsNotNone(result)
        header, rows = result
        self.assertEqual(header, ["記号", "足りない要素", "根拠（設計書）"])
        self.assertEqual(len(rows), 1)


class CheckPersonaAgesTests(unittest.TestCase):
    # {"責務":{"CheckPersonaAgesTests":"人物像の年齢を persona_ages_*.txt と照合する判定が正しいことを確かめる"},
    #  "処理":["一時フォルダに persona_ages 形式の行を書く","年齢の欄の形式ごとに check_age_row の判定を確かめる"],
    #  "引数":{},"戻り値":"なし","副作用":{"ファイル":"一時ディレクトリだけを書く"}}

    def setUp(self):
        # {"責務":{"setUp":"年齢の一覧を読む一時フォルダを用意する"},"処理":["一時フォルダを作る","二つの書式の年齢の行を書く"]}
        self.dir = Path(tempfile.mkdtemp(prefix="check-persona-ages-test-"))
        (self.dir / "persona_ages_1.txt").write_text("P1 30\nP2 41歳\nP3 12\nP3 13\nP4 90\n", encoding="utf-8")
        self.ages = cpg.load_age_map(self.dir)
        self.separate = ["番号", "職業", "年齢", "PC・資源"]
        self.combined = ["番号", "職業 年齢", "PC・資源"]

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["作ったフォルダを消す"]}
        shutil.rmtree(self.dir, ignore_errors=True)

    def check(self, header, cells):
        # {"責務":{"check":"見出しと行から年齢の欄を決め、判定を返す"},
        #  "処理":["find_age_column で年齢の列を決める","check_age_row を呼ぶ"],
        #  "引数":{"header":"表の見出し","cells":"表の一行"},"戻り値":"check_age_row の戻り値"}
        return cpg.check_age_row(cells, 1, self.ages, cpg.find_age_column(header))

    def test_load_age_map_accepts_both_formats(self):
        # {"責務":{"test_load_age_map_accepts_both_formats":"歳の有無の両方の書式を読むことを確かめる"}}
        self.assertEqual(self.ages["P1"], [30])
        self.assertEqual(self.ages["P2"], [41])

    def test_matching_separate_column_is_ok(self):
        # {"責務":{"test_matching_separate_column_is_ok":"一致する年齢の列が OK になることを確かめる"}}
        self.assertEqual(self.check(self.separate, ["P1", "職業", "30歳", "x"])[1], cpg.OK)

    def test_combined_column_is_read_from_job_cell(self):
        # {"責務":{"test_combined_column_is_read_from_job_cell":"職業の欄の末尾の年齢が読まれることを確かめる"}}
        self.assertEqual(self.check(self.combined, ["P2", "小学生 41歳", "x"])[1], cpg.OK)

    def test_mismatch_needs_check(self):
        # {"責務":{"test_mismatch_needs_check":"表と persona_ages の年齢が違えば要確認になることを確かめる"}}
        status, reason = self.check(self.separate, ["P1", "職業", "31歳", "x"])[1:]
        self.assertEqual(status, cpg.NEEDS)
        self.assertIn("一致しない", reason)

    def test_out_of_range_needs_check(self):
        # {"責務":{"test_out_of_range_needs_check":"10〜80 の範囲外の年齢が要確認になることを確かめる"}}
        self.assertEqual(self.check(self.separate, ["P4", "職業", "90歳", "x"])[1], cpg.NEEDS)

    def test_missing_or_duplicate_line_needs_check(self):
        # {"責務":{"test_missing_or_duplicate_line_needs_check":"年齢の行の無い人と重複する人が要確認になることを確かめる"}}
        self.assertIn("行が", self.check(self.separate, ["P9", "職業", "20歳", "x"])[2])
        self.assertIn("複数", self.check(self.separate, ["P3", "職業", "12歳", "x"])[2])
