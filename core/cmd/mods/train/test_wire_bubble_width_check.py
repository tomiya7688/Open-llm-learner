# 発話の表示幅チェック操作（wire_bubble_width_check）の試験。
# {"責務":"run の正常系と異常系（キー無し・型違い・params の型違い）を確かめる","処理":["正常な値 480 で結果が返ることを確かめる","キー無しは ValueError","型違い（文字列）は ValueError","params が list は TypeError"],"引数":{},"戻り値":{"型":"なし","内容":"unittest のテストケースを提供する"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"なし":"試験の失敗は unittest の失敗として報告される"}}
import unittest

import wire_bubble_width_check


# {"責務":"wire_bubble_width_check.run の振る舞いを試験する","処理":"正常系・キー無し・型違い・params の型違いを個別に確かめる","引数":{},"戻り値":"なし","副作用":{"ファイル":"なし","通信":"なし"},"エラー":"なし"}
class WireBubbleWidthCheckTest(unittest.TestCase):
    # 正常な値で結果の dict が返ることを確かめる
    def test_normal_value_returns_result(self):
        result = wire_bubble_width_check.run({"width": 480})
        self.assertIsInstance(result, dict)
        self.assertEqual(result, {"ok": False, "problems": ["範囲外"]})

    # キーが無い時は ValueError になることを確かめる
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_bubble_width_check.run({})

    # 型違い（文字列）の時は ValueError になることを確かめる
    def test_wrong_type_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_bubble_width_check.run({"width": "480"})

    # params が list の時は TypeError になることを確かめる
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_bubble_width_check.run([480])


if __name__ == "__main__":
    unittest.main()
