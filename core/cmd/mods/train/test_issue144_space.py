"""issue144_space.py の単体試験。"""

import unittest

from issue144_space import (
    ALLOWED_KINDS,
    count_space,
    enumerate_architectures,
    mix_ratio,
    validate_block,
)


class ValidateBlockTest(unittest.TestCase):
    # 許可された種別と正の整数幅のブロックは、そのまま受け付けられる
    def test_accepts_allowed_block(self):
        self.assertEqual(
            validate_block({"kind": "attention", "width": 64}),
            {"kind": "attention", "width": 64},
        )

    # 許可リストの全種別が有効であることを確かめる
    def test_accepts_every_allowed_kind(self):
        for kind in ALLOWED_KINDS:
            self.assertEqual(validate_block({"kind": kind, "width": 1})["kind"], kind)

    # 許可されていない種別は ValueError になる
    def test_rejects_unknown_kind(self):
        with self.assertRaises(ValueError):
            validate_block({"kind": "transformer", "width": 8})

    # 幅が0の場合は拒否する
    def test_rejects_zero_width(self):
        with self.assertRaises(ValueError):
            validate_block({"kind": "mlp", "width": 0})

    # 幅が負の場合は拒否する
    def test_rejects_negative_width(self):
        with self.assertRaises(ValueError):
            validate_block({"kind": "mlp", "width": -4})

    # bool は int の部分型だが、幅としては拒否する
    def test_rejects_bool_width(self):
        with self.assertRaises(ValueError):
            validate_block({"kind": "conv", "width": True})

    # 幅が文字列の場合は拒否する
    def test_rejects_string_width(self):
        with self.assertRaises(ValueError):
            validate_block({"kind": "conv", "width": "8"})

    # 辞書でない入力は拒否する
    def test_rejects_non_dict(self):
        with self.assertRaises(ValueError):
            validate_block(["ssm", 8])


class CountSpaceTest(unittest.TestCase):
    # 種別2・幅2・深さ1は 4 通り
    def test_single_block(self):
        self.assertEqual(count_space(["attention", "ssm"], 1, [16, 32]), 4)

    # 種別と幅の組の数を深さ分だけ累乗する（順序を区別）
    def test_power_of_depth(self):
        self.assertEqual(count_space(["attention", "ssm"], 3, [16, 32]), 64)

    # 種別5・幅1・深さ2は 25 通り
    def test_all_kinds_single_width(self):
        self.assertEqual(count_space(list(ALLOWED_KINDS), 2, [8]), 25)

    # 空の種別リストは拒否する
    def test_rejects_empty_kinds(self):
        with self.assertRaises(ValueError):
            count_space([], 2, [8])

    # 空の幅リストは拒否する
    def test_rejects_empty_widths(self):
        with self.assertRaises(ValueError):
            count_space(["mlp"], 2, [])

    # 深さ0は拒否する
    def test_rejects_zero_depth(self):
        with self.assertRaises(ValueError):
            count_space(["mlp"], 0, [8])


class EnumerateArchitecturesTest(unittest.TestCase):
    # 種別を外側のループにして、辞書順に先頭から列挙する
    def test_lexicographic_order(self):
        result = enumerate_architectures(["attention", "ssm"], 1, [8, 16], 10)
        self.assertEqual(
            result,
            [
                [{"kind": "attention", "width": 8}],
                [{"kind": "attention", "width": 16}],
                [{"kind": "ssm", "width": 8}],
                [{"kind": "ssm", "width": 16}],
            ],
        )

    # limit を超えて列挙しない
    def test_respects_limit(self):
        result = enumerate_architectures(["mlp", "conv"], 2, [4], 3)
        self.assertEqual(len(result), 3)

    # 総数より大きい limit では総数だけ返す
    def test_limit_larger_than_space(self):
        result = enumerate_architectures(["mlp"], 2, [4], 100)
        self.assertEqual(len(result), 1)

    # 深さ2の列挙は各アーキテクチャの長さが2になる
    def test_depth_is_respected(self):
        result = enumerate_architectures(["mlp", "ssm"], 2, [4, 8], 5)
        for architecture in result:
            self.assertEqual(len(architecture), 2)

    # 列挙結果の件数は count_space と一致する（小さな空間）
    def test_matches_count_when_unbounded(self):
        kinds, depth, widths = ["attention", "recurrent"], 2, [8, 16]
        result = enumerate_architectures(kinds, depth, widths, 1000)
        self.assertEqual(len(result), count_space(kinds, depth, widths))

    # 列挙された全ブロックは validate_block を通る
    def test_all_blocks_are_valid(self):
        for architecture in enumerate_architectures(list(ALLOWED_KINDS), 2, [1, 2], 50):
            for block in architecture:
                validate_block(block)

    # 許可されていない種別の列挙は拒否する
    def test_rejects_unknown_kind(self):
        with self.assertRaises(ValueError):
            enumerate_architectures(["unknown"], 1, [8], 5)

    # limit が0の場合は拒否する
    def test_rejects_zero_limit(self):
        with self.assertRaises(ValueError):
            enumerate_architectures(["mlp"], 1, [8], 0)


class MixRatioTest(unittest.TestCase):
    # 種別ごとのブロック数を数える
    def test_counts_per_kind(self):
        architecture = [
            {"kind": "attention", "width": 8},
            {"kind": "ssm", "width": 8},
            {"kind": "attention", "width": 16},
        ]
        self.assertEqual(mix_ratio(architecture), {"attention": 2, "ssm": 1})

    # 1ブロックだけの構造は件数1の辞書になる
    def test_single_block(self):
        self.assertEqual(mix_ratio([{"kind": "conv", "width": 4}]), {"conv": 1})

    # 空のアーキテクチャは拒否する
    def test_rejects_empty(self):
        with self.assertRaises(ValueError):
            mix_ratio([])

    # 不正なブロックが混ざっていれば拒否する
    def test_rejects_invalid_block(self):
        with self.assertRaises(ValueError):
            mix_ratio([{"kind": "mlp", "width": 8}, {"kind": "bad", "width": 8}])


if __name__ == "__main__":
    unittest.main()
