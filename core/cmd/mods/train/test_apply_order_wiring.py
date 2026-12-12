#!/usr/bin/env python3
# apply_order の順を最適化の状態の層ごとの退避へつなぐ接続（U602）の試験。偽の退避先を使い、ネットワークも GPU も使わない。
# {"責務":{"ApplyOrderWiringTest":"印が無い時は退避せず、印がある時は apply_order の順で層ごとに offload が呼ばれることを確かめる"},
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（偽の退避先はメモリ上）"}}
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
import torch  # noqa: E402
import optim_offload  # noqa: E402
import spill  # noqa: E402


# {"責務":{"FakeArea":"SpillArea の代わりにメモリ上へ書く偽の退避先（put の呼び出しを記録する）"},
#  "フィールド":{"files":"名前から bytes への辞書","puts":"put した名前の一覧（呼び出し順）"}}
class FakeArea(spill.SpillArea):
    # {"責務":{"__init__":"親の初期化を使わず、メモリ上の入れ物だけを作る"}}
    def __init__(self):
        self.files, self.puts, self.limit = {}, [], 1 << 30

    # {"責務":{"put":"名前と内容を記録する"},"引数":{"name":"退避ファイル名","data":"bytes"}}
    def put(self, name, data):
        self.puts.append(name)
        self.files[name] = data

    # {"責務":{"get":"記録した内容を返す"},"引数":{"name":"退避ファイル名"},"戻り値":{"data":"bytes"}}
    def get(self, name):
        return self.files[name]


# {"責務":{"_setup":"3 層のモデルと、1 回更新した Adam と、偽の退避先を持つ hook を作る"},"戻り値":{"tuple":"(model, opt, hook)"}}
def _setup():
    torch.manual_seed(0)
    model = torch.nn.Sequential(torch.nn.Linear(3, 4), torch.nn.Linear(4, 4), torch.nn.Linear(4, 2))
    opt = torch.optim.Adam(model.parameters(), lr=0.01)
    model(torch.randn(5, 3)).sum().backward()
    opt.step()
    return model, opt, SimpleNamespace(area=FakeArea())


class ApplyOrderWiringTest(unittest.TestCase):
    def test_flag_off_offloads_nothing(self):
        model, opt, hook = _setup()
        self.assertIsNone(optim_offload.make_offloader(False, hook, ["optimizer"], model, opt))
        self.assertEqual(hook.area.puts, [])
        self.assertEqual(len(opt.state), 6)

    def test_flag_on_without_optimizer_in_order_is_none(self):
        model, opt, hook = _setup()
        self.assertIsNone(optim_offload.make_offloader(True, hook, [], model, opt))
        self.assertIsNone(optim_offload.make_offloader(True, SimpleNamespace(area=None), ["optimizer"], model, opt))
        self.assertIsNone(optim_offload.make_offloader(True, None, ["optimizer"], model, opt))

    def test_flag_on_offloads_per_layer_in_order(self):
        model, opt, hook = _setup()
        calls = []
        off = optim_offload.make_offloader(True, hook, ["optimizer"], model, opt)
        original = off.offload
        off.offload = lambda names=None: calls.append(list(names)) or original(names=names)
        done = optim_offload.offload_by_order(off, ["optimizer"])
        self.assertEqual(calls, [["0"], ["1"], ["2"]])  # 層ごとに 1 回ずつ、層の並びの順
        self.assertEqual(done, ["0", "1", "2"])
        self.assertEqual(hook.area.puts, ["optim-0", "optim-1", "optim-2"])
        self.assertEqual(len(opt.state), 0)

    def test_non_optimizer_order_does_nothing(self):
        model, opt, hook = _setup()
        off = optim_offload.make_offloader(True, hook, ["optimizer"], model, opt)
        self.assertEqual(optim_offload.offload_by_order(off, ["data"]), [])
        self.assertEqual(hook.area.puts, [])

    def test_restore_returns_same_state(self):
        model, opt, hook = _setup()
        before = {i: {k: v.clone() for k, v in opt.state[p].items()} for i, p in enumerate(model.parameters())}
        off = optim_offload.make_offloader(True, hook, ["optimizer"], model, opt)
        optim_offload.offload_by_order(off, ["optimizer"])
        off.restore()
        for i, p in enumerate(model.parameters()):
            for k, v in before[i].items():
                self.assertTrue(torch.equal(opt.state[p][k], v))

    def test_repeated_steps_roundtrip(self):
        model, opt, hook = _setup()
        off = optim_offload.make_offloader(True, hook, ["optimizer"], model, opt)
        for _ in range(3):  # 学習の反復と同じ: 戻す、更新する、退避する
            off.restore()
            opt.zero_grad()
            model(torch.randn(5, 3)).sum().backward()
            opt.step()
            optim_offload.offload_by_order(off, ["optimizer"])
            self.assertEqual(len(opt.state), 0)
        off.restore()
        self.assertEqual(opt.state[next(model.parameters())]["step"].item(), 4)


if __name__ == "__main__":
    unittest.main()
