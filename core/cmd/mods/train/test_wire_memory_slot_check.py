# wire_memory_slot_check の試験（unittest）。正常系（合う名前・合わない名前）、境界（最短・最長・長すぎ・改行を含む名前）、必須キー欠落、型違い（name が str でない・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_memory_slot_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["合う名前で ok が True と problems の空一覧になることを確かめる","合わない名前で ok が False と一件の問題になることを確かめる","1文字・32文字は合い、33文字は合わないことを確かめる","末尾に改行を含む名前は合わないことを確かめる","必須キー（name）が無い時に ValueError になることを確かめる","型が違う時（name が str でない、bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_memory_slot_check as wire

# 合格の結果（問題なし）
OK_RESULT = {"ok": True, "problems": []}


class TestWireMemorySlotCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 小文字英数字と _ の名前は ok が True で problems が空になる
    def test_run_accepts_valid_name(self):
        result = wire.run({"name": "memo_01"})
        self.assertEqual(result, OK_RESULT)

    # 範囲外: 大文字や記号を含む名前は ok が False で、問題が一件になる
    def test_run_rejects_invalid_characters(self):
        result = wire.run({"name": "Memo-1"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 境界: 1文字の名前は合う
    def test_run_accepts_single_character(self):
        self.assertEqual(wire.run({"name": "a"}), OK_RESULT)

    # 境界: 32文字の名前は合い、33文字は合わない
    def test_run_length_boundary(self):
        self.assertEqual(wire.run({"name": "a" * 32}), OK_RESULT)
        self.assertFalse(wire.run({"name": "a" * 33})["ok"])

    # 範囲外: 空文字は合わない
    def test_run_rejects_empty_name(self):
        self.assertFalse(wire.run({"name": ""})["ok"])

    # 範囲外: 末尾に改行を含む名前は fullmatch で合わない
    def test_run_rejects_trailing_newline(self):
        self.assertFalse(wire.run({"name": "memo\n"})["ok"])

    # 省略: params を省略すると空の dict とみなされ、name が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（name）が無い時は ValueError にする
    def test_run_missing_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "memo"})

    # 型が違う時（name が str でない）は ValueError にする
    def test_run_non_str_name_raises_value_error(self):
        for bad in (1, 1.5, None, ["memo"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"name": bad})

    # 型が違う時（name が bool）は ValueError にする
    def test_run_bool_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"name": True})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["memo"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda name: True):
            out = wire.run({"name": "memo"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"name": "Memo-1"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_memory_slot_check_op")


if __name__ == "__main__":
    unittest.main()
