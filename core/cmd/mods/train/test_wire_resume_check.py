# wire_resume_check の試験（unittest）。正常系（同じ署名・違う署名）、キー順の違い、片方だけにあるキー、解析できない署名（空・= が無い・キーか値が空・重複）、必須キー欠落、型違い、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_resume_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["同じ署名なら ok が True になることを確かめる","違うキーがあれば ok が False になり、理由に違うキー名が入ることを確かめる","キーの並び順だけが違えば ok が True になることを確かめる","片方にしかないキーが違うキーとして数えられることを確かめる","解析できない署名（空、= が無い、キーか値が空、キーの重複）が ValueError になることを確かめる","必須キー（saved・current）が無い時に ValueError になることを確かめる","型が違う時（文字列でない）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_resume_check as wire


class TestWireResumeCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 同じ署名なら再開を許可し、ok が True の結果を返す
    def test_run_same_signature_is_ok(self):
        result = wire.run({"saved": "a=1;b=2", "current": "a=1;b=2"})
        self.assertEqual(result, {"ok": True, "reason": "署名が一致したので再開できます"})

    # 範囲外: 値が違うキーがあれば ok が False になり、理由にそのキー名が入る
    def test_run_different_value_reports_key(self):
        result = wire.run({"saved": "a=1;b=2", "current": "a=1;b=3"})
        self.assertFalse(result["ok"])
        self.assertIn("b", result["reason"])
        self.assertNotIn("a", result["reason"].split("違うキー: ")[1])

    # 範囲外: 違うキーが複数あれば、保存された並び順で全部理由に入る
    def test_run_reports_multiple_keys_in_saved_order(self):
        result = wire.run({"saved": "x=1;y=2;z=3", "current": "x=9;y=8;z=3"})
        self.assertFalse(result["ok"])
        self.assertTrue(result["reason"].endswith("違うキー: x, y"))

    # 境界: キーの並び順だけが違い、値が同じなら ok が True になる
    def test_run_key_order_difference_is_ok(self):
        result = wire.run({"saved": "a=1;b=2", "current": "b=2;a=1"})
        self.assertTrue(result["ok"])

    # 範囲外: 片方にしかないキーは違うキーとして数え、現在だけにあるキーは保存の後に並ぶ
    def test_run_keys_only_on_one_side_count_as_different(self):
        result = wire.run({"saved": "a=1", "current": "a=1;c=3"})
        self.assertFalse(result["ok"])
        self.assertTrue(result["reason"].endswith("違うキー: c"))

    # 範囲外: 保存だけにあるキーも違うキーとして数える
    def test_run_key_only_in_saved_counts_as_different(self):
        result = wire.run({"saved": "a=1;b=2", "current": "a=1"})
        self.assertFalse(result["ok"])
        self.assertTrue(result["reason"].endswith("違うキー: b"))

    # 値の中の = は解析の対象で、最初の = だけで分けられる
    def test_run_value_may_contain_equal_sign(self):
        result = wire.run({"saved": "k=a=b", "current": "k=a=b"})
        self.assertTrue(result["ok"])

    # 解析できない署名（空・= が無い・キーか値が空・キーの重複）は ValueError にする
    def test_run_unparsable_signature_raises_value_error(self):
        bad_cases = ("", "abc", "=1", "a=", "a=1;a=2", "a=1;;b=2")
        for bad in bad_cases:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"saved": bad, "current": "a=1"})
                with self.assertRaises(ValueError):
                    wire.run({"saved": "a=1", "current": bad})

    # 省略: params を省略すると空の dict とみなされ、saved が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（saved）が無い時は ValueError にする
    def test_run_missing_saved_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"current": "a=1"})

    # 必須キー（current）が無い時は ValueError にする
    def test_run_missing_current_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"saved": "a=1"})

    # 型が違う時（文字列でない）は ValueError にする
    def test_run_non_str_values_raise_value_error(self):
        bad_values = (1, 1.5, None, ["a=1"], {"a": 1}, True)
        for bad in bad_values:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"saved": bad, "current": "a=1"})
                with self.assertRaises(ValueError):
                    wire.run({"saved": "a=1", "current": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["a=1", "a=1"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda saved, current: True):
            out = wire.run({"saved": "a=1", "current": "a=1"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"saved": "a=1;b=2", "current": "a=1;b=3"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_resume_check_op")


if __name__ == "__main__":
    unittest.main()
