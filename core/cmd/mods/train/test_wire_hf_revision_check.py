# wire_hf_revision_check の試験（unittest）。正常系（有効な版・記号を含む版）、境界（空・100字・101字）、範囲外（不正文字・空白）、省略と必須キー欠落、型違い（非 str・bool）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、余分なキーの無視、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_hf_revision_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["有効な版で ok が True と空の problems になることを確かめる","記号（ハイフン・アンダースコア・ドット・スラッシュ）を含む版が有効になることを確かめる","不正な文字や空白を含む版で ok が False と問題一件になることを確かめる","空の版と100字・101字の境界を確かめる","params を省略した時と revision が無い時に ValueError になることを確かめる","revision が str でない時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","余分なキーが無視されることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_hf_revision_check as wire

# 期待する問題文（neo 側の文言と同じ）
_PROBLEM = "版の形式が違う"


class TestWireHfRevisionCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 英数字だけの版は ok が True で problems が空になる
    def test_run_accepts_plain_revision(self):
        result = wire.run({"revision": "main"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: ハイフン・アンダースコア・ドット・スラッシュを含む版は有効になる
    def test_run_accepts_allowed_symbols(self):
        result = wire.run({"revision": "refs/heads/v1.2_rc-3"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 許可されていない文字（空白や記号）を含む版は問題一件の不正になる
    def test_run_rejects_disallowed_characters(self):
        for bad in ("main branch", "v1@2", "a,b", "版"):
            with self.subTest(bad=bad):
                result = wire.run({"revision": bad})
                self.assertEqual(result, {"ok": False, "problems": [_PROBLEM]})

    # 範囲外: 空の版は不正になる
    def test_run_rejects_empty_revision(self):
        result = wire.run({"revision": ""})
        self.assertEqual(result, {"ok": False, "problems": [_PROBLEM]})

    # 境界: 100字の版は有効、101字の版は不正になる
    def test_run_length_boundary(self):
        ok_result = wire.run({"revision": "a" * 100})
        ng_result = wire.run({"revision": "a" * 101})
        self.assertEqual(ok_result, {"ok": True, "problems": []})
        self.assertEqual(ng_result, {"ok": False, "problems": [_PROBLEM]})

    # 範囲外: 改行や前後の空白を含む版は不正になる
    def test_run_rejects_whitespace_variants(self):
        for bad in (" main", "main ", "ma\nin", "\t"):
            with self.subTest(bad=bad):
                result = wire.run({"revision": bad})
                self.assertFalse(result["ok"])

    # 省略: params を省略すると空の dict とみなされ、revision が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（revision）が無い時は ValueError にする
    def test_run_missing_revision_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "main"})

    # 型が違う時（revision が str でない）は ValueError にする
    def test_run_non_str_revision_raises_value_error(self):
        for bad in (1, 1.5, None, ["main"], b"main"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"revision": bad})

    # 型が違う時（bool は str ではない）も ValueError にする
    def test_run_bool_revision_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"revision": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["main"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda revision: "通った"):
            out = wire.run({"revision": "main"})
        self.assertEqual(out, {"result": "通った"})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"revision": "bad version"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 余分なキーは無視され、revision だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"revision": "main", "extra": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_hf_revision_check_op")


if __name__ == "__main__":
    unittest.main()
