# wire_chat_image_batch_check の試験（unittest）。正常系、範囲外（下限未満・上限超え）、必須キー欠落、型違い（bool を含む）、params の型違い、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_image_batch_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の件数（1・2・4）で ok になることを確かめる","下限未満（0・負数）と上限超え（5）で ok が False になり problems に一件入ることを確かめる","必須キー（count）が無い時（省略を含む）に ValueError になることを確かめる","型が違う時（str・float・None・bool）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest

import wire_chat_image_batch_check as wire


class TestWireChatImageBatchCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内（下限 1）は ok になり、problems は空になる
    def test_run_returns_ok_at_lower_bound(self):
        result = wire.run({"count": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 範囲内の中間の値は ok になる
    def test_run_returns_ok_for_middle_value(self):
        result = wire.run({"count": 2})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 範囲内（上限 4）は ok になる
    def test_run_returns_ok_at_upper_bound(self):
        result = wire.run({"count": 4})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 下限未満（0・負数）は ok が False で、problems に一件入る
    def test_run_reports_problem_below_lower_bound(self):
        for bad in (0, -1, -10):
            with self.subTest(bad=bad):
                result = wire.run({"count": bad})
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 範囲外: 上限超え（5 以上）は ok が False で、problems に一件入る
    def test_run_reports_problem_above_upper_bound(self):
        for bad in (5, 100):
            with self.subTest(bad=bad):
                result = wire.run({"count": bad})
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 範囲外の結果は dict のまま返り、{"result": ...} に包まれない
    def test_run_out_of_range_result_is_not_wrapped(self):
        result = wire.run({"count": 0})
        self.assertIn("ok", result)
        self.assertNotIn("result", result)

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（count）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 必須キーの名前が違う時も、count が無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"batch": 2})

    # 型が違う時（int でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("2", 2.0, None, [2]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad})

    # bool は int の部分類だが、型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        for bad in (True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"count": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([2])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"count": 3}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_image_batch_check_op")


if __name__ == "__main__":
    unittest.main()
