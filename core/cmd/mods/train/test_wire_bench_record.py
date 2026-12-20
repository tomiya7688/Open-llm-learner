import copy
import unittest

from bench_record import make_record
from wire_bench_record import OP_NAME, run


# 試験に使う正常な入力
SAMPLE_PARAMS = {
    "name": "tiny-a",
    "arch": "transformer-s",
    "bpb": 1.25,
    "task_acc": 0.5,
    "ram_gb": 4.0,
    "vram_gb": 2.0,
    "tokens_per_sec": 1200.0,
    "watt": 35.0,
    "seed": 7,
}


# {"責務":{"WireBenchRecordTest":"run が make_record の結果を正しく返し、入力の検査と非変更を確かめる"},
#  "処理":["正常系で戻り値を make_record の結果と比べる","dict 以外で TypeError になることを確かめる","キー欠落で ValueError になることを確かめる","params が変わらないことを確かめる"],
#  "補足":"標準ライブラリの unittest だけを使う"}
class WireBenchRecordTest(unittest.TestCase):

    # 正常な入力で、戻り値が make_record の結果と一致することを確かめる
    def test_run_returns_same_as_make_record(self):
        expected = make_record(**SAMPLE_PARAMS)
        self.assertEqual(run(SAMPLE_PARAMS), expected)
        self.assertEqual(OP_NAME, "utility_bench_record_op")

    # dict 以外の入力は TypeError になることを確かめる
    def test_non_dict_raises_type_error(self):
        for bad in (None, [], "text", 3, ("name", "arch")):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    run(bad)

    # 必要なキーが欠けていると ValueError になることを確かめる
    def test_missing_key_raises_value_error(self):
        for key in SAMPLE_PARAMS:
            with self.subTest(missing=key):
                params = dict(SAMPLE_PARAMS)
                del params[key]
                with self.assertRaises(ValueError):
                    run(params)

    # run の前後で params の内容が変わらないことを確かめる
    def test_params_are_not_modified(self):
        params = copy.deepcopy(SAMPLE_PARAMS)
        run(params)
        self.assertEqual(params, SAMPLE_PARAMS)


if __name__ == "__main__":
    unittest.main()
