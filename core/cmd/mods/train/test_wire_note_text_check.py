# wire_note_text_check の試験（unittest）。正常系（短い・空・境界 2000 文字）、範囲外（2001 文字で問題あり）、改行を含むメモ、必須キー欠落、型違い（memo が str でない）、params の型違い、省略、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_note_text_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["短いメモで ok が True になることを確かめる","空文字のメモが有効（0 文字）になることを確かめる","2000 文字が境界で有効になり、2001 文字で problems が一件になることを確かめる","改行を含むメモが改行も文字として数えられることを確かめる","memo が無い時に ValueError になることを確かめる","memo が str でない時（int・None・list・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略した時に memo 欠落として ValueError になることを確かめる","余分なキーを無視することを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_note_text_check as wire


class TestWireNoteTextCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 短いメモは ok が True で problems が空の dict を返す
    def test_run_short_memo_is_ok(self):
        result = wire.run({"memo": "買い物メモ"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 空文字は 0 文字として有効
    def test_run_empty_memo_is_ok(self):
        result = wire.run({"memo": ""})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: ちょうど 2000 文字は有効
    def test_run_2000_chars_is_ok(self):
        result = wire.run({"memo": "a" * 2000})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 2001 文字は「メモが長すぎる」の問題が一件になる
    def test_run_2001_chars_reports_problem(self):
        result = wire.run({"memo": "a" * 2001})
        self.assertEqual(result, {"ok": False, "problems": ["メモが長すぎる"]})

    # 改行を含むメモは改行も文字として数える（改行だけで 2001 文字にすると範囲外）
    def test_run_newlines_count_as_chars(self):
        self.assertEqual(wire.run({"memo": "a\nb"}), {"ok": True, "problems": []})
        result = wire.run({"memo": "\n" * 2001})
        self.assertFalse(result["ok"])

    # 必須キー（memo）が無い時は ValueError にする
    def test_run_missing_memo_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "x"})

    # 省略: params を省略すると空の dict とみなされ、memo が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（memo が str でない）は ValueError にする
    def test_run_non_str_memo_raises_value_error(self):
        for bad in (1, 1.5, None, ["a"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"memo": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["memo"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 余分なキーは無視され、memo だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"memo": "x", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda memo: True):
            out = wire.run({"memo": "x"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"memo": "a" * 2001}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_note_text_check_op")


if __name__ == "__main__":
    unittest.main()
