# wire_upload_limit_check の試験（unittest）。正常系（上限以内・上限ちょうど・上限超過）、範囲外（負の値・上限 0 以下）、必須キー欠落、型違い（bool・小数・文字列）、小数の引数に整数を受け付けること、余分なキーの無視、params の型違い（list・None）、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_upload_limit_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["上限以内の時に ok が True で problems が空になることを確かめる","上限ちょうどの時は ok が True になることを確かめる","上限を超えた時に ok が False で問題の説明が一件になることを確かめる","負のサイズや上限 0 の時に neo 側の ValueError になることを確かめる","必須キー（size_bytes・limit_mb）が無い時に ValueError になることを確かめる","型が違う時（bool・小数・文字列）に ValueError になることを確かめる","小数の引数に整数が渡った時は受け付けることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_upload_limit_check as wire

MB = 1024 * 1024


class TestWireUploadLimitCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 上限以内のサイズなら ok が True で problems が空になる
    def test_run_ok_when_under_limit(self):
        result = wire.run({"size_bytes": 100, "limit_mb": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: サイズが上限ちょうどなら ok が True になる
    def test_run_ok_at_exact_limit(self):
        result = wire.run({"size_bytes": 2 * MB, "limit_mb": 2})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 上限を 1 バイトでも超えたら ok が False で問題の説明が一件になる
    def test_run_over_limit_reports_one_problem(self):
        result = wire.run({"size_bytes": 2 * MB + 1, "limit_mb": 2})
        self.assertEqual(result, {"ok": False, "problems": ["サイズ上限を超えた"]})

    # 範囲外: サイズが負の時は neo 側の ValueError がそのまま出る
    def test_run_negative_size_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"size_bytes": -1, "limit_mb": 1})

    # 範囲外: 上限が 0 の時は neo 側の ValueError がそのまま出る
    def test_run_zero_limit_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"size_bytes": 0, "limit_mb": 0})

    # 省略: params を省略すると空の dict とみなされ、size_bytes が無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（size_bytes）が無い時は ValueError にする
    def test_run_missing_size_bytes_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"limit_mb": 1})

    # 必須キー（limit_mb）が無い時は ValueError にする
    def test_run_missing_limit_mb_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"size_bytes": 1})

    # 型が違う時（bool）は ValueError にする（size_bytes と limit_mb の両方）
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"size_bytes": True, "limit_mb": 1})
        with self.assertRaises(ValueError):
            wire.run({"size_bytes": 1, "limit_mb": False})

    # 型が違う時（小数や文字列）は ValueError にする
    def test_run_non_int_raises_value_error(self):
        for bad in (1.5, "100", None, [1]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"size_bytes": bad, "limit_mb": 1})

    # 型ヒントが float の引数には整数を受け付ける（小数の型ヒントの経路を差し替えて確かめる）
    def test_build_kwargs_accepts_int_for_float_slot(self):
        def fake(size: float) -> dict:
            return {"size": size}

        with mock.patch.object(wire, "_TARGET", fake):
            out = wire.run({"size": 3})
        self.assertEqual(out, {"size": 3})

    # 型ヒントが float の引数でも bool は受け付けない
    def test_build_kwargs_rejects_bool_for_float_slot(self):
        def fake(size: float) -> dict:
            return {"size": size}

        with mock.patch.object(wire, "_TARGET", fake):
            with self.assertRaises(ValueError):
                wire.run({"size": True})

    # 余分なキーは無視され、必要な引数だけが neo 側へ渡る
    def test_run_ignores_extra_keys(self):
        result = wire.run({"size_bytes": 5, "limit_mb": 1, "extra": "x"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"size_bytes": 1, "limit_mb": 1}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        def fake(size_bytes: int, limit_mb: int) -> bool:
            return True

        with mock.patch.object(wire, "_TARGET", fake):
            out = wire.run({"size_bytes": 1, "limit_mb": 1})
        self.assertEqual(out, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"size_bytes": 2 * MB + 1, "limit_mb": 2}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_upload_limit_check_op")


if __name__ == "__main__":
    unittest.main()
