"""logic_gate_net の単体試験。標準ライブラリの unittest のみを使う。"""

import itertools
import unittest

from logic_gate_net import GATES, LogicGateNet, fit_by_search, truth_table_accuracy


def _single_gate_net(name, n_inputs=2, seed=0):
    # 1 層 1 ゲートの網を作って build する補助関数
    net = LogicGateNet(n_inputs, [[name]])
    net.build(seed)
    return net


class GateTruthTableTest(unittest.TestCase):
    # 各ゲートの真理値表を 2 入力すべての組で確かめる

    def _check(self, name, expected):
        # expected は (a, b) の順に並べた期待値のリスト
        for (a, b), want in zip(itertools.product([0, 1], repeat=2), expected):
            with self.subTest(gate=name, a=a, b=b):
                self.assertEqual(GATES[name](a, b), want)

    def test_and(self):
        self._check("AND", [0, 0, 0, 1])

    def test_or(self):
        self._check("OR", [0, 1, 1, 1])

    def test_xor(self):
        self._check("XOR", [0, 1, 1, 0])

    def test_nand(self):
        self._check("NAND", [1, 1, 1, 0])

    def test_nor(self):
        self._check("NOR", [1, 0, 0, 0])

    def test_a_passes_first_input(self):
        self._check("A", [0, 0, 1, 1])

    def test_gate_set_has_six_gates(self):
        self.assertEqual(set(GATES), {"AND", "OR", "XOR", "NAND", "NOR", "A"})


class BuildAndForwardTest(unittest.TestCase):
    # 配線の決定性と順伝播の出力形を確かめる

    def test_same_seed_gives_same_wiring(self):
        # 同じ seed で build した 2 つの網は、同じ入力に同じ出力を返す
        layers = [["AND", "XOR", "OR"], ["NAND", "NOR"]]
        net_a = LogicGateNet(4, layers)
        net_b = LogicGateNet(4, layers)
        net_a.build(seed=7)
        net_b.build(seed=7)
        bits = [1, 0, 1, 1]
        self.assertEqual(net_a.forward(bits), net_b.forward(bits))
        self.assertEqual(net_a._wiring, net_b._wiring)

    def test_forward_output_length_matches_last_layer(self):
        net = LogicGateNet(3, [["AND", "OR", "XOR", "NAND"], ["NOR", "A"]])
        net.build(seed=1)
        out = net.forward([0, 1, 1])
        self.assertEqual(len(out), 2)
        self.assertTrue(all(v in (0, 1) for v in out))

    def test_forward_on_single_gate_net(self):
        # 1 入力 1 ゲート（A）の網は入力ビットをそのまま返す
        net = _single_gate_net("A", n_inputs=1)
        self.assertEqual(net.forward([0]), [0])
        self.assertEqual(net.forward([1]), [1])


class ErrorPathTest(unittest.TestCase):
    # 不正な入力と未 build の呼び出しで正しく例外が出ることを確かめる

    def test_forward_rejects_bool_input(self):
        net = _single_gate_net("A", n_inputs=1)
        with self.assertRaises(ValueError):
            net.forward([True])

    def test_forward_rejects_wrong_length(self):
        net = _single_gate_net("AND", n_inputs=2)
        with self.assertRaises(ValueError):
            net.forward([1])
        with self.assertRaises(ValueError):
            net.forward([1, 0, 1])

    def test_forward_rejects_non_binary_int(self):
        net = _single_gate_net("OR", n_inputs=2)
        with self.assertRaises(ValueError):
            net.forward([1, 2])

    def test_build_rejects_unknown_gate(self):
        net = LogicGateNet(2, [["AND", "MUX"]])
        with self.assertRaises(ValueError):
            net.build(seed=0)

    def test_build_rejects_empty_layer(self):
        net = LogicGateNet(2, [["AND"], []])
        with self.assertRaises(ValueError):
            net.build(seed=0)

    def test_build_rejects_empty_layers(self):
        net = LogicGateNet(2, [])
        with self.assertRaises(ValueError):
            net.build(seed=0)

    def test_build_rejects_zero_inputs(self):
        net = LogicGateNet(0, [["AND"]])
        with self.assertRaises(ValueError):
            net.build(seed=0)

    def test_forward_before_build_raises_runtime_error(self):
        net = LogicGateNet(2, [["AND"]])
        with self.assertRaises(RuntimeError):
            net.forward([1, 1])


class CountGatesTest(unittest.TestCase):

    def test_count_gates_sums_all_layers(self):
        net = LogicGateNet(4, [["AND", "OR", "XOR"], ["NAND"], ["NOR", "A"]])
        self.assertEqual(net.count_gates(), 6)

    def test_count_gates_single_gate(self):
        self.assertEqual(LogicGateNet(1, [["A"]]).count_gates(), 1)


class FitBySearchTest(unittest.TestCase):

    def test_fit_picks_seed_with_full_accuracy(self):
        # 目標を bits[0] そのものにすれば、入力 0 を通す「A」ゲートで必ず 1.0 になる
        samples = [([0, 0], 0), ([1, 0], 1), ([0, 1], 0), ([1, 1], 1)]

        def factory(seed):
            net = LogicGateNet(2, [["A"]])
            net.build(seed)
            return net

        result = fit_by_search(samples, factory, seeds=[0, 1, 2])
        self.assertEqual(result["accuracy"], 1.0)
        self.assertIn(result["best_seed"], [0, 1, 2])

    def test_fit_tie_keeps_first_seed(self):
        # 全 seed の正解率が同じなら、先頭の seed が選ばれる
        samples = [([1], 1), ([0], 0)]

        def factory(seed):
            net = LogicGateNet(1, [["A"]])
            net.build(seed)
            return net

        result = fit_by_search(samples, factory, seeds=[5, 9, 3])
        self.assertEqual(result, {"best_seed": 5, "accuracy": 1.0})

    def test_fit_rejects_empty_samples(self):
        with self.assertRaises(ValueError):
            fit_by_search([], lambda seed: None, seeds=[0])

    def test_fit_rejects_empty_seeds(self):
        samples = [([1], 1)]
        with self.assertRaises(ValueError):
            fit_by_search(samples, lambda seed: None, seeds=[])


class TruthTableAccuracyTest(unittest.TestCase):

    def test_accuracy_fraction(self):
        # 「A」ゲートは入力 0 を返すので、2 件中 1 件だけ正解する
        net = _single_gate_net("A", n_inputs=1)
        samples = [([1], 1), ([0], 1)]
        self.assertEqual(truth_table_accuracy(net, samples), 0.5)

    def test_accuracy_rejects_empty_samples(self):
        net = _single_gate_net("A", n_inputs=1)
        with self.assertRaises(ValueError):
            truth_table_accuracy(net, [])


if __name__ == "__main__":
    unittest.main()
