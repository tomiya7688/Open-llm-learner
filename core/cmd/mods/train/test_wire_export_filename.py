# wire_export_filename の試験（unittest）。正常系、必須項目の欠落・型の誤り、params の不変、OP_NAME の値を確かめる。
# {"責務":{"module":"wire_export_filename.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["model と version から文字列の filename が返ることを確かめる","model が無い時に ValueError になることを確かめる","version が数値の時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる","params の中身が呼び出し後も変わらないことを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import copy
import unittest

import wire_export_filename as wire


class TestWireExportFilename(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: model と version から作られた filename が文字列で返る
    def test_run_returns_filename_string(self):
        result = wire.run({"model": "tomiya-neo", "version": "1.0"})
        self.assertIsInstance(result, dict)
        self.assertIsInstance(result["filename"], str)

    # model が無い時は ValueError にする
    def test_run_rejects_missing_model(self):
        with self.assertRaises(ValueError):
            wire.run({"version": "1.0"})

    # version が数値の時は ValueError にする
    def test_run_rejects_numeric_version(self):
        with self.assertRaises(ValueError):
            wire.run({"model": "tomiya-neo", "version": 1.0})

    # params が list の時は TypeError にする
    def test_run_rejects_list_params(self):
        with self.assertRaises(TypeError):
            wire.run([("model", "tomiya-neo"), ("version", "1.0")])

    # 渡した params は呼び出し後も変わらない
    def test_run_does_not_mutate_params(self):
        params = {"model": "tomiya-neo", "version": "1.0", "extra": [1, 2]}
        before = copy.deepcopy(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME は固定の操作名である
    def test_op_name(self):
        self.assertEqual(wire.OP_NAME, "utility_export_filename_op")


if __name__ == "__main__":
    unittest.main()
