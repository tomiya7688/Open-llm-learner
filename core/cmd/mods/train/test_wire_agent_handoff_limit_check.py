# wire_agent_handoff_limit_check の試験（unittest）。正常系、必須項目と型の誤り、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_agent_handoff_limit_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["length=800、limit=4000 で dict が返ることを確かめる","length が無い時に ValueError になることを確かめる","limit が文字列の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_agent_handoff_limit_check as wire


class TestWireAgentHandoffLimitCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: length=800、limit=4000 で dict が返る
    def test_run_returns_dict(self):
        result = wire.run({"length": 800, "limit": 4000})
        self.assertIsInstance(result, dict)
        self.assertEqual(result, {"ok": True, "problems": []})

    # length が無い時は ValueError にする
    def test_run_requires_length(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 4000})

    # limit が文字列の時は ValueError にする
    def test_run_rejects_string_limit(self):
        with self.assertRaises(ValueError):
            wire.run({"length": 800, "limit": "4000"})

    # params が list の時は TypeError にする
    def test_run_rejects_list_params(self):
        with self.assertRaises(TypeError):
            wire.run([800, 4000])

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_agent_handoff_limit_check_op")


if __name__ == "__main__":
    unittest.main()
