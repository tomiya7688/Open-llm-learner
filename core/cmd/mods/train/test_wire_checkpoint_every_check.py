# wire_checkpoint_every_check の試験（unittest）。正常系、範囲外（ちょうど、超過、0 と負）、必須キー欠落（省略を含む）、型違い（str・float・None・list・bool）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_checkpoint_every_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["保存間隔が総ステップ以下の時に ok になることを確かめる","保存間隔が総ステップを超えた時に ok が False になり problems に一件入ることを確かめる","保存間隔ちょうどは ok になることを確かめる","0 と負の値は neo 側の ValueError になることを確かめる","必須キーが無い時（省略を含む）に ValueError になることを確かめる","型が違う時（bool を含む）に ValueError になることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_checkpoint_every_check as wire


class TestWireCheckpointEveryCheck(unittest.TestCase):
    # {"責務":"run の正常系・範囲外・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 保存間隔が総ステップより短い時は ok になり、problems は空になる
    def test_run_returns_ok_when_every_within_total(self):
        result = wire.run({"every": 100, "total_steps": 1000})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 保存間隔が総ステップを超えた時は ok が False になり、「保存間隔が長すぎる」が一件入る
    def test_run_reports_problem_when_every_over_total(self):
        result = wire.run({"every": 1001, "total_steps": 1000})
        self.assertEqual(result, {"ok": False, "problems": ["保存間隔が長すぎる"]})

    # 境界: 保存間隔と総ステップが等しい時は許容され ok になる
    def test_run_accepts_every_equal_to_total(self):
        result = wire.run({"every": 1000, "total_steps": 1000})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 両方とも 1 の時は ok になる（下限）
    def test_run_accepts_minimum_values(self):
        result = wire.run({"every": 1, "total_steps": 1})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 0 や負の値は neo 側の ValueError がそのまま出る
    def test_run_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"every": 0, "total_steps": 10})
        with self.assertRaises(ValueError):
            wire.run({"every": 1, "total_steps": 0})
        with self.assertRaises(ValueError):
            wire.run({"every": -1, "total_steps": 10})
        with self.assertRaises(ValueError):
            wire.run({"every": 1, "total_steps": -5})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（every）が無い時は ValueError にする
    def test_run_missing_every_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"total_steps": 1000})

    # 必須キー（total_steps）が無い時は ValueError にする
    def test_run_missing_total_steps_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"every": 100})

    # 必須キーの名前が違う時も、必要なキーが無いので ValueError にする
    def test_run_wrong_key_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"interval": 100, "total_steps": 1000})
        with self.assertRaises(ValueError):
            wire.run({"every": 100, "steps": 1000})

    # 型が違う時（int でない値）は ValueError にする
    def test_run_wrong_type_raises_value_error(self):
        for bad in ("10", 1.5, None, ["a"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"every": bad, "total_steps": 1000})
                with self.assertRaises(ValueError):
                    wire.run({"every": 100, "total_steps": bad})

    # bool は int の部分型だが、型違いとして ValueError にする
    def test_run_bool_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"every": True, "total_steps": 1000})
        with self.assertRaises(ValueError):
            wire.run({"every": 100, "total_steps": False})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([100, 1000])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda every, total_steps: True):
            result = wire.run({"every": 1, "total_steps": 2})
        self.assertEqual(result, {"result": True})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"every": 1001, "total_steps": 1000}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_checkpoint_every_check_op")


if __name__ == "__main__":
    unittest.main()
