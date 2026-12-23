# wire_dataset_name_check の試験（unittest）。正常系（合格・不合格）、境界（64 文字と 65 文字）、不正な文字や空文字、必須キー欠落、型違い、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_dataset_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["名前が正しければ ok が True で problems が空になることを確かめる","空文字・空白・全角・記号を含む名前は ok が False になることを確かめる","64 文字は合格、65 文字は不合格になることを確かめる","name が無い時に ValueError になることを確かめる","name の型が違う時（int・None・list・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_dataset_name_check as wire


class TestWireDatasetNameCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 英数字と - _ . だけの名前は ok が True で problems が空になる
    def test_run_accepts_valid_name(self):
        result = wire.run({"name": "train-set_01.v2"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 空白を含む名前は ok が False で problems に一件入る
    def test_run_rejects_name_with_space(self):
        result = wire.run({"name": "train set"})
        self.assertEqual(result, {"ok": False, "problems": ["名前が不正"]})

    # 範囲外: 空文字は 1 文字以上の条件を満たさないので ok が False になる
    def test_run_rejects_empty_string(self):
        result = wire.run({"name": ""})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 全角文字を含む名前は ok が False になる
    def test_run_rejects_full_width_characters(self):
        result = wire.run({"name": "データ"})
        self.assertFalse(result["ok"])

    # 境界: 64 文字の名前は合格になる
    def test_run_accepts_exactly_64_chars(self):
        result = wire.run({"name": "a" * 64})
        self.assertTrue(result["ok"])

    # 境界: 65 文字の名前は不合格になる
    def test_run_rejects_65_chars(self):
        result = wire.run({"name": "a" * 65})
        self.assertFalse(result["ok"])

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "x"})

    # 型違い: name が str でない時（int・None・list・bool）は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (1, None, ["a"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["name"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: True):
            out = wire.run({"name": "abc"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "bad name"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_dataset_name_check_op")


if __name__ == "__main__":
    unittest.main()
