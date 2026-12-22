# wire_export_ready_check の試験（unittest）。正常系（全部 True・一部 False・全部 False）、問題の順序、必須キー欠落、型違い（bool 以外）、params の型違い（list・None）、省略時、非 dict の結果の包み、params が変更されないこと、余分なキーの無視、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_export_ready_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["全部 True の時に ok が True で problems が空になることを確かめる","一つ False の時に該当の説明だけが入ることを確かめる","全部 False の時に重み・設定・語彙の順に説明が並ぶことを確かめる","必須キーが無い時に ValueError になることを確かめる","型が bool でない時（int・str・None）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","params を省略した時は必須キー欠落で ValueError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","余分なキーは無視されることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_export_ready_check as wire

_ALL_READY = {"weights_ready": True, "config_ready": True, "vocab_ready": True}


class TestWireExportReadyCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 全部 True なら ok が True で problems は空の一覧になる
    def test_run_all_ready_returns_ok(self):
        result = wire.run(dict(_ALL_READY))
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 重みだけ未準備なら「重みが未準備」の一件になる
    def test_run_weights_missing_lists_one_problem(self):
        params = {"weights_ready": False, "config_ready": True, "vocab_ready": True}
        self.assertEqual(wire.run(params), {"ok": False, "problems": ["重みが未準備"]})

    # 範囲外: 設定だけ未準備なら「設定が未準備」の一件になる
    def test_run_config_missing_lists_one_problem(self):
        params = {"weights_ready": True, "config_ready": False, "vocab_ready": True}
        self.assertEqual(wire.run(params), {"ok": False, "problems": ["設定が未準備"]})

    # 範囲外: 語彙だけ未準備なら「語彙が未準備」の一件になる
    def test_run_vocab_missing_lists_one_problem(self):
        params = {"weights_ready": True, "config_ready": True, "vocab_ready": False}
        self.assertEqual(wire.run(params), {"ok": False, "problems": ["語彙が未準備"]})

    # 境界: 全部 False の時は重み・設定・語彙の順に三件並ぶ
    def test_run_all_missing_keeps_order(self):
        params = {"weights_ready": False, "config_ready": False, "vocab_ready": False}
        self.assertEqual(
            wire.run(params),
            {"ok": False, "problems": ["重みが未準備", "設定が未準備", "語彙が未準備"]},
        )

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（weights_ready）が無い時は ValueError にする
    def test_run_missing_weights_ready_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"config_ready": True, "vocab_ready": True})

    # 必須キー（vocab_ready）が無い時は ValueError にする
    def test_run_missing_vocab_ready_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"weights_ready": True, "config_ready": True})

    # 型が違う時（bool 以外）は ValueError にする
    def test_run_non_bool_value_raises_value_error(self):
        for bad in (1, 0, "true", None, 1.0, ["a"]):
            with self.subTest(bad=bad):
                params = dict(_ALL_READY)
                params["config_ready"] = bad
                with self.assertRaises(ValueError):
                    wire.run(params)

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([True, True, True])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(
            wire, "_TARGET", lambda weights_ready, config_ready, vocab_ready: True
        ):
            out = wire.run(dict(_ALL_READY))
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"weights_ready": False, "config_ready": True, "vocab_ready": False}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 余分なキーは無視され、必須キーだけで検査する
    def test_run_ignores_extra_keys(self):
        params = dict(_ALL_READY)
        params["extra"] = "x"
        self.assertEqual(wire.run(params), {"ok": True, "problems": []})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_export_ready_check_op")


if __name__ == "__main__":
    unittest.main()
