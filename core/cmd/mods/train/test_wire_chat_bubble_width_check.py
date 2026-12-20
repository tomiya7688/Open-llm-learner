# wire_chat_bubble_width_check の試験（unittest）。正常系、必須キー欠落、型違い、params の型違い、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_bubble_width_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の幅で ok になることを確かめる","範囲外の幅で problems に一件入ることを確かめる","必須キーが無い時に ValueError になることを確かめる","型が違う時（bool を含む）に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_chat_bubble_width_check as wire


class TestWireChatBubbleWidthCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 範囲内（両端を含む 40 と 100、中間の 70）は ok になる
    def test_run_returns_ok_for_width_in_range(self):
        for value in (40, 70, 100):
            with self.subTest(value=value):
                result = wire.run({"value": value})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 範囲外の幅は ok が False で、problems に一件入る
    def test_run_reports_problem_for_width_out_of_range(self):
        for value in (39, 101, 0, -5):
            with self.subTest(value=value):
                result = wire.run({"value": value})
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 正常系: params を省略した時は空の dict として扱われ、必須キー不足の ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（value）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 型が違う時（int でない値、bool を含む）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in (None, 70.0, "70", [70], True, False):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"value": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([70])

    # params を変更しないことを確かめる
    def test_run_does_not_mutate_params(self):
        params = {"value": 70}
        wire.run(params)
        self.assertEqual(params, {"value": 70})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_bubble_width_check_op")


if __name__ == "__main__":
    unittest.main()
