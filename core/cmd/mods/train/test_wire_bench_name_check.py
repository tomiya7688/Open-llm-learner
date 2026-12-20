# wire_bench_name_check の試験（unittest）。正常系、キー無し・None の ValueError、型の誤りの TypeError、戻り値の包みを確かめる。
# {"責務":{"module":"wire_bench_name_check.run と OP_NAME の振る舞いを標準ライブラリの unittest で確かめる"},
#  "処理":["正常な name で結果が返ることを確かめる","name が無い時に ValueError になることを確かめる","params が list の時に TypeError になることを確かめる","dict でない戻り値が result で包まれることを確かめる","OP_NAME の値を確かめる"],
#  "引数":{},
#  "戻り値":{"型":"なし","内容":"unittest の試験クラスを提供する"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"AssertionError":"試験が期待と異なる時"}}
import unittest
from unittest import mock

import wire_bench_name_check as wire


class TestWireBenchNameCheck(unittest.TestCase):
    # {"責務":"run の正常系と異常系、OP_NAME を確かめる","処理":["各試験は独立した入力で行う"],"引数":{},"戻り値":{"型":"なし","内容":"試験メソッドの集まり"},"副作用":{"ファイル":"なし"},"エラー":{"AssertionError":"期待と異なる時"}}

    # 正常系: 正しい形式の名前は ok が True になる
    def test_run_returns_ok_for_valid_name(self):
        result = wire.run({"name": "bench-01"})
        self.assertEqual(result, {"ok": True, "problems": []})

    # 正常系: 形式の違う名前は ok が False になり、problems に理由が入る
    def test_run_returns_problems_for_invalid_name(self):
        result = wire.run({"name": "Bench Name"})
        self.assertEqual(result, {"ok": False, "problems": ["名前の形式が違う"]})

    # キーが無い時は ValueError にする
    def test_run_raises_value_error_when_name_missing(self):
        with self.assertRaises(ValueError):
            wire.run({})

    # name が None の時は ValueError にする
    def test_run_raises_value_error_when_name_is_none(self):
        with self.assertRaises(ValueError):
            wire.run({"name": None})

    # dict でない入力（list・文字列・None）は TypeError にする
    def test_run_rejects_non_dict_params(self):
        for bad in (["name"], "name", None, 1):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    wire.run(bad)

    # 戻り値が dict でない時は {"result": 戻り値} に包む
    def test_run_wraps_non_dict_result(self):
        with mock.patch.object(wire, "neo_bench_name_check", return_value="raw"):
            self.assertEqual(wire.run({"name": "abc"}), {"result": "raw"})

    # OP_NAME の値は固定の文字列である
    def test_op_name_value(self):
        self.assertEqual(wire.OP_NAME, "utility_bench_name_check_op")


if __name__ == "__main__":
    unittest.main()
