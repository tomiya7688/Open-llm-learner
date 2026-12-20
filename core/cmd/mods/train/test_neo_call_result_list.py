# neo_call_result_list の試験。標準ライブラリの unittest だけを使う。
# {"責務": {"module": "neo_call の結果の列を一覧の行に整形する neo_call_result_rows を、空の列・1件・値が欠けた件で試験する"}}
import unittest

from neo_call_result_list import neo_call_result_rows


# {
#   "責務": { "NeoCallResultRowsTest": "neo_call_result_rows の空の列・1件・値が欠けた件の出力を試験する" }
# }
class NeoCallResultRowsTest(unittest.TestCase):

    # 試験名: 空の列は空の行の列を返す
    def test_empty_list_returns_empty_rows(self):
        # 表示する結果が無いので、行も無い
        self.assertEqual(neo_call_result_rows([]), [])

    # 試験名: 1件の成功は番号・成功・値の行を返す
    def test_single_success_returns_one_row_with_value(self):
        # 3661 秒の結果を 1 件渡すと、1 行の成功の文字列になる
        results = [{"ok": True, "value": "01:01:01"}]
        self.assertEqual(neo_call_result_rows(results), ["1: 成功 - 01:01:01"])

    # 試験名: 値が欠けた件は「なし」と表示し、例外にしない
    def test_missing_or_none_value_is_shown_as_none(self):
        # value が無い成功と、value が None の成功は、どちらも「なし」になる
        results = [
            {"ok": True},
            {"ok": True, "value": None},
        ]
        self.assertEqual(
            neo_call_result_rows(results),
            ["1: 成功 - なし", "2: 成功 - なし"],
        )

    # 試験名: 失敗の件は error を表示し、error が無ければ「なし」にする
    def test_failure_shows_error_or_none(self):
        # 許可外の名前の失敗と、error が無い失敗を並べる
        results = [
            {"ok": False, "error": "not_allowed"},
            {"ok": False},
        ]
        self.assertEqual(
            neo_call_result_rows(results),
            ["1: 失敗 - not_allowed", "2: 失敗 - なし"],
        )

    # 試験名: 列でない入力と、辞書でない項目は例外にせず整形する
    def test_non_list_and_non_dict_items_do_not_raise(self):
        # 列でない入力は空の列、辞書でない項目は失敗の「なし」になる
        self.assertEqual(neo_call_result_rows(None), [])
        self.assertEqual(neo_call_result_rows(["abc"]), ["1: 失敗 - なし"])


if __name__ == "__main__":
    unittest.main()
