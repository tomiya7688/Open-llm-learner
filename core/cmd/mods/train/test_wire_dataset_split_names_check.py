# wire_dataset_split_names_check の試験（unittest）。正常系（3 つ揃う・足りない）、境界（空の一覧・重複・順序）、必須キー欠落、型違い（names が list でない・bool・要素が str でない）、params の型違い（list・None）、省略、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_dataset_split_names_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["3 つ揃っている時に ok が True で problems が空になることを確かめる","足りない名前が名前順の problems に入ることを確かめる","空の一覧と重複を含む一覧の結果を確かめる","必須キー（names）が無い時に ValueError になることを確かめる","型が違う時（names が list でない、bool、要素が str でない）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params と names を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_dataset_split_names_check as wire


class TestWireDatasetSplitNamesCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: train・valid・test が揃えば ok が True で problems は空になる
    def test_run_ok_when_all_required_names_present(self):
        result = wire.run({"names": ["train", "valid", "test"]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 必要な名前に加えて他の名前があっても ok が True になる
    def test_run_ok_with_extra_names(self):
        result = wire.run({"names": ["test", "extra", "valid", "train"]})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 足りない名前が一つあれば ok が False で、その名前だけが problems に入る
    def test_run_reports_single_missing_name(self):
        result = wire.run({"names": ["train", "valid"]})
        self.assertEqual(result, {"ok": False, "problems": ["test"]})

    # 範囲外: 複数の名前が足りない時は名前順に problems に入る
    def test_run_reports_missing_names_sorted(self):
        result = wire.run({"names": ["train"]})
        self.assertEqual(result, {"ok": False, "problems": ["test", "valid"]})

    # 境界: 空の一覧では三つとも足りないので、名前順の三件が problems に入る
    def test_run_empty_list_reports_all_missing(self):
        result = wire.run({"names": []})
        self.assertEqual(result, {"ok": False, "problems": ["test", "train", "valid"]})

    # 境界: 同じ名前の重複があっても、足りない判定は変わらない
    def test_run_duplicates_do_not_change_result(self):
        result = wire.run({"names": ["train", "train", "valid", "valid"]})
        self.assertEqual(result, {"ok": False, "problems": ["test"]})

    # 必須キー（names）が無い時は ValueError にする
    def test_run_missing_names_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": ["train", "valid", "test"]})

    # 省略: params を省略すると空の dict とみなされ、names が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（names が list でない）は ValueError にする
    def test_run_non_list_names_raises_value_error(self):
        for bad in ("train", None, ("train", "valid", "test"), {"train": 1}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"names": bad})

    # 型が違う時（bool）は list ではないので ValueError にする
    def test_run_bool_names_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"names": bad})

    # 型が違う時（要素が str でない）は neo 側の TypeError ではなく ValueError にする
    def test_run_non_str_element_raises_value_error(self):
        for bad in ([1], ["train", None], ["valid", ["test"]], [b"test"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"names": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"names": ["train", "valid", "test"]}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda names: ["ok"]):
            out = wire.run({"names": ["train"]})
        self.assertEqual(out, {"result": ["ok"]})

    # run は params と、その中の names を変更しない
    def test_run_does_not_modify_params(self):
        params = {"names": ["train", "valid"]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_dataset_split_names_check_op")


if __name__ == "__main__":
    unittest.main()
