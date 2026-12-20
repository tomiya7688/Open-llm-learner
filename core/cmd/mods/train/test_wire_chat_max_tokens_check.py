# wire_chat_max_tokens_check の試験（unittest）。正常系、範囲外（上限超え・境界値）、必須キー欠落、型違い、1 未満、params の型違い、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_max_tokens_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["生成の上限が上限以下なら ok になることを確かめる（境界値を含む）","生成の上限が上限を超えると ok が False になり problems に一件入ることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時に ValueError になることを確かめる","1 未満の値で ValueError になることを確かめる","bool を渡した時に関数側の TypeError が伝わることを確かめる","params が list や None の時に TypeError になることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest

import wire_chat_max_tokens_check as wire


class TestWireChatMaxTokensCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 生成の上限が上限より小さければ ok になり、problems は空になる
    def test_run_returns_ok_when_max_tokens_below_limit(self):
        result = wire.run({"max_tokens": 10, "limit": 20})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系（境界）: 生成の上限と上限が同じなら ok になる
    def test_run_returns_ok_when_max_tokens_equals_limit(self):
        result = wire.run({"max_tokens": 20, "limit": 20})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系（境界）: 両方が 1 の時も下限の 1 以上として ok になる
    def test_run_returns_ok_at_minimum_values(self):
        result = wire.run({"max_tokens": 1, "limit": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 生成の上限が上限を超えると ok が False になり、problems に「生成の上限が大きすぎる」が一件入る
    def test_run_reports_problem_when_max_tokens_exceeds_limit(self):
        result = wire.run({"max_tokens": 21, "limit": 20})
        self.assertEqual(result, {"ok": False, "problems": ["生成の上限が大きすぎる"]})

    # 範囲外: 大きく超えた値でも同じ問題を返す
    def test_run_reports_problem_for_large_max_tokens(self):
        result = wire.run({"max_tokens": 100000, "limit": 4096})
        self.assertEqual(result, {"ok": False, "problems": ["生成の上限が大きすぎる"]})

    # 範囲外: 1 未満の値は関数側の ValueError がそのまま伝わる（生成の上限・上限のどちらでも）
    def test_run_below_minimum_raises_value_error(self):
        for bad in ({"max_tokens": 0, "limit": 20}, {"max_tokens": -1, "limit": 20},
                    {"max_tokens": 10, "limit": 0}, {"max_tokens": 10, "limit": -5}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run(bad)

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キーが無い時（空の dict）は ValueError にする
    def test_run_missing_all_keys_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーが一つだけ欠けた時も ValueError にする（max_tokens・limit のそれぞれ）
    def test_run_missing_one_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"max_tokens": 10})
        with self.assertRaises(ValueError):
            wire.run({"limit": 20})

    # 必須キーの名前が違う時も、該当キーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"max": 10, "limit": 20})

    # 型が違う時（int でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("10", None, 1.5, [10]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"max_tokens": bad, "limit": 20})
                with self.assertRaises(ValueError):
                    wire.run({"max_tokens": 10, "limit": bad})

    # bool は型ヒント（int）を通るため、関数側の TypeError がそのまま伝わる
    def test_run_bool_raises_type_error_from_target(self):
        with self.assertRaises(TypeError):
            wire.run({"max_tokens": True, "limit": 20})
        with self.assertRaises(TypeError):
            wire.run({"max_tokens": 10, "limit": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([10, 20])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"max_tokens": 30, "limit": 20}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 余分なキーがあっても無視され、結果は変わらない
    def test_run_ignores_extra_keys(self):
        result = wire.run({"max_tokens": 10, "limit": 20, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_max_tokens_check_op")


if __name__ == "__main__":
    unittest.main()
