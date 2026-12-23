# wire_search_query_check の試験（unittest）。正常系（通常の検索語・空白を含む語）、境界（空・空白のみ・200字ちょうど・201字）、範囲外（型違い・必須キー欠落）、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、省略時の挙動、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_search_query_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["通常の検索語で ok が True の結果になることを確かめる","空・空白のみ・201字で ok が False と problems の一件になることを確かめる","200字ちょうどは受け付けることを確かめる","query が無い時に ValueError になることを確かめる","query が str 以外の時に ValueError になることを確かめる","bool を query に渡した時に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略すると query 不足で ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_search_query_check as wire


class TestWireSearchQueryCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 通常の検索語は ok が True で problems が空の結果になる
    def test_run_accepts_normal_query(self):
        result = wire.run({"query": "機械学習"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 検索語の途中に空白があっても、空白のみでなければ受け付ける
    def test_run_accepts_query_with_inner_space(self):
        result = wire.run({"query": "深層 学習"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 空の検索語は ok が False で「検索語が不正」の一件になる
    def test_run_rejects_empty_query(self):
        result = wire.run({"query": ""})
        self.assertEqual(result, {"ok": False, "problems": ["検索語が不正"]})

    # 境界: 空白のみの検索語も空と同じ扱いで不正になる
    def test_run_rejects_whitespace_only_query(self):
        for bad in (" ", "\t", "  \n "):
            with self.subTest(bad=bad):
                result = wire.run({"query": bad})
                self.assertFalse(result["ok"])
                self.assertEqual(result["problems"], ["検索語が不正"])

    # 境界: 200 字ちょうどは上限内なので受け付ける
    def test_run_accepts_exactly_200_chars(self):
        result = wire.run({"query": "a" * 200})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 201 字は上限を超えるので不正になる
    def test_run_rejects_201_chars(self):
        result = wire.run({"query": "a" * 201})
        self.assertEqual(result, {"ok": False, "problems": ["検索語が不正"]})

    # 必須キー（query）が無い時は ValueError にする
    def test_run_missing_query_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "x"})

    # 省略: params を省略すると空の dict とみなされ、query が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（query が str でない）は ValueError にする
    def test_run_non_str_query_raises_value_error(self):
        for bad in (1, 1.5, None, ["a"], {"q": "a"}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"query": bad})

    # 型が違う時（bool）は int の型違いと同じく、str の引数としても ValueError にする
    def test_run_bool_query_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"query": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["機械学習"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda query: ["行"]):
            out = wire.run({"query": "x"})
        self.assertEqual(out, {"result": ["行"]})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"query": "機械学習"}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_search_query_check_op")


if __name__ == "__main__":
    unittest.main()
