# wire_agent_pause_check の試験（unittest）。正常系、型と値の誤り、params の不変、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_agent_pause_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["reason が有る時に dict が返ることを確かめる","reason の無い・数値の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる","params の中身が呼び出し後も変わらないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest

import wire_agent_pause_check as wire


class TestWireAgentPauseCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: reason を渡すと dict が返る
    def test_run_returns_dict_for_reason(self):
        result = wire.run({"reason": "利用者の確認待ち"})
        self.assertIsInstance(result, dict)

    # reason が無い時は ValueError にする
    def test_run_rejects_missing_reason(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # reason が数値の時は ValueError にする
    def test_run_rejects_non_str_reason(self):
        with self.assertRaises(ValueError):
            wire.run({"reason": 1})

    # params が list の時は TypeError にする
    def test_run_rejects_list_params(self):
        with self.assertRaises(TypeError):
            wire.run(["reason"])

    # 渡した params は呼び出し後も変わらない
    def test_run_does_not_mutate_params(self):
        params = {"reason": "利用者の確認待ち", "k": [1, 2]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_agent_pause_check_op")


if __name__ == "__main__":
    unittest.main()
