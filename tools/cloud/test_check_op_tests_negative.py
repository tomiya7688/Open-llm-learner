#!/usr/bin/env python3
# check_op_tests.py の負例（U679）の試験。試験の無い op を、存在しない名前で検出することを確かめる。
# {"責務":{"CheckOpTestsNegativeTest":"OPS に試験の無い op があれば名前つきで検出し、終了コード 1 を返すことを確かめる"},
#  "処理":["存在しない名前を ops_without_tests に渡し、検出されることを見る","OPS の登録を偽にして main の終了コードと表示を見る","単語の一部だけの一致では試験ありと見なさないことを見る"],
#  "引数":[],"戻り値":[],"副作用":{"stdout":"main の出力を捕まえる"}}
import contextlib
import io
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_op_tests  # noqa: E402

GHOST = "zz_nonexistent_op_for_negative_test"


class CheckOpTestsNegativeTest(unittest.TestCase):
    # {"責務":{"CheckOpTestsNegativeTest":"試験の無い op の検出の試験"},"引数":[],"戻り値":[]}

    def test_unknown_name_is_reported(self):
        self.assertEqual(check_op_tests.ops_without_tests({GHOST}), [GHOST])

    def test_known_and_unknown_are_separated_and_sorted(self):
        names = {"zz_b_missing_op", "ssm_train", "zz_a_missing_op"}
        self.assertEqual(check_op_tests.ops_without_tests(names), ["zz_a_missing_op", "zz_b_missing_op"])

    def test_partial_word_does_not_count_as_tested(self):
        # ssm_train の一部（ssm_tra）だけでは、試験ありと見なさない
        self.assertEqual(check_op_tests.ops_without_tests({"ssm_tra"}), ["ssm_tra"])

    def test_main_fails_and_prints_the_name(self):
        buf = io.StringIO()
        with mock.patch.object(check_op_tests, "ops_registered", return_value={GHOST, "ssm_train"}), \
             contextlib.redirect_stdout(buf):
            code = check_op_tests.main()
        self.assertEqual(code, 1)
        self.assertIn(f"試験に現れない op: {GHOST}", buf.getvalue())
        self.assertNotIn("ssm_train", buf.getvalue())

    def test_main_passes_when_all_tested(self):
        buf = io.StringIO()
        with mock.patch.object(check_op_tests, "ops_registered", return_value={"ssm_train"}), \
             contextlib.redirect_stdout(buf):
            self.assertEqual(check_op_tests.main(), 0)
        self.assertIn("問題なし", buf.getvalue())

    def test_registration_regex_picks_up_a_new_op_line(self):
        # OPS の登録の行の書式（インデント + "名前": 関数）から名前が拾えること
        found = check_op_tests.REGISTRATION.findall(f'    "{GHOST}": mod.func,\n    "other_op": f,\n')
        self.assertEqual(found, [GHOST, "other_op"])


if __name__ == "__main__":
    unittest.main()
