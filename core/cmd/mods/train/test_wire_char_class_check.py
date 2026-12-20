# wire_char_class_check の試験（unittest）。正常系（単一文字種・混在・記号と空白）、範囲外の値、必須キー欠落、型違い（int・None・list）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_char_class_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["単一の文字種だけなら ok になることを確かめる","2種類以上の文字種が混ざると ok が False になり problems に一件入ることを確かめる","記号や空白だけの混在は問題にならないことを確かめる","空文字列は ok になることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_char_class_check as wire


class TestWireCharClassCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: ひらがなだけの文字列は文字種が一つなので ok になり、problems は空になる
    def test_run_returns_ok_for_single_kind(self):
        result = wire.run({"text": "ねこのたま"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: ひらがなと漢字が混ざると ok が False になり、「文字種が混在」が一件入る
    def test_run_reports_problem_when_kinds_mixed(self):
        result = wire.run({"text": "猫のおやつ"})
        self.assertEqual(result, {"ok": False, "problems": ["文字種が混在"]})

    # 範囲外: カタカナと ASCII 英数字が混ざると混在とみなす
    def test_run_reports_problem_for_katakana_and_ascii(self):
        result = wire.run({"text": "カタカナabc"})
        self.assertEqual(result, {"ok": False, "problems": ["文字種が混在"]})

    # 境界: 記号や空白は文字種に数えないので、ひらがなと記号の組み合わせは ok になる
    def test_run_ignores_symbols_and_spaces(self):
        result = wire.run({"text": "ねこ 。！"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 空文字列は文字種が無いので ok になる
    def test_run_accepts_empty_string(self):
        result = wire.run({"text": ""})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（text）が無い時は ValueError にする
    def test_run_missing_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"string": "ねこ"})

    # 型が違う時（str でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (10, 1.5, None, ["ねこ"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"text": bad})

    # bool は int の部分型だが、str でもないので型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"text": True})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["ねこ"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda text: True):
            result = wire.run({"text": "ねこ"})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"text": "猫のおやつ"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_char_class_check_op")


if __name__ == "__main__":
    unittest.main()
