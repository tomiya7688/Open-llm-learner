# wire_sentence_count_range_check の試験（unittest）。文の数の数え方（区切り・空・空白だけ・終端記号なし・混在・末尾の空白）、範囲内・下限未満・上限超過・境界、bool・範囲の矛盾・型違い・必須キー欠落・params の型違い、OP_NAME、params が変更されないこと、戻り値の形を確かめる。
# {"責務":{"module":"wire_sentence_count_range_check.run、OP_NAME、neo_sentence_count_range_check の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内で問題が空の list になることを確かめる","下限未満・上限超過で問題が一行ずつ増えることを確かめる","境界値（下限・上限ちょうど）が範囲内になることを確かめる","空文字列と空白だけの文字列が 0 文になることを確かめる","終端記号が無い空白でない文字列が 1 文になることを確かめる","複数の終端記号の混在を数えることを確かめる","末尾の空白が数えないことを確かめる","bool の範囲と型違いの値が ValueError（neo 側は TypeError）になることを確かめる","範囲の矛盾（負の下限、下限が上限より大きい）が ValueError になることを確かめる","必須キーが無い時に ValueError になることを確かめる","params が dict でない時と省略された時の振る舞いを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる","戻り値の dict のキーを確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と違う時"}}
import copy
import unittest

from neo_sentence_count_range_check import neo_sentence_count_range_check
from wire_sentence_count_range_check import OP_NAME, run


class WireSentenceCountRangeCheckTest(unittest.TestCase):
    # {"責務":"範囲内の文の数が ok になり、問題の list が空であることを確かめる",
    #  "処理":["2 文のテキストを範囲 1〜3 で検査する","ok が True、count が 2、problems が空であることを確かめる"],
    #  "引数":{},
    #  "戻り値":{"型":"なし","内容":"なし"},
    #  "副作用":{"ファイル":"なし","通信":"なし"},
    #  "エラー":{"AssertionError":"期待と違う時"}}
    def test_in_range_is_ok(self) -> None:
        result = run({"text": "文A。文B。", "min_count": 1, "max_count": 3})
        self.assertTrue(result["ok"])
        self.assertEqual(result["count"], 2)
        self.assertEqual(result["problems"], [])

    # {"責務":"下限未満の時に問題が一件増えることを確かめる",
    #  "処理":["1 文のテキストを下限 2 で検査する","ok が False、count が 1、problems が 1 件であることを確かめる"],
    #  "引数":{},
    #  "戻り値":{"型":"なし","内容":"なし"},
    #  "副作用":{"ファイル":"なし","通信":"なし"},
    #  "エラー":{"AssertionError":"期待と違う時"}}
    def test_below_min_reports_problem(self) -> None:
        result = run({"text": "一文。", "min_count": 2, "max_count": 3})
        self.assertFalse(result["ok"])
        self.assertEqual(result["count"], 1)
        self.assertEqual(len(result["problems"]), 1)

    # {"責務":"上限超過の時に問題が一件増えることを確かめる",
    #  "処理":["3 文のテキストを上限 2 で検査する","ok が False、count が 3、problems が 1 件であることを確かめる"],
    #  "引数":{},
    #  "戻り値":{"型":"なし","内容":"なし"},
    #  "副作用":{"ファイル":"なし","通信":"なし"},
    #  "エラー":{"AssertionError":"期待と違う時"}}
    def test_above_max_reports_problem(self) -> None:
        result = run({"text": "A。B。C。", "min_count": 0, "max_count": 2})
        self.assertFalse(result["ok"])
        self.assertEqual(result["count"], 3)
        self.assertEqual(len(result["problems"]), 1)

    # {"責務":"下限ちょうどの時が範囲内になることを確かめる",
    #  "処理":["2 文のテキストを下限 2 で検査する","ok が True であることを確かめる"],
    #  "引数":{},
    #  "戻り値":{"型":"なし","内容":"なし"},
    #  "副作用":{"ファイル":"なし","通信":"なし"},
    #  "エラー":{"AssertionError":"期待と違う時"}}
    def test_min_boundary_is_ok(self) -> None:
        result = run({"text": "A。B。", "min_count": 2, "max_count": 5})
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # {"責務":"上限ちょうどの時が範囲内になることを確かめる",
    #  "処理":["2 文のテキストを上限 2 で検査する","ok が True であることを確かめる"],
    #  "引数":{},
    #  "戻り値":{"型":"なし","内容":"なし"},
    #  "副作用":{"ファイル":"なし","通信":"なし"},
    #  "エラー":{"AssertionError":"期待と違う時"}}
    def test_max_boundary_is_ok(self) -> None:
        result = run({"text": "A。B。", "min_count": 0, "max_count": 2})
        self.assertTrue(result["ok"])
        self.assertEqual(result["count"], 2)

    # {"責務":"空文字列が 0 文として数えられることを確かめる",
    #  "処理":["空文字列を範囲 0〜1 で検査し、ok が True で count が 0 であることを確かめる","範囲 1〜1 では下限未満の問題になることを確かめる"],
    #  "引数":{},
    #  "戻り値":{"型":"なし","内容":"なし"},
    #  "副作用":{"ファイル":"なし","通信":"なし"},
    #  "エラー":{"AssertionError":"期待と違う時"}}
    def test_empty_text_counts_zero(self) -> None:
        result = run({"text": "", "min_count": 0, "max_count": 1})
        self.assertTrue(result["ok"])
        self.assertEqual(result["count"], 0)
        result = run({"text": "", "min_count": 1, "max_count": 1})
        self.assertFalse(result["ok"])

    # {"責務":"空白だけの文字列が 0 文として数えられることを確かめる",
    #  "処理":["空白・改行・タブだけのテキストを範囲 0〜0 で検査する","ok が True で count が 0 であることを確かめる"],
    #  "引数":{},
    #  "戻り値":{"型":"なし","内容":"なし"},
    #  "副作用":{"ファイル":"なし","通信":"なし"},
    #  "エラー":{"AssertionError":"期待と違う時"}}
    def test_whitespace_only_counts_zero(self) -> None:
        result = run({"text": "  \n\t ", "min_count": 0, "max_count": 0})
        self.assertTrue(result["ok"])
        self.assertEqual(result["count"], 0)

    # {"責務":"終端記号が無い空白でない文字列が 1 文として数えられることを確かめる",
    #  "処理":["終端記号の無いテキストを範囲 1〜1 で検査する","ok が True で count が 1 であることを確かめる"],
    #  "引数":{},
    #  "戻り値":{"型":"なし","内容":"なし"},
    #  "副作用":{"ファイル":"なし","通信":"なし"},
    #  "エラー":{"AssertionError":"期待と違う時"}}
    def test_no_terminal_punctuation_counts_one(self) -> None:
        result = run({"text": "終端記号のない文", "min_count": 1, "max_count": 1})
        self.assertTrue(result["ok"])
        self.assertEqual(result["count"], 1)

    # {"責務":"複数の終端記号が混在しても正しく数えられることを確かめる",
    #  "処理":["。！？.!? を混ぜた 6 文のテキストを数える","count が 6 であることを確かめる"],
    #  "引数":{},
    #  "戻り値":{"型":"なし","内容":"なし"},
    #  "副作用":{"ファイル":"なし","通信":"なし"},
    #  "エラー":{"AssertionError":"期待と違う時"}}
    def test_mixed_punctuation(self) -> None:
        result = run({"text": "あ。い！う？a.b!c?", "min_count": 0, "max_count": 10})
        self.assertEqual(result["count"], 6)

    # {"責務":"末尾の空白や改行が文の数に含まれないことを確かめる",
    #  "処理":["末尾に空白と改行を付けた 1 文のテキストを数える","count が 1 であることを確かめる"],
    #  "引数":{},
    #  "戻り値":{"型":"なし","内容":"なし"},
    #  "副作用":{"ファイル":"なし","通信":"なし"},
    #  "エラー":{"AssertionError":"期待と違う時"}}
    def test_trailing_whitespace_ignored(self) -> None:
        result = run({"text": "A。\n\n  ", "min_count": 1, "max_count": 1})
        self.assertEqual(result["count"], 1)
        self.assertTrue(result["ok"])

    # {"責務":"bool の値が範囲として ValueError になることを確かめる",
    #  "処理":["min_count が True の時と max_count が True の時を run に渡す","どちらも ValueError になることを確かめる"],
    #  "引数":{},
    #  "戻り値":{"型":"なし","内容":"なし"},
    #  "副作用":{"ファイル":"なし","通信":"なし"},
    #  "エラー":{"AssertionError":"期待と違う時"}}
    def test_bool_bounds_rejected(self) -> None:
        with self.assertRaises(ValueError):
            run({"text": "A。", "min_count": True, "max_count": 2})
        with self.assertRaises(ValueError):
            run({"text": "A。", "min_count": 0, "max_count": True})

    # {"責務":"neo 側でも bool の範囲が TypeError になることを確かめる",
    #  "処理":["neo_sentence_count_range_check に bool の min_count を渡す","TypeError になることを確かめる"],
    #  "引数":{},
    #  "戻り値":{"型":"なし","内容":"なし"},
    #  "副作用":{"ファイル":"なし","通信":"なし"},
    #  "エラー":{"AssertionError":"期待と違う時"}}
    def test_neo_rejects_bool_bounds(self) -> None:
        with self.assertRaises(TypeError):
            neo_sentence_count_range_check("A。", True, 2)

    # {"責務":"負の下限と、下限が上限より大きい範囲が ValueError になることを確かめる",
    #  "処理":["min_count が -1 の時を run に渡す","min_count が 3 で max_count が 2 の時を run に渡す","どちらも ValueError になることを確かめる"],
    #  "引数":{},
    #  "戻り値":{"型":"なし","内容":"なし"},
    #  "副作用":{"ファイル":"なし","通信":"なし"},
    #  "エラー":{"AssertionError":"期待と違う時"}}
    def test_bad_bounds_raise(self) -> None:
        with self.assertRaises(ValueError):
            run({"text": "A。", "min_count": -1, "max_count": 2})
        with self.assertRaises(ValueError):
            run({"text": "A。", "min_count": 3, "max_count": 2})

    # {"責務":"neo 側でも範囲の矛盾が ValueError になることを確かめる",
    #  "処理":["min_count が 3 で max_count が 2 の時を neo に渡す","ValueError になることを確かめる"],
    #  "引数":{},
    #  "戻り値":{"型":"なし","内容":"なし"},
    #  "副作用":{"ファイル":"なし","通信":"なし"},
    #  "エラー":{"AssertionError":"期待と違う時"}}
    def test_neo_rejects_inverted_range(self) -> None:
        with self.assertRaises(ValueError):
            neo_sentence_count_range_check("A。", 3, 2)

    # {"責務":"必須キーが無い時に ValueError になることを確かめる",
    #  "処理":["max_count が無い params を run に渡す","ValueError になることを確かめる"],
    #  "引数":{},
    #  "戻り値":{"型":"なし","内容":"なし"},
    #  "副作用":{"ファイル":"なし","通信":"なし"},
    #  "エラー":{"AssertionError":"期待と違う時"}}
    def test_missing_key_raises(self) -> None:
        with self.assertRaises(ValueError):
            run({"text": "A。", "min_count": 0})

    # {"責務":"text の型が違う時に ValueError になることを確かめる",
    #  "処理":["text が int の params を run に渡す","ValueError になることを確かめる"],
    #  "引数":{},
    #  "戻り値":{"型":"なし","内容":"なし"},
    #  "副作用":{"ファイル":"なし","通信":"なし"},
    #  "エラー":{"AssertionError":"期待と違う時"}}
    def test_wrong_text_type_raises(self) -> None:
        with self.assertRaises(ValueError):
            run({"text": 1, "min_count": 0, "max_count": 1})

    # {"責務":"neo 側で text が str でない時に TypeError になることを確かめる",
    #  "処理":["text に int を渡して neo_sentence_count_range_check を呼ぶ","TypeError になることを確かめる"],
    #  "引数":{},
    #  "戻り値":{"型":"なし","内容":"なし"},
    #  "副作用":{"ファイル":"なし","通信":"なし"},
    #  "エラー":{"AssertionError":"期待と違う時"}}
    def test_neo_rejects_non_str_text(self) -> None:
        with self.assertRaises(TypeError):
            neo_sentence_count_range_check(1, 0, 1)

    # {"責務":"params が dict でない時に TypeError になることを確かめる",
    #  "処理":["list・None・str を run に渡す","どれも TypeError になることを確かめる"],
    #  "引数":{},
    #  "戻り値":{"型":"なし","内容":"なし"},
    #  "副作用":{"ファイル":"なし","通信":"なし"},
    #  "エラー":{"AssertionError":"期待と違う時"}}
    def test_non_dict_params_raises(self) -> None:
        for bad in ([], None, "x"):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    run(bad)

    # {"責務":"params が省略された時は空の dict とみなされ、必須キーの欠落になることを確かめる",
    #  "処理":["引数なしで run を呼ぶ","ValueError になることを確かめる"],
    #  "引数":{},
    #  "戻り値":{"型":"なし","内容":"なし"},
    #  "副作用":{"ファイル":"なし","通信":"なし"},
    #  "エラー":{"AssertionError":"期待と違う時"}}
    def test_omitted_params_raises_missing_key(self) -> None:
        with self.assertRaises(ValueError):
            run()

    # {"責務":"OP_NAME の値を確かめる",
    #  "処理":["OP_NAME が utility_sentence_count_range_check_op であることを確かめる"],
    #  "引数":{},
    #  "戻り値":{"型":"なし","内容":"なし"},
    #  "副作用":{"ファイル":"なし","通信":"なし"},
    #  "エラー":{"AssertionError":"期待と違う時"}}
    def test_op_name(self) -> None:
        self.assertEqual(OP_NAME, "utility_sentence_count_range_check_op")

    # {"責務":"run が params を変更しないことを確かめる",
    #  "処理":["params の複製を作る","run を呼ぶ","呼ぶ前の複製と params が等しいことを確かめる"],
    #  "引数":{},
    #  "戻り値":{"型":"なし","内容":"なし"},
    #  "副作用":{"ファイル":"なし","通信":"なし"},
    #  "エラー":{"AssertionError":"期待と違う時"}}
    def test_params_not_mutated(self) -> None:
        params = {"text": "A。B。", "min_count": 1, "max_count": 3}
        before = copy.deepcopy(params)
        run(params)
        self.assertEqual(params, before)

    # {"責務":"戻り値が neo 側の dict のキーを持つことを確かめる",
    #  "処理":["範囲外のテキストを run に渡す","戻り値の dict のキーが ok・count・problems だけであることを確かめる"],
    #  "引数":{},
    #  "戻り値":{"型":"なし","内容":"なし"},
    #  "副作用":{"ファイル":"なし","通信":"なし"},
    #  "エラー":{"AssertionError":"期待と違う時"}}
    def test_result_keys(self) -> None:
        result = run({"text": "A。B。C。", "min_count": 0, "max_count": 1})
        self.assertIsInstance(result, dict)
        self.assertEqual(set(result.keys()), {"ok", "count", "problems"})


if __name__ == "__main__":
    unittest.main()
