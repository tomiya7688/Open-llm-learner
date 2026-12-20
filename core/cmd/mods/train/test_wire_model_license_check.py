# wire_model_license_check の run を確認する単体試験。
# {"責務":{"module":"wire_model_license_check.run の正常系と異常系（ValueError・TypeError）を確かめる"},
#  "処理":["apache-2.0 で dict が返ることを確かめる","license_name の欠落・数値で ValueError になることを確かめる","params が list の時 TypeError になることを確かめる"],
#  "引数":{"なし":"unittest から実行される"},
#  "戻り値":{"型":"なし","内容":"unittest の結果で示す"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"期待する結果と異なる時"}}
import unittest

from wire_model_license_check import run


# {"責務":"wire_model_license_check.run の振る舞いを確かめる試験を集める","処理":["正常系と異常系を個別のメソッドで確かめる"],"引数":{},"戻り値":{"型":"なし","内容":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}
class WireModelLicenseCheckTest(unittest.TestCase):
    # 正常な license_name で dict が返ることを確かめる
    def test_returns_dict_for_apache_license(self):
        result = run({"license_name": "apache-2.0"})
        self.assertIsInstance(result, dict)

    # license_name が無い時は ValueError になることを確かめる
    def test_missing_license_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({})

    # license_name が数値の時は ValueError になることを確かめる
    def test_numeric_license_name_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"license_name": 2})

    # params が list の時は TypeError になることを確かめる
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            run(["license_name", "apache-2.0"])


if __name__ == "__main__":
    unittest.main()
