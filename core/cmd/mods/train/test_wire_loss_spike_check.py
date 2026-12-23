# wire_loss_spike_check の試験（unittest）。正常系（急上昇なし・急上昇あり）、境界（ちょうど 2 倍）、int の受け入れ、必須キー欠落、型違い（bool・文字列・None）、neo 側の範囲外（負・非有限）、params の型違い、非 dict の結果の包み、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_loss_spike_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["前回と同じ損失で問題なしになることを確かめる","今回が前回の 2 倍を超えると急上昇になることを確かめる","ちょうど 2 倍は問題なしになることを確かめる","int の値を float の引数として受け入れることを確かめる","必須キー（prev_loss・loss）が無い時に ValueError になることを確かめる","型が違う時（bool・文字列・None）に ValueError になることを確かめる","neo 側の範囲外（負・非有限）が ValueError として出ることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_loss_spike_check as wire


class TestWireLossSpikeCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 損失が前回より小さければ ok が True で problems は空
    def test_run_ok_when_loss_decreases(self):
        result = wire.run({"prev_loss": 1.0, "loss": 0.5})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲外: 今回が前回の 2 倍を超えれば「損失が急上昇」を含む問題になる
    def test_run_flags_spike_when_more_than_double(self):
        result = wire.run({"prev_loss": 1.0, "loss": 2.5})
        self.assertEqual(result, {"ok": False, "problems": ["損失が急上昇"]})

    # 境界: ちょうど 2 倍は急上昇とみなさず ok が True になる
    def test_run_exact_double_is_ok(self):
        result = wire.run({"prev_loss": 1.5, "loss": 3.0})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 境界: 前回が 0 で今回が 0 より大きい時は急上昇になる
    def test_run_zero_prev_with_positive_loss_is_spike(self):
        result = wire.run({"prev_loss": 0.0, "loss": 0.1})
        self.assertEqual(result, {"ok": False, "problems": ["損失が急上昇"]})

    # 型: float の引数には int を受け入れ、そのまま検査する
    def test_run_accepts_int_for_float_slots(self):
        self.assertEqual(wire.run({"prev_loss": 2, "loss": 4}), {"ok": True, "problems": []})
        self.assertEqual(wire.run({"prev_loss": 2, "loss": 5}), {"ok": False, "problems": ["損失が急上昇"]})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（prev_loss）が無い時は ValueError にする
    def test_run_missing_prev_loss_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"loss": 1.0})

    # 必須キー（loss）が無い時は ValueError にする
    def test_run_missing_loss_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"prev_loss": 1.0})

    # 型違い: bool は数値として扱わず ValueError にする（prev_loss・loss の両方）
    def test_run_bool_raises_value_error(self):
        with self.subTest(slot="prev_loss"):
            with self.assertRaises(ValueError):
                wire.run({"prev_loss": True, "loss": 1.0})
        with self.subTest(slot="loss"):
            with self.assertRaises(ValueError):
                wire.run({"prev_loss": 1.0, "loss": False})

    # 型違い: 文字列や None は ValueError にする
    def test_run_non_numeric_raises_value_error(self):
        for bad in ("1.0", None, [1.0]):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"prev_loss": bad, "loss": 1.0})

    # 範囲外: 負の損失は neo 側の ValueError がそのまま出る
    def test_run_negative_loss_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"prev_loss": 1.0, "loss": -0.1})

    # 範囲外: nan や inf は neo 側の ValueError がそのまま出る
    def test_run_non_finite_raises_value_error(self):
        for bad in (float("nan"), float("inf")):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"prev_loss": 1.0, "loss": bad})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"prev_loss": 1.0, "loss": 1.0}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda prev_loss, loss: "spike"):
            out = wire.run({"prev_loss": 1.0, "loss": 1.0})
        self.assertEqual(out, {"result": "spike"})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {"prev_loss": 1.0, "loss": 3.0}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_loss_spike_check_op")


if __name__ == "__main__":
    unittest.main()
