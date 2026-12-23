# wire_semver_check の試験（unittest）。正常系（1.2.3 と 1.2.3-rc.1）、形の不正、先頭 0、改行の混入、必須キー欠落、型違い（version が str でない）、params の型違い（省略・list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_semver_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正しい版（1.2.3、1.2.3-rc.1）の ok が True で problems が空になることを確かめる","形が違う版（beta 語、欠けた部分、空文字）の ok が False で problems に一件入ることを確かめる","先頭 0 がある版の problems に先頭 0 の説明が入ることを確かめる","末尾の改行を含む版が形式不正になることを確かめる","必須キー（version）が無い時に ValueError になることを確かめる","version が str でない時（None、数値、bool）に ValueError になることを確かめる","params が省略・list・None の時の振る舞い（省略は ValueError、list と None は TypeError）を確かめる","check_semver の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_semver_check as wire


class TestWireSemverCheck(unittest.TestCase):
    # {"責務":"run の正常系・形の不正・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 1.2.3 は形も数字も問題が無いので ok が True で problems が空になる
    def test_run_accepts_plain_version(self):
        result = wire.run({"version": "1.2.3"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 1.2.3-rc.1 の事前リリースも形が合うので ok が True になる
    def test_run_accepts_rc_version(self):
        result = wire.run({"version": "1.2.3-rc.1"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 0.0.0 のように「0」単独の数字は先頭 0 として扱わず、問題にしない
    def test_run_accepts_single_zero_parts(self):
        result = wire.run({"version": "0.0.0"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: beta など rc 以外の事前リリース語は形式不正として problems に一件入る
    def test_run_rejects_non_rc_prerelease(self):
        result = wire.run({"version": "1.2.3-beta.1"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("形式", result["problems"][0])

    # 範囲外: 部分が欠けた版（1.2）や空文字は形式不正になる
    def test_run_rejects_incomplete_or_empty_version(self):
        for bad in ("1.2", "", "v1.2.3"):
            with self.subTest(bad=bad):
                result = wire.run({"version": bad})
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 先頭 0 のある数字（01.2.3）は problems に先頭 0 の説明が入る
    def test_run_reports_leading_zero(self):
        result = wire.run({"version": "01.2.3"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["major の数字に先頭の 0 があります"])

    # 範囲外: 複数の部分に先頭 0 があれば、問題の数だけ説明が並ぶ
    def test_run_reports_each_leading_zero_part(self):
        result = wire.run({"version": "01.02.3-rc.03"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 3)

    # 範囲外: 末尾に改行があると fullmatch で形式不正になる
    def test_run_rejects_trailing_newline(self):
        result = wire.run({"version": "1.2.3\n"})
        self.assertFalse(result["ok"])

    # 必須キー（version）が無い時は ValueError にする
    def test_run_missing_version_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "1.2.3"})

    # 型が違う時（version が str でない）は ValueError にする
    def test_run_non_str_version_raises_value_error(self):
        for bad in (None, 123, 1.5, ["1.2.3"], True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"version": bad})

    # 省略: params を省略すると空の dict とみなされ、version が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["1.2.3"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda version: True):
            out = wire.run({"version": "1.2.3"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"version": "01.2.3"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_semver_check_op")


if __name__ == "__main__":
    unittest.main()
