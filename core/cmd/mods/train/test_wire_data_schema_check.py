# wire_data_schema_check の試験（unittest）。正常系（重複なし・空・重複あり）、必須キー欠落、型違い（list でない・要素が str でない・bool を含む）、params の型違い（list・None）、省略時の扱い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_data_schema_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["項目名に重複が無い時に ok が True になることを確かめる","空の一覧の時に problems に「項目名が空」が入ることを確かめる","重複がある時に problems に「項目名が重複」が入ることを確かめる","必須キー（names）が無い時に ValueError になることを確かめる","型が違う時（names が list でない、要素が str でない、bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params と names を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_data_schema_check as wire


class TestWireDataSchemaCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 空でなく重複も無い項目名は ok が True で problems が空になる
    def test_run_ok_when_names_are_unique(self):
        result = wire.run({"names": ["a", "b", "c"]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 空の一覧は「項目名が空」を problems に入れ、ok は False になる
    def test_run_reports_empty_names(self):
        result = wire.run({"names": []})
        self.assertEqual(result, {"ok": False, "problems": ["項目名が空"]})

    # 範囲外: 重複があれば「項目名が重複」を problems に入れ、ok は False になる
    def test_run_reports_duplicate_names(self):
        result = wire.run({"names": ["a", "a", "b"]})
        self.assertEqual(result, {"ok": False, "problems": ["項目名が重複"]})

    # 境界: 一件だけの一覧は重複も空も無いので ok が True になる
    def test_run_single_name_is_ok(self):
        result = wire.run({"names": ["x"]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、names が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（names）が無い時は ValueError にする
    def test_run_missing_names_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": ["a"]})

    # 型が違う時（names が list でない）は ValueError にする
    def test_run_non_list_names_raises_value_error(self):
        for bad in ("a", 1, None, ("a",), {"a": 1}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"names": bad})

    # 型が違う時（要素が str でない）は ValueError にする
    def test_run_non_str_item_raises_value_error(self):
        for bad in (1, None, ["a"], 1.5):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"names": ["a", bad]})

    # 型が違う時（bool を含む）は str として扱わず ValueError にする
    def test_run_bool_item_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"names": [bad]})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"names": ["a"]}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda names: ["x"]):
            out = wire.run({"names": ["a"]})
        self.assertEqual(out, {"result": ["x"]})

    # run は params と、その中の names を変更しない
    def test_run_does_not_modify_params(self):
        params = {"names": ["a", "a"]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 渡す一覧は呼び出し側の list と別の新しい list である
    def test_run_passes_copy_of_names(self):
        seen = []

        def spy(names):
            seen.append(names)
            return {"ok": True, "problems": []}

        names = ["a", "b"]
        with mock.patch.object(wire, "_TARGET", spy):
            wire.run({"names": names})
        self.assertIsNot(seen[0], names)
        self.assertEqual(seen[0], names)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_data_schema_check_op")


if __name__ == "__main__":
    unittest.main()
