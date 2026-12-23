# wire_offload_mode_check の試験（unittest）。正常系（none・cpu・disk）、範囲外（未知の名前・大文字・前後の空白・空文字）、必須キー欠落、型違い（str でない値）、params の型違い（省略・None・list）、余分なキーの扱い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_offload_mode_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["既知の退避モードで ok が True・problems が空になることを確かめる","未知の退避モードで ok が False・problems に一件入ることを確かめる","大文字・前後の空白・空文字は受け付けないことを確かめる","必須キー（mode）が無い時に ValueError になることを確かめる","mode が str でない時（bool を含む）に ValueError になることを確かめる","params が省略・None・list の時の振る舞いを確かめる","余分なキーは無視されることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_offload_mode_check as wire


class TestWireOffloadModeCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: none は既知の退避モードなので ok が True で problems が空になる
    def test_run_none_is_ok(self):
        result = wire.run({"mode": "none"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: cpu と disk も既知の退避モードとして ok が True になる
    def test_run_cpu_and_disk_are_ok(self):
        for mode in ("cpu", "disk"):
            with self.subTest(mode=mode):
                result = wire.run({"mode": mode})
                self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 未知の退避モードは例外にせず、ok が False で problems に一件入る
    def test_run_unknown_mode_reports_problem(self):
        result = wire.run({"mode": "gpu"})
        self.assertEqual(result, {"ok": False, "problems": ["未知の退避モード"]})

    # 境界: 大文字は受け付けず、未知の退避モードとして返す
    def test_run_uppercase_mode_is_unknown(self):
        result = wire.run({"mode": "CPU"})
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["未知の退避モード"])

    # 境界: 前後に空白があるものは受け付けず、未知の退避モードとして返す
    def test_run_mode_with_spaces_is_unknown(self):
        for bad in (" cpu", "disk ", " none "):
            with self.subTest(bad=bad):
                result = wire.run({"mode": bad})
                self.assertFalse(result["ok"])

    # 境界: 空文字は既知の退避モードではないので未知として返す
    def test_run_empty_mode_is_unknown(self):
        result = wire.run({"mode": ""})
        self.assertEqual(result, {"ok": False, "problems": ["未知の退避モード"]})

    # 省略: params を省略すると空の dict とみなされ、mode が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（mode）が無い時は ValueError にする
    def test_run_missing_mode_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"other": "cpu"})

    # 型が違う時（mode が str でない）は ValueError にする（bool・None・数値・一覧を含む）
    def test_run_non_str_mode_raises_value_error(self):
        for bad in (True, 1, None, ["cpu"], b"cpu"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"mode": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(["cpu"])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 余分なキーは引数の宣言にないので無視され、mode だけで検査される
    def test_run_ignores_extra_keys(self):
        result = wire.run({"mode": "disk", "extra": 123})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda mode: True):
            out = wire.run({"mode": "cpu"})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"mode": "gpu", "extra": 1}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_offload_mode_check_op")


if __name__ == "__main__":
    unittest.main()
