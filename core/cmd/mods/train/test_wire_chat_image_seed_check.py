# wire_chat_image_seed_check の試験（unittest）。正常系、seed の欠落・型の誤り、params の型の誤りを確かめる。
# {"責務":{"module":"wire_chat_image_seed_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["seed=42 で戻り値が dict であることを確かめる","seed が無い時、文字列の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest

import wire_chat_image_seed_check as wire


class TestWireChatImageSeedCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: seed=42 のとき、戻り値は dict である
    def test_run_returns_dict_for_seed_42(self):
        result = wire.run({"seed": 42})
        self.assertIsInstance(result, dict)

    # seed が無い時は ValueError にする
    def test_run_without_seed_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # seed が文字列の時は ValueError にする
    def test_run_with_string_seed_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire.run({"seed": "42"})

    # params が list の時は TypeError にする
    def test_run_with_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire.run([{"seed": 42}])


if __name__ == "__main__":
    unittest.main()
