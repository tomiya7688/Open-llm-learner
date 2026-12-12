#!/usr/bin/env python3
# SSM.forward の状態の装置・dtype（U681）の試験。GPU が無い環境のため CPU の範囲で、状態が入力と同じ device・dtype で作られることを確かめる。
# {"責務":{"SsmDeviceTest":"SSM.forward が状態 h を埋め込み（入力）と同じ device・dtype で作ることを確かめる"},
#  "処理":["モデルの dtype を変えて forward を通し、状態の dtype を記録する","出力が入力と同じ dtype になることを見る"],
#  "補足":"GPU（cuda）での確認はこの環境では出来ない。device は同じ属性から作るので、CPU で dtype が一致すれば同じ経路を通る。",
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path
from unittest import mock

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ssm  # noqa: E402


class SsmDeviceTest(unittest.TestCase):
    # {"責務":{"SsmDeviceTest":"状態の device・dtype の試験"},"引数":[],"戻り値":[]}

    def _states(self, dtype):
        # {"責務":{"_states":"指定の dtype のモデルで forward を通し、作られた状態（torch.zeros の結果）と出力を返す"},"引数":{"dtype":"モデルの dtype"},"戻り値":"(状態の一覧, 出力)"}
        model = ssm.SSM(7, 8).to(dtype)
        made = []
        real_zeros = torch.zeros

        def spy(*a, **kw):
            t = real_zeros(*a, **kw)
            made.append(t)
            return t

        with mock.patch.object(ssm.torch, "zeros", side_effect=spy):
            out = model(torch.tensor([[1, 2, 3], [4, 5, 6]]))
        return made, out

    def test_state_matches_input_dtype(self):
        for dtype in (torch.float32, torch.float64, torch.bfloat16):
            with self.subTest(dtype=dtype):
                made, out = self._states(dtype)
                self.assertEqual(len(made), 1)
                self.assertEqual(made[0].dtype, dtype)
                self.assertEqual(made[0].device.type, "cpu")
                self.assertEqual(out.dtype, dtype)
                self.assertEqual(tuple(out.shape), (2, 3, 7))

    def test_state_uses_embedding_device(self):
        model = ssm.SSM(7, 8)
        made = []
        real_zeros = torch.zeros

        def spy(*a, **kw):
            made.append(kw)
            return real_zeros(*a, **kw)

        with mock.patch.object(ssm.torch, "zeros", side_effect=spy):
            model(torch.tensor([[1, 2]]))
        self.assertEqual(made[0]["device"], model.embed.weight.device)
        self.assertEqual(made[0]["dtype"], model.embed.weight.dtype)


if __name__ == "__main__":
    unittest.main()
