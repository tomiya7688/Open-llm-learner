# wire_agent_log_size_check の試験（unittest）。正常系、必須項目の欠落と型の誤り、params の型の誤りを確かめる。
# {"責務":{"module":"wire_agent_log_size_check.run の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["lines=50, limit=1000 で判定結果の dict になることを確かめる","lines が無い時に ValueError になることを確かめる","limit が文字列の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_agent_log_size_check as wire


class TestWireAgentLogSizeCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: lines=50, limit=1000 は判定結果の dict を返す
    def test_run_returns_dict_for_valid_params(self):
        result = wire.run({"lines": 50, "limit": 1000})
        self.assertIsInstance(result, dict)
        self.assertEqual(result, {"ok": True, "problems": []})

    # lines が無い時は ValueError にする
    def test_run_rejects_missing_lines(self):
        with self.assertRaises(ValueError):
            wire.run({"limit": 1000})

    # limit が文字列の時は ValueError にする
    def test_run_rejects_string_limit(self):
        with self.assertRaises(ValueError):
            wire.run({"lines": 50, "limit": "1000"})

    # params が list の時は TypeError にする
    def test_run_rejects_list_params(self):
        with self.assertRaises(TypeError):
            wire.run([50, 1000])


if __name__ == "__main__":
    unittest.main()
