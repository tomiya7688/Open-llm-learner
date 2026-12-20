# wire_chat_context_used_check の試験（unittest）。正常系、範囲外、必須キー欠落、型違い、params の型違い、非 dict の戻り値、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_context_used_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正常な used と limit で ok が True になることを確かめる","上限超過で ok が False になり problems が一件入ることを確かめる","範囲外（used が負、limit が 1 未満）で ValueError になることを確かめる","必須キーが無い時に ValueError になることを確かめる","型が違う時（bool を含む）に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる","params を変更しないことを確かめる","戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_chat_context_used_check as wire


class TestWireChatContextUsedCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 使用量が上限以下なら ok が True で problems は空
    def test_run_returns_ok_when_used_within_limit(self):
        result = wire.run({"used": 10, "limit": 100})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界値: used と limit が等しい時は ok になる
    def test_run_boundary_used_equals_limit_is_ok(self):
        result = wire.run({"used": 100, "limit": 100})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界値: used が 0 の時は ok になる
    def test_run_boundary_used_zero_is_ok(self):
        result = wire.run({"used": 0, "limit": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 上限を超えると ok が False で、problems に一件入る
    def test_run_reports_problem_when_used_exceeds_limit(self):
        result = wire.run({"used": 101, "limit": 100})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 範囲外: used が負の時は ValueError にする
    def test_run_negative_used_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"used": -1, "limit": 100})

    # 範囲外: limit が 1 未満の時は ValueError にする
    def test_run_limit_below_one_raises_value_error(self):
        for bad in (0, -5):
            with self.subTest(limit=bad):
                with self.assertRaises(ValueError):
                    wire.run({"used": 0, "limit": bad})

    # 必須キー（used または limit）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})
        with self.assertRaises(ValueError):
            wire.run({"used": 1})
        with self.assertRaises(ValueError):
            wire.run({"limit": 1})

    # 型が違う時（int でない値、bool を含む）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (None, 1.5, "10", [1], True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"used": bad, "limit": 100})
                with self.assertRaises(ValueError):
                    wire.run({"used": 1, "limit": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([1, 100])

    # params は変更されない（入力 dict の内容が前後で同じ）
    def test_run_does_not_mutate_params(self):
        params = {"used": 5, "limit": 10}
        before = dict(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 戻り値が dict でない時は {"result": 値} に包む（関数の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        original = wire._TARGET
        try:
            wire._TARGET = lambda used, limit: 42
            self.assertEqual(wire.run({"used": 1, "limit": 2}), {"result": 42})
        finally:
            wire._TARGET = original

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_context_used_check_op")


if __name__ == "__main__":
    unittest.main()
