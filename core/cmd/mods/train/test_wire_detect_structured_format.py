"""wire_detect_structured_format の配信 op を確かめる単体試験です。"""

import unittest

import wire_detect_structured_format


# {"責務": "配信 op run の入出力と例外を確かめる試験を集める", "処理": "OP_NAME、正常系、不正な入力、不変性を順に確かめる", "引数": "なし（unittest が実行する）", "戻り値": "なし", "フィールド": "なし", "副作用": "なし", "エラー": "試験が失敗すると unittest が報告する", "補足": "判定の中身は detect_structured_format 側の試験に任せる"}
class TestWireDetectStructuredFormat(unittest.TestCase):

    # 配信 op の名前が仕様どおりか確かめる
    def test_op_name(self):
        self.assertEqual(
            wire_detect_structured_format.OP_NAME,
            "utility_detect_structured_format_op",
        )

    # 小さな JSON を渡すと、format キーを持つ dict が返ることを確かめる
    def test_normal_call_returns_format_key(self):
        result = wire_detect_structured_format.run({"text": '{"a": 1}'})
        self.assertIsInstance(result, dict)
        self.assertIn("format", result)
        self.assertEqual(result["format"]["形式"], "json")

    # dict 以外を渡すと TypeError になることを確かめる
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_detect_structured_format.run("text")
        with self.assertRaises(TypeError):
            wire_detect_structured_format.run(None)

    # text が無い dict を渡すと ValueError になることを確かめる
    def test_missing_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_detect_structured_format.run({})

    # 渡した params が変更されないことを確かめる
    def test_input_dict_is_not_mutated(self):
        params = {"text": '{"a": 1}'}
        snapshot = dict(params)
        wire_detect_structured_format.run(params)
        self.assertEqual(params, snapshot)


if __name__ == "__main__":
    unittest.main()
