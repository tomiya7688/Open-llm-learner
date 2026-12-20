# wire_checkpoint_size_check の試験（unittest）。正常系・範囲外（上限ちょうど、超過、0 の境界）、必須キー欠落、型違い（str・float・bool・None）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_checkpoint_size_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["合計が上限以下の時に ok になることを確かめる","合計が上限を超えた時に ok が False になり problems に一件入ることを確かめる","合計が上限ちょうどは ok になることを確かめる","0 の境界（1件の大きさ 0、上限 0）は ok になることを確かめる","件数上限 0 と負の値は neo 側の ValueError になることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_checkpoint_size_check as wire


class TestWireCheckpointSizeCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 合計（1件 × 件数）が上限より小さい時は ok になり、problems は空になる
    def test_run_returns_ok_when_under_limit(self):
        result = wire.run({"size_bytes": 10, "keep_count": 3, "limit_bytes": 100})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 合計が上限を超えた時は ok が False になり、「保存の合計が上限を超える」が一件入る
    def test_run_reports_problem_when_over_limit(self):
        result = wire.run({"size_bytes": 10, "keep_count": 3, "limit_bytes": 29})
        self.assertEqual(result, {"ok": False, "problems": ["保存の合計が上限を超える"]})

    # 境界: 合計が上限ちょうどは許容され ok になる
    def test_run_accepts_exact_limit(self):
        result = wire.run({"size_bytes": 10, "keep_count": 3, "limit_bytes": 30})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 1件の大きさ 0 と上限 0 の組は合計 0 なので ok になる
    def test_run_accepts_zero_size_and_zero_limit(self):
        result = wire.run({"size_bytes": 0, "keep_count": 1, "limit_bytes": 0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 件数上限 0 と負の値は neo 側の ValueError がそのまま出る
    def test_run_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"size_bytes": 10, "keep_count": 0, "limit_bytes": 100})
        with self.assertRaises(ValueError):
            wire.run({"size_bytes": -1, "keep_count": 3, "limit_bytes": 100})
        with self.assertRaises(ValueError):
            wire.run({"size_bytes": 10, "keep_count": 3, "limit_bytes": -1})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（size_bytes）が無い時は ValueError にする
    def test_run_missing_size_bytes_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"keep_count": 3, "limit_bytes": 100})

    # 必須キー（keep_count）が無い時は ValueError にする
    def test_run_missing_keep_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"size_bytes": 10, "limit_bytes": 100})

    # 必須キー（limit_bytes）が無い時は ValueError にする
    def test_run_missing_limit_bytes_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"size_bytes": 10, "keep_count": 3})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"size": 10, "keep_count": 3, "limit_bytes": 100})

    # 型が違う時（int でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("10", 1.5, None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"size_bytes": bad, "keep_count": 3, "limit_bytes": 100})
                with self.assertRaises(ValueError):
                    wire.run({"size_bytes": 10, "keep_count": bad, "limit_bytes": 100})
                with self.assertRaises(ValueError):
                    wire.run({"size_bytes": 10, "keep_count": 3, "limit_bytes": bad})

    # bool は int の部分型だが、型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"size_bytes": True, "keep_count": 3, "limit_bytes": 100})
        with self.assertRaises(ValueError):
            wire.run({"size_bytes": 10, "keep_count": False, "limit_bytes": 100})
        with self.assertRaises(ValueError):
            wire.run({"size_bytes": 10, "keep_count": 3, "limit_bytes": True})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([10, 3, 100])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda size_bytes, keep_count, limit_bytes: True):
            result = wire.run({"size_bytes": 1, "keep_count": 1, "limit_bytes": 2})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"size_bytes": 10, "keep_count": 3, "limit_bytes": 29}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_checkpoint_size_check_op")


if __name__ == "__main__":
    unittest.main()
