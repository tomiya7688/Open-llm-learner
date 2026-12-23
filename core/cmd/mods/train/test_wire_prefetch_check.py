# wire_prefetch_check の試験（unittest）。正常系（的中・一部的中・空の先読み）、丸め、必須キー欠落、配列の型違い、要素の不正（neo 側の例外）、bool の拒否、params の型違い（省略・list・None）、非 dict の結果の包み、dict の結果の素通し、params が変更されないこと、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_prefetch_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["全て的中した時に的中率 1.0 になることを確かめる","一部だけ的中した時に的中率と {\"result\": 値} の包みを確かめる","先読みが空の時に 0.0 になることを確かめる","小数第 4 位に丸められることを確かめる","必須キー（prefetch・use_sequence）が無い時に ValueError になることを確かめる","配列の型が違う時（dict・文字列）に ValueError になることを確かめる","要素の不正（鍵の欠落・範囲外・bool）は neo 側の例外が出ることを確かめる","params が list や None の時に TypeError になることを確かめる","関数の戻り値が dict でない時に {\"result\": 値} に包まれることを確かめる","関数の戻り値が dict の時にそのまま返ることを確かめる","run が params を変更しないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest
from unittest import mock

import wire_prefetch_check as wire


class TestWirePrefetchCheck(unittest.TestCase):
    # {"責務":"run の正常系・境界・異常系と OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 先読みが全て次の使用と一致すれば的中率は 1.0 になる
    def test_run_all_hits_returns_one(self):
        params = {
            "prefetch": [{"at_step": 0, "prefetch": 1}, {"at_step": 1, "prefetch": 2}],
            "use_sequence": [0, 1, 2],
        }
        self.assertEqual(wire.run(params), {"result": 1.0})

    # 範囲外: 一部だけ的中した時は的中数 ÷ 先読みの数になり、{"result": 値} に包まれる
    def test_run_partial_hit_is_wrapped(self):
        params = {
            "prefetch": [{"at_step": 0, "prefetch": 1}, {"at_step": 1, "prefetch": 5}],
            "use_sequence": [0, 1, 2, 3],
        }
        self.assertEqual(wire.run(params), {"result": 0.5})

    # 境界: 先読みが空の時は、使用順に関係なく 0.0 になる
    def test_run_empty_prefetch_returns_zero(self):
        self.assertEqual(wire.run({"prefetch": [], "use_sequence": [0, 1]}), {"result": 0.0})

    # 丸め: 的中率は小数第 4 位に丸められる（1 ÷ 3 は 0.3333）
    def test_run_rounds_to_four_decimals(self):
        params = {
            "prefetch": [
                {"at_step": 0, "prefetch": 1},
                {"at_step": 1, "prefetch": 9},
                {"at_step": 2, "prefetch": 9},
            ],
            "use_sequence": [0, 1, 2, 3],
        }
        self.assertEqual(wire.run(params), {"result": 0.3333})

    # 範囲外: 一件も的中しなければ 0.0 になる
    def test_run_no_hit_returns_zero(self):
        params = {"prefetch": [{"at_step": 0, "prefetch": 7}], "use_sequence": [0, 1]}
        self.assertEqual(wire.run(params), {"result": 0.0})

    # 必須キー（prefetch）が無い時は ValueError にする
    def test_run_missing_prefetch_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"use_sequence": [0, 1]})

    # 必須キー（use_sequence）が無い時は ValueError にする
    def test_run_missing_use_sequence_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"prefetch": []})

    # 省略: params を省略すると空の dict とみなされ、必須キーが無いので ValueError になる
    def test_run_without_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 型が違う時（prefetch が dict や文字列）は ValueError にする
    def test_run_non_list_prefetch_raises_value_error(self):
        for bad in ({"at_step": 0, "prefetch": 1}, "abc", 3, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"prefetch": bad, "use_sequence": [0, 1]})

    # 型が違う時（use_sequence が配列でない）は ValueError にする
    def test_run_non_list_use_sequence_raises_value_error(self):
        for bad in ("01", 1.5, None, {0: 1}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    wire.run({"prefetch": [], "use_sequence": bad})

    # 要素の不正（先読みの鍵 prefetch が無い）は neo 側の ValueError がそのまま出る
    def test_run_element_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"prefetch": [{"at_step": 0}], "use_sequence": [0, 1]})

    # 要素の不正（at_step が範囲外）は neo 側の ValueError がそのまま出る
    def test_run_at_step_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"prefetch": [{"at_step": 5, "prefetch": 1}], "use_sequence": [0, 1]})

    # 要素の不正（bool）は整数として拒否し、neo 側の TypeError が出る
    def test_run_bool_in_numeric_slot_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run({"prefetch": [], "use_sequence": [True, 1]})
        with self.assertRaises(TypeError):
            wire.run({"prefetch": [{"at_step": 0, "prefetch": True}], "use_sequence": [0, 1]})

    # params が list の時は TypeError にする
    def test_run_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"prefetch": [], "use_sequence": []}])

    # params が None の時も dict ではないので TypeError にする（省略とは区別する）
    def test_run_none_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run(None)

    # 戻り値が dict でない時は {"result": 値} に包む（neo の戻り値を差し替えて確かめる）
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda prefetch, use_sequence: 0.25):
            out = wire.run({"prefetch": [], "use_sequence": []})
        self.assertEqual(out, {"result": 0.25})

    # 戻り値が dict の時はそのまま返す（包まない）
    def test_run_passes_through_dict_result(self):
        with mock.patch.object(wire, "_TARGET", lambda prefetch, use_sequence: {"rate": 0.5}):
            out = wire.run({"prefetch": [], "use_sequence": []})
        self.assertEqual(out, {"rate": 0.5})

    # run は params を変更しない
    def test_run_does_not_modify_params(self):
        params = {
            "prefetch": [{"at_step": 0, "prefetch": 1}, {"at_step": 1, "prefetch": 5}],
            "use_sequence": [0, 1, 2],
        }
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_prefetch_check_op")


if __name__ == "__main__":
    unittest.main()
