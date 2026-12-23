# wire_tag_check の試験（unittest）。正常系（問題なし・問題あり）、境界（件数・文字数・空のリスト）、要素の不備（非 str・重複）、必須キー欠落、型違い（tags が list でない）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_tag_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["問題が無い時に ok が True で problems が空になることを確かめる","件数の超過・文字数の範囲外・重複を問題として報告することを確かめる","要素の不備（非 str）を要素ごとに問題にすることを確かめる","必須キー（tags）が無い時と省略の時に ValueError になることを確かめる","tags が list でない時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_tag_check as wire


class TestWireTagCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 妥当なタグの一覧は ok が True で problems が空になる
    def test_run_returns_ok_for_valid_tags(self):
        result = wire.run({"tags": ["python", "ml"]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 空のリストは問題が無いので ok が True になる
    def test_run_empty_list_is_ok(self):
        result = wire.run({"tags": []})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 件数が上限（10 件）ちょうどなら問題にしない
    def test_run_accepts_exactly_max_count(self):
        tags = ["t%d" % i for i in range(10)]
        result = wire.run({"tags": tags})
        self.assertTrue(result["ok"])

    # 範囲外: 件数が 11 件なら件数超過の問題を一件報告する
    def test_run_reports_too_many_tags(self):
        tags = ["t%d" % i for i in range(11)]
        result = wire.run({"tags": tags})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("11 件", result["problems"][0])

    # 境界: 文字数は 1 文字と 20 文字なら問題にしない
    def test_run_accepts_length_boundaries(self):
        result = wire.run({"tags": ["a", "b" * 20]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 空文字（0 文字）と 21 文字は、それぞれ文字数の問題として報告する
    def test_run_reports_length_out_of_range(self):
        result = wire.run({"tags": ["", "c" * 21]})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)

    # 範囲外: 同じタグが重なれば重複の問題を一回だけ報告する
    def test_run_reports_duplicate_once(self):
        result = wire.run({"tags": ["x", "x", "x"]})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("重複", result["problems"][0])

    # 範囲外: 非 str の要素は要素ごとに問題として報告し、例外にはしない
    def test_run_reports_non_str_element(self):
        result = wire.run({"tags": ["ok", 3, None]})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)
        self.assertIn("1 番目", result["problems"][0])
        self.assertIn("2 番目", result["problems"][1])

    # 順序: 複数の問題は見つけた順に並ぶ
    def test_run_keeps_problem_order(self):
        result = wire.run({"tags": ["", "a", "a"]})
        self.assertFalse(result["ok"])
        self.assertIn("0 番目", result["problems"][0])
        self.assertIn("重複", result["problems"][1])

    # 省略: params を省略すると空の dict とみなされ、tags が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（tags）が無い時は ValueError にする
    def test_run_missing_tags_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": ["a"]})

    # 型が違う時（tags が list でない）は ValueError にする
    def test_run_non_list_tags_raises_value_error(self):
        for bad in ("a", ("a",), None, {"a": 1}, 3):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"tags": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"tags": ["a"]}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda tags: True):
            out = wire.run({"tags": ["a"]})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"tags": ["x", "x", ""]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_tag_check_op")


if __name__ == "__main__":
    unittest.main()
