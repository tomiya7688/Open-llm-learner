# neo_stop_seq_check（U8990）の試験。標準ライブラリの unittest だけを使う。
# {"責務": {"module": "停止文字列の検査を、正常系・空の入力・型エラーで試験する"}}
import unittest

from neo_stop_seq_check import neo_stop_seq_check


class NeoStopSeqCheckTest(unittest.TestCase):
    # {"責務": {"NeoStopSeqCheckTest": "停止文字列の検査結果と拒否する入力を試験する"}}

    # 試験名: 空でない文字列の集まりは ok になる
    def test_non_empty_items_are_ok(self):
        # 改行や文章の断片などの空でない停止文字列は ok になる
        self.assertEqual(
            neo_stop_seq_check(["\n", "</s>"]),
            {"ok": True, "problems": []},
        )

    # 試験名: 空のリストは problems に理由が入る（境界）
    def test_empty_list_reports_problem(self):
        # 停止文字列が 1 つも無いと問題として返す
        self.assertEqual(
            neo_stop_seq_check([]),
            {"ok": False, "problems": ["停止文字列が無い"]},
        )

    # 試験名: 空文字の要素は problems に理由が入る
    def test_empty_item_reports_problem(self):
        # 空文字を含むと問題として返す。他の要素があっても同様
        self.assertEqual(
            neo_stop_seq_check(["\n", ""]),
            {"ok": False, "problems": ["空の停止文字列がある"]},
        )

    # 試験名: list 以外や要素の型違いは TypeError になる
    def test_wrong_type_raises_type_error(self):
        # 文字列そのもの、要素の int、要素の bool は TypeError になる
        with self.assertRaises(TypeError):
            neo_stop_seq_check("\n")
        with self.assertRaises(TypeError):
            neo_stop_seq_check(["\n", 1])
        with self.assertRaises(TypeError):
            neo_stop_seq_check([True])


if __name__ == "__main__":
    unittest.main()
