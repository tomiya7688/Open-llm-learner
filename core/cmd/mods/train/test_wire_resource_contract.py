"""wire_resource_contract.run の試験です。正常系・必須キーの欠落・不正な入力を確かめます。"""

import unittest

import wire_resource_contract as wire


# 試験用の正しい入力の一組です。
_VALID = {
    "max_time_s": 3600,
    "max_ram_gb": 16,
    "max_vram_gb": 8,
    "target_accuracy": 0.9,
}


# {"責務": "wire_resource_contract.run の正常系・必須キーの欠落・dict でない入力の振る舞いを確かめる", "処理": "正しい入力・問題のある入力・欠落・型の誤りを run に渡し、戻り値か例外を検査する", "引数": "なし（unittest が呼び出す）", "戻り値": "なし", "副作用": "なし", "エラー": "期待と違えば unittest の失敗になる", "補足": "run は純粋関数のため、試験の間で状態は共有しない"}
class WireResourceContractTest(unittest.TestCase):
    # 正しい入力では問題が無く、空の一覧を包んだ dict が返ることを確かめる
    def test_valid_params_return_empty_problems(self):
        result = wire.run(dict(_VALID))
        self.assertEqual(result, {"problems": []})

    # 範囲外の値は例外ではなく problems に説明文として入ることを確かめる
    def test_out_of_range_value_is_reported_in_problems(self):
        params = dict(_VALID, max_time_s=0, target_accuracy=1.5)
        result = wire.run(params)
        self.assertEqual(len(result["problems"]), 2)

    # 必須キーが一つでも欠けていれば ValueError になり、欠けたキー名が含まれることを確かめる
    def test_missing_required_key_raises_value_error(self):
        for key in wire._REQUIRED_KEYS:
            params = dict(_VALID)
            del params[key]
            with self.subTest(missing=key):
                with self.assertRaises(ValueError) as ctx:
                    wire.run(params)
                self.assertIn(key, str(ctx.exception))

    # params が dict でなければ TypeError になることを確かめる
    def test_non_dict_params_raises_type_error(self):
        for bad in (None, [], "text", 123):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    wire.run(bad)

    # 数値でない値は check_resource_contract の TypeError がそのまま伝わることを確かめる
    def test_non_numeric_value_raises_type_error(self):
        params = dict(_VALID, max_ram_gb="16")
        with self.assertRaises(TypeError):
            wire.run(params)

    # 入力の params が変更されないことを確かめる
    def test_params_are_not_mutated(self):
        params = dict(_VALID)
        before = dict(params)
        wire.run(params)
        self.assertEqual(params, before)

    # OP_NAME が仕様どおりの名前であることを確かめる
    def test_op_name(self):
        self.assertEqual(wire.OP_NAME, "utility_resource_contract_op")


if __name__ == "__main__":
    unittest.main()
