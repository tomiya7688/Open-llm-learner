"""wire_eval_split.run の単体試験です。正常系・同じ seed の再現性・必須キー欠落・dict 以外の入力を確かめます。"""

import unittest

import wire_eval_split


class TestWireEvalSplitRun(unittest.TestCase):
    """配信 op wire_eval_split.run の振る舞いを確かめる試験です。"""

    # 試験で共通に使う行の列です。
    LINES = [f"row-{i}" for i in range(10)]

    def test_normal_split_returns_train_and_eval(self):
        # 正常系: 10 行を ratio 0.3 で分けると、評価側 3 件・学習側 7 件になる
        result = wire_eval_split.run({"lines": self.LINES, "ratio": 0.3, "seed": 1})

        self.assertEqual(set(result.keys()), {"train", "eval"})
        self.assertEqual(len(result["eval"]), 3)
        self.assertEqual(len(result["train"]), 7)
        # 両側を合わせると元の行と一致する（重複・欠落なし）
        self.assertEqual(sorted(result["train"] + result["eval"]), sorted(self.LINES))

    def test_same_seed_gives_same_result(self):
        # 同じ入力と同じ seed なら、結果も同じになる
        params = {"lines": self.LINES, "ratio": 0.4, "seed": 42}
        first = wire_eval_split.run(dict(params))
        second = wire_eval_split.run(dict(params))

        self.assertEqual(first, second)

    def test_missing_required_key_raises_value_error(self):
        # 必須キーが欠けると ValueError になり、不足したキー名が含まれる
        for key in ("lines", "ratio", "seed"):
            params = {"lines": self.LINES, "ratio": 0.3, "seed": 1}
            del params[key]
            with self.subTest(missing=key):
                with self.assertRaises(ValueError) as ctx:
                    wire_eval_split.run(params)
                self.assertIn(key, str(ctx.exception))

    def test_non_dict_params_raises_type_error(self):
        # dict 以外の入力は TypeError になる
        for bad in (None, [], "lines", 3):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    wire_eval_split.run(bad)

    def test_op_name_is_fixed(self):
        # 配信 op の名前は仕様どおり固定である
        self.assertEqual(wire_eval_split.OP_NAME, "utility_eval_split_op")


if __name__ == "__main__":
    unittest.main()
