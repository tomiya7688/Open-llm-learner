# wire_agent_input_size_check の試験（unittest）。正常系、text の欠落・型の誤り、params の型の誤りを確かめる。
# {"責務":{"module":"wire_agent_input_size_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["短い入力で判定結果の dict が返ることを確かめる","text が無い・数値の時に ValueError になることを確かめる","params が dict でない時に TypeError になることを確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_agent_input_size_check as wire


class TestWireAgentInputSizeCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 短い入力は dict で返り、上限以下なので ok になる
    def test_run_returns_dict_for_short_text(self):
        result = wire.run({"text": "短い入力"})
        self.assertIsInstance(result, dict)
        self.assertTrue(result["ok"])

    # text が無い時は ValueError にする
    def test_run_rejects_missing_text(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # text が数値の時は ValueError にする
    def test_run_rejects_non_str_text(self):
        with self.assertRaises(ValueError):
            wire.run({"text": 123})

    # params が list の時は TypeError にする
    def test_run_rejects_list_params(self):
        with self.assertRaises(TypeError):
            wire.run(["text"])


if __name__ == "__main__":
    unittest.main()
