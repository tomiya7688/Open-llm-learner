# strata_contract の試験。通信は行わず、要求の辞書と応答の辞書だけを入力にして確かめる。
# {"責務":{"module":"要求の形・前後の空白の扱い・欠けた鍵や形の違う応答で ValueError を出すことを確かめる"},
#  "処理":["関数を直接呼ぶ","外部へは接続しない"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","外部":"なし"}}
import unittest

import strata_contract


# {"責務":{"StrataContractTest":"要求の形と応答の読取り、欠けた鍵の ValueError を確かめる"},"引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
class StrataContractTest(unittest.TestCase):
    # {"責務":{"test_build_request_shape":"要求が model と user の messages を持つ辞書になる"}}
    def test_build_request_shape(self):
        req = strata_contract.build_request("strata", "こんにちは")
        self.assertEqual(req, {"model": "strata", "messages": [{"role": "user", "content": "こんにちは"}]})

    # {"責務":{"test_build_request_strips_spaces":"前後の空白は落として要求に入れる"}}
    def test_build_request_strips_spaces(self):
        req = strata_contract.build_request(" strata ", "  文  ")
        self.assertEqual(req["model"], "strata")
        self.assertEqual(req["messages"][0]["content"], "文")

    # {"責務":{"test_build_request_rejects_missing_values":"模型名や入力が無い・空の時は ValueError"}}
    def test_build_request_rejects_missing_values(self):
        for model_id, prompt in [(None, "x"), ("strata", None), ("", "x"), ("strata", "  "), (1, "x")]:
            with self.subTest(model_id=model_id, prompt=prompt):
                with self.assertRaises(ValueError):
                    strata_contract.build_request(model_id, prompt)

    # {"責務":{"test_parse_response_returns_text":"OpenAI 互換の応答から本文と終了の理由を取り出す"}}
    def test_parse_response_returns_text(self):
        body = {"choices": [{"message": {"role": "assistant", "content": "答え"}, "finish_reason": "stop"}]}
        self.assertEqual(strata_contract.parse_response(body), {"text": "答え", "finish_reason": "stop"})

    # {"責務":{"test_parse_response_finish_reason_optional":"終了の理由が無い応答は None として返す"}}
    def test_parse_response_finish_reason_optional(self):
        body = {"choices": [{"message": {"content": "答え"}}]}
        self.assertIsNone(strata_contract.parse_response(body)["finish_reason"])

    # {"責務":{"test_parse_response_missing_keys_raise":"choices・message・content が欠けた応答は ValueError"}}
    def test_parse_response_missing_keys_raise(self):
        bad = [
            {},
            {"choices": []},
            {"choices": "x"},
            {"choices": [{}]},
            {"choices": [{"message": "x"}]},
            {"choices": [{"message": {}}]},
            {"choices": [{"message": {"content": 3}}]},
        ]
        for body in bad:
            with self.subTest(body=body):
                with self.assertRaises(ValueError):
                    strata_contract.parse_response(body)

    # {"責務":{"test_parse_response_non_dict_raises":"辞書でない応答（None・文字列）は ValueError"}}
    def test_parse_response_non_dict_raises(self):
        for body in [None, "text", ["a"]]:
            with self.subTest(body=body):
                with self.assertRaises(ValueError):
                    strata_contract.parse_response(body)


if __name__ == "__main__":
    unittest.main()
