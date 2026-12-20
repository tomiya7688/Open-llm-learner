"""wire_external_send_warning の配信 op の試験です。"""

import unittest

from wire_external_send_warning import OP_NAME, run


class WireExternalSendWarningTest(unittest.TestCase):
    # 試験の共通の前提を確かめる

    def test_op_name(self):
        # 配信 op の名前が仕様どおりか確かめる
        self.assertEqual(OP_NAME, "utility_external_send_warning_op")

    def test_empty_params_returns_dict_with_warning(self):
        # 空の params で dict が返り、warning キーを持つか確かめる
        result = run({})
        self.assertIsInstance(result, dict)
        self.assertIn("warning", result)

    def test_omitted_params_returns_dict_with_warning(self):
        # params を省略しても dict が返り、warning キーを持つか確かめる
        result = run()
        self.assertIsInstance(result, dict)
        self.assertIn("warning", result)

    def test_params_list_raises_type_error(self):
        # params が list の時は TypeError になるか確かめる
        with self.assertRaises(TypeError):
            run([])

    def test_active_settings_string_raises_value_error(self):
        # active_settings が文字列の時は ValueError になるか確かめる
        with self.assertRaises(ValueError):
            run({"active_settings": "abc"})

    def test_active_settings_list_is_not_mutated(self):
        # 列を渡しても呼び出し側の list が変わらないか確かめる
        settings = ["x"]
        params = {"active_settings": settings}
        result = run(params)
        self.assertIn("warning", result)
        self.assertEqual(settings, ["x"])
        self.assertEqual(params, {"active_settings": ["x"]})


if __name__ == "__main__":
    unittest.main()
