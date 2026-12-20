# wire_agent_backoff_ms_check の試験。正常系、必須キー無し・型違いの ValueError、params が dict でない時の TypeError を確かめる。
# {"責務":"wire_agent_backoff_ms_check.run の正常系と異常系を確かめる",
#  "処理":["正常な値で dict が返ることを確かめる","必須キー無し・型違いで ValueError になることを確かめる","params が list なら TypeError になることを確かめる","戻り値が dict でない時に包まれることを確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"なし":"試験の失敗は unittest が報告する"}}
import copy
import unittest
from unittest import mock

import wire_agent_backoff_ms_check as wire


# {"責務":"run の試験をまとめる","処理":["正常系、異常系、包みの各試験を行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドを持つ"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"各試験の失敗は unittest が報告する"}}
class TestWireAgentBackoffMsCheck(unittest.TestCase):
    # 正常な値で dict が返ることを確かめる
    def test_normal_value_returns_dict(self):
        result = wire.run({"ms": 100})
        self.assertIsInstance(result, dict)
        self.assertEqual(result, {"ok": True, "problems": []})

    # 範囲の外の値でも dict が返り、ok が False になることを確かめる
    def test_out_of_range_returns_dict_with_problem(self):
        result = wire.run({"ms": 60001})
        self.assertIsInstance(result, dict)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 省略された時は ms が無いため ValueError になることを確かめる
    def test_omitted_params_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run()

    # 必須キー（ms）が無い時は ValueError になることを確かめる
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # 型違い（str・bool・None）は ValueError になることを確かめる
    def test_wrong_type_raises_value_error(self):
        for value in ("100", True, None, 1.5):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    wire.run({"ms": value})

    # params が list の時は TypeError になることを確かめる
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([100])

    # params を変更しないことを確かめる
    def test_params_not_modified(self):
        params = {"ms": 100}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # 操作の名前が規定の値であることを確かめる
    def test_op_name(self):
        self.assertEqual(wire.OP_NAME, "utility_agent_backoff_ms_check_op")

    # 関数の戻り値が dict でない時に {"result": 戻り値} に包まれることを確かめる
    def test_non_dict_result_is_wrapped(self):
        with mock.patch.object(wire, "neo_agent_backoff_ms_check", return_value=5):
            result = wire.run({"ms": 100})
        self.assertEqual(result, {"result": 5})


if __name__ == "__main__":
    unittest.main()
