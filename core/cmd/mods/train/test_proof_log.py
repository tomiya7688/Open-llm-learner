#!/usr/bin/env python3
# 校正の指摘の一覧（proof_log）の試験: 行順の表、未対応の一覧、空の列、不正な入力の拒否、入力を書き換えないこと。
# {"責務":{"ProofLogTest":"proof_table が設計どおりの表と一覧を返し、不正な入力を拒否することを確かめる"},
#  "処理":["行番号順の並びと未対応の一覧を確かめる","空の列と同じ行番号の扱いを確かめる","状態・行番号・指摘・行の形の不正を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import proof_log  # noqa: E402


# {"責務":{"ProofLogTest":"校正の指摘の一覧の試験"},"処理":["表と一覧の形を確かめる","不正な入力の拒否を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
class ProofLogTest(unittest.TestCase):
    def test_table_is_sorted_by_line(self):
        # {"責務":{"test_table_is_sorted_by_line":"行番号順に並ぶことを確かめる"},"処理":["順不同の入力を渡す","行番号の昇順になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        res = proof_log.proof_table([(5, "誤字", "done"), (2, "句読点", "open"), (9, "図番号", "done")])
        self.assertEqual([e["line"] for e in res["table"]], [2, 5, 9])
        self.assertEqual(res["table"][0], {"line": 2, "note": "句読点", "status": "open"})

    def test_open_list_has_only_open_items_in_line_order(self):
        # {"責務":{"test_open_list_has_only_open_items_in_line_order":"未対応の一覧が open だけを行順に持つことを確かめる"},"処理":["open と done を混ぜて渡す","open の行だけが行順で並ぶことを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        res = proof_log.proof_table([(7, "a", "open"), (3, "b", "done"), (1, "c", "open")])
        self.assertEqual([e["line"] for e in res["open"]], [1, 7])
        self.assertTrue(all(e["status"] == "open" for e in res["open"]))

    def test_all_done_gives_empty_open_list(self):
        # {"責務":{"test_all_done_gives_empty_open_list":"全て直した時、未対応の一覧が空になることを確かめる"},"処理":["done だけを渡す","未対応が空の list になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        res = proof_log.proof_table([(1, "a", "done"), (2, "b", "done")])
        self.assertEqual(res["open"], [])
        self.assertEqual(len(res["table"]), 2)

    def test_empty_rows_give_empty_results(self):
        # {"責務":{"test_empty_rows_give_empty_results":"空の列が空の表と空の一覧を返すことを確かめる"},"処理":["空の list を渡す","table と open が空であることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        res = proof_log.proof_table([])
        self.assertEqual(res, {"table": [], "open": []})

    def test_same_line_numbers_are_kept_in_input_order(self):
        # {"責務":{"test_same_line_numbers_are_kept_in_input_order":"同じ行番号の指摘を統合せず、入力の順を保つことを確かめる"},"処理":["同じ行番号の二件を渡す","両方が残り、入力の順になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        res = proof_log.proof_table([(4, "first", "open"), (4, "second", "done")])
        self.assertEqual([e["note"] for e in res["table"]], ["first", "second"])

    def test_unknown_status_is_rejected(self):
        # {"責務":{"test_unknown_status_is_rejected":"done と open 以外の状態を ValueError にすることを確かめる"},"処理":["状態に fixed を渡す","ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            proof_log.proof_table([(1, "a", "fixed")])

    def test_status_is_case_sensitive(self):
        # {"責務":{"test_status_is_case_sensitive":"状態を大文字小文字を区別して判定することを確かめる"},"処理":["DONE を渡す","ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            proof_log.proof_table([(1, "a", "DONE")])

    def test_line_number_must_be_int(self):
        # {"責務":{"test_line_number_must_be_int":"行番号の文字列と bool を TypeError にすることを確かめる"},"処理":["文字列の行番号を渡す","bool の行番号を渡す","どちらも TypeError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(TypeError):
            proof_log.proof_table([("3", "a", "done")])
        with self.assertRaises(TypeError):
            proof_log.proof_table([(True, "a", "done")])

    def test_line_number_must_be_at_least_one(self):
        # {"責務":{"test_line_number_must_be_at_least_one":"行番号 0 を ValueError にすることを確かめる"},"処理":["行番号 0 を渡す","ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            proof_log.proof_table([(0, "a", "open")])

    def test_note_must_be_str(self):
        # {"責務":{"test_note_must_be_str":"指摘が文字列でない時に TypeError にすることを確かめる"},"処理":["数の指摘を渡す","TypeError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(TypeError):
            proof_log.proof_table([(1, 42, "open")])

    def test_row_shape_is_checked(self):
        # {"責務":{"test_row_shape_is_checked":"3 要素でない行を ValueError にすることを確かめる"},"処理":["2 要素の行を渡す","ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            proof_log.proof_table([(1, "open")])

    def test_rows_must_be_list_or_tuple(self):
        # {"責務":{"test_rows_must_be_list_or_tuple":"rows が列でない時に ValueError にすることを確かめる"},"処理":["文字列を rows として渡す","ValueError になることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        with self.assertRaises(ValueError):
            proof_log.proof_table("abc")

    def test_input_is_not_mutated(self):
        # {"責務":{"test_input_is_not_mutated":"入力の列と組が書き換わらないことを確かめる"},"処理":["入力を複製して渡す","元の入力と一致することを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
        rows = [(3, "b", "open"), (1, "a", "done")]
        before = [tuple(r) for r in rows]
        proof_log.proof_table(rows)
        self.assertEqual([tuple(r) for r in rows], before)


if __name__ == "__main__":
    unittest.main()
