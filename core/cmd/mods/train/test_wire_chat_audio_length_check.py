# wire_chat_audio_length_check の試験（unittest）。正常系、範囲外、必須キー欠落、型違い、params の型違い、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_chat_audio_length_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["範囲内の長さで ok になることを確かめる","範囲外の長さで ok が偽になり problems に一件入ることを確かめる","必須キーが無い時に ValueError になることを確かめる","型が違う時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる","params を省略した時に ValueError になることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_chat_audio_length_check as wire


class TestWireChatAudioLengthCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 0 より大きく 600 以下の小数は ok になる
    def test_run_returns_ok_for_length_in_range(self):
        result = wire.run({"length": 10.5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 上限の 600 の整数も ok になる
    def test_run_accepts_int_at_upper_bound(self):
        result = wire.run({"length": 600})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 範囲外（0 以下・600 超え）は ok が False で、problems に一件入る
    def test_run_reports_problem_for_out_of_range(self):
        for bad in (0, -1.0, 600.5, 601):
            with self.subTest(bad=bad):
                result = wire.run({"length": bad})
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 必須キー（length）が無い時は ValueError にする
    def test_run_missing_required_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # params を省略した時も、必須キーが無いので ValueError にする
    def test_run_omitted_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（数値でない値、bool を含む）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("10", None, True, False, [1], b"1"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"length": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([10])

    # params が None の時も dict でないので TypeError にする
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # run は params を変更しない
    def test_run_does_not_change_params(self):
        params = {"length": 30}
        wire.run(params)
        self.assertEqual(params, {"length": 30})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_chat_audio_length_check_op")


if __name__ == "__main__":
    unittest.main()
