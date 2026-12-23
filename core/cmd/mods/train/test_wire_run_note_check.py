# wire_run_note_check の試験（unittest）。正常系（短い覚え書き・空の覚え書き）、境界（500字と501字）、範囲外（長すぎる覚え書き）、必須キー欠落、型違い（note が str でない、bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_run_note_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["短い覚え書きで ok が True かつ problems が空になることを確かめる","空の覚え書きが問題なしになることを確かめる","500字ちょうどは問題なし、501字は「覚え書きが長すぎる」になることを確かめる","必須キー（note）が無い時に ValueError になることを確かめる","型が違う時（note が str でない、bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","余分なキーがあっても無視されることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_run_note_check as wire


class TestWireRunNoteCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 短い覚え書きは ok が True で problems が空の dict をそのまま返す
    def test_run_short_note_is_ok(self):
        result = wire.run({"note": "問題なく完了"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 空の覚え書きも問題なしになる
    def test_run_empty_note_is_ok(self):
        result = wire.run({"note": ""})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 500字ちょうどは問題なしになる
    def test_run_500_chars_is_ok(self):
        result = wire.run({"note": "あ" * 500})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 501字は「覚え書きが長すぎる」の問題が一件になる
    def test_run_501_chars_is_too_long(self):
        result = wire.run({"note": "あ" * 501})
        self.assertEqual(result, {"ok": False, "problems": ["覚え書きが長すぎる"]})

    # 範囲外: 長すぎる覚え書きは ok が False で問題が一件になる
    def test_run_long_note_lists_one_problem(self):
        result = wire.run({"note": "a" * 1000})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["覚え書きが長すぎる"])

    # 省略: params を省略すると空の dict とみなされ、note が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（note）が無い時は ValueError にする
    def test_run_missing_note_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "x"})

    # 型が違う時（note が str でない）は ValueError にする
    def test_run_non_str_note_raises_value_error(self):
        for bad in (1, 1.5, None, ["a"], {"k": "v"}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"note": bad})

    # 型が違う時（bool）は str ではないので ValueError にする
    def test_run_bool_note_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"note": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["short"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 余分なキーは無視され、note だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"note": "短い", "extra": 123})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda note: True):
            out = wire.run({"note": "x"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"note": "あ" * 501}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_run_note_check_op")


if __name__ == "__main__":
    unittest.main()
