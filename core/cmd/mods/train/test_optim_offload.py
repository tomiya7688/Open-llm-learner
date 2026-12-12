#!/usr/bin/env python3
# 最適化の状態の層ごとの退避（U584）の試験。一時フォルダだけに書き、試験後に消す。
# {"責務":{"OptimOffloadTest":"層ごとの退避と読み戻しで値が一致し、失敗時は元が残り、空の状態と不正な入力が扱われることを確かめる"},
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書き、tearDown で消す"}}
import copy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import torch  # noqa: E402
import optim_offload  # noqa: E402
import spill  # noqa: E402


# {"責務":{"_make":"小さなモデルと、1 回更新した Adam を作る"},"戻り値":{"tuple":"(model, optimizer)"}}
def _make():
    torch.manual_seed(0)
    model = torch.nn.Sequential(torch.nn.Linear(3, 4), torch.nn.Linear(4, 2))
    opt = torch.optim.Adam(model.parameters(), lr=0.01)
    model(torch.randn(5, 3)).sum().backward()
    opt.step()
    return model, opt


# {"責務":{"_snap":"最適化器の状態を比較用に複製する"},"戻り値":{"dict":"引数の位置から状態への辞書"}}
def _snap(model, opt):
    return {i: copy.deepcopy(opt.state[p]) for i, p in enumerate(model.parameters()) if p in opt.state}


class OptimOffloadTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.area = spill.SpillArea(self.tmp.name, 1 << 20, run_id="t")
        self.model, self.opt = _make()
        self.layers = optim_offload.layers_from_model(self.model)
        self.off = optim_offload.OptimOffloader(self.opt, self.area, self.layers)

    def tearDown(self):
        self.area.cleanup()
        self.tmp.cleanup()

    def test_roundtrip_matches(self):
        # {"責務":{"test_roundtrip_matches":"層ごとに退避して外し、読み戻すと退避前と一致する"}}
        before = _snap(self.model, self.opt)
        self.assertEqual(self.off.offload(), ["0", "1"])
        self.assertEqual(len(self.opt.state), 0)  # メモリから外れている
        self.assertEqual(sorted(self.area.sizes), ["optim-0", "optim-1"])
        self.assertEqual(self.off.restore(), ["0", "1"])
        after = _snap(self.model, self.opt)
        self.assertEqual(before.keys(), after.keys())
        for i in before:
            self.assertEqual(before[i].keys(), after[i].keys())
            for k in before[i]:
                self.assertTrue(torch.equal(torch.as_tensor(before[i][k]), torch.as_tensor(after[i][k])), (i, k))

    def test_training_continues_identically(self):
        # {"責務":{"test_training_continues_identically":"退避・読み戻し後の次の更新が、退避しない場合と同じ重みになる"}}
        m2, o2 = _make()
        x = torch.ones(5, 3)
        self.off.offload()
        self.off.restore()
        for m, o in ((self.model, self.opt), (m2, o2)):
            o.zero_grad()
            m(x).sum().backward()
            o.step()
        for a, b in zip(self.model.parameters(), m2.parameters()):
            self.assertTrue(torch.equal(a, b))

    def test_write_failure_keeps_state(self):
        # {"責務":{"test_write_failure_keeps_state":"2 層目の書き込みが失敗しても、メモリの状態は全層とも残る"}}
        before = _snap(self.model, self.opt)
        real, calls = self.area.put, []

        def flaky(name, data):
            calls.append(name)
            if len(calls) == 2:
                raise spill.SpillError("書き込み失敗（試験）")
            return real(name, data)

        with mock.patch.object(self.area, "put", side_effect=flaky):
            with self.assertRaises(optim_offload.OptimOffloadError):
                self.off.offload()
        self.assertEqual(self.off.offloaded, [])
        after = _snap(self.model, self.opt)
        self.assertEqual(before.keys(), after.keys())
        for i in before:
            self.assertTrue(torch.equal(before[i]["exp_avg"], after[i]["exp_avg"]))
        self.assertEqual(len(self.opt.state), 4)

    def test_limit_exceeded_keeps_state(self):
        # {"責務":{"test_limit_exceeded_keeps_state":"上限超過で退避できない時も元が残る"}}
        small = spill.SpillArea(self.tmp.name, 10, run_id="small")
        off = optim_offload.OptimOffloader(self.opt, small, self.layers)
        with self.assertRaises(optim_offload.OptimOffloadError):
            off.offload()
        self.assertEqual(len(self.opt.state), 4)
        small.cleanup()

    def test_restore_failure_keeps_everything(self):
        # {"責務":{"test_restore_failure_keeps_everything":"読み戻しが失敗したら状態を変えず、退避の記録も残す"}}
        self.off.offload()
        (Path(self.area.root) / "optim-1").write_bytes(b"broken")
        with self.assertRaises(optim_offload.OptimOffloadError):
            self.off.restore()
        self.assertEqual(len(self.opt.state), 0)
        self.assertEqual(self.off.offloaded, ["0", "1"])

    def test_empty_state(self):
        # {"責務":{"test_empty_state":"状態が空なら何も退避せず、読み戻しも空を返す"}}
        model = torch.nn.Linear(2, 2)
        opt = torch.optim.Adam(model.parameters())
        off = optim_offload.OptimOffloader(opt, self.area, optim_offload.layers_from_model(model))
        self.assertEqual(off.offload(), [])
        self.assertEqual(off.restore(), [])
        self.assertEqual(self.area.sizes, {})

    def test_double_offload_and_restore_noop(self):
        # {"責務":{"test_double_offload_and_restore_noop":"退避済みの層は再退避しない。退避が無い時の読み戻しは空"}}
        self.assertEqual(self.off.restore(), [])
        self.off.offload()
        self.assertEqual(self.off.offload(), [])
        self.assertEqual(len(self.off.restore()), 2)

    def test_invalid_inputs_rejected(self):
        # {"責務":{"test_invalid_inputs_rejected":"不正な入力を拒否する"}}
        E = optim_offload.OptimOffloadError
        p = self.layers["0"]
        other = torch.nn.Parameter(torch.zeros(1))
        for args in ((object(), self.area, self.layers), (self.opt, object(), self.layers), (self.opt, self.area, {}),
                     (self.opt, self.area, {"": p}), (self.opt, self.area, {1: p}), (self.opt, self.area, {"a": other}),
                     (self.opt, self.area, {"a": p, "b": p}), (self.opt, self.area, {"a": "x"}),
                     (self.opt, self.area, {"a/b": p, "a_b": self.layers["1"]})):
            with self.assertRaises(E, msg=str(args[2:])):
                optim_offload.OptimOffloader(*args)


if __name__ == "__main__":
    unittest.main()
