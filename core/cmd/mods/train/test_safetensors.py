#!/usr/bin/env python3
# 書き出した safetensors を、学習MODとは別に読んで検査する試験（U62）。
# {"責務":{"SafetensorsReadTest":"書き出した重みを、独立した読み取りで検査する（長さ・境界・範囲・値）"},
#  "処理":["write_safetensors で小さな重みを書き、ヘッダーと本体を別の読み取りで解いて照らす"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけを書く"}}
import json
import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import torch  # noqa: E402
import trainer  # noqa: E402


def read_safetensors(path):
    # {"責務":{"read_safetensors":"safetensors を独立に解き、ヘッダーと各テンソルの値を返す"},
    #  "処理":["先頭8バイトの長さを読み、JSON のヘッダーを解く","本体の範囲で各テンソルの値を float32 として読む"],
    #  "引数":{"path":"ファイルのパス"},"戻り値":{"header":"ヘッダー（辞書）","values":"テンソル名と値の辞書","size":"ファイルの大きさ"}}
    raw = Path(path).read_bytes()
    n = int.from_bytes(raw[:8], "little")
    header = json.loads(raw[8 : 8 + n].decode("utf-8"))
    body = raw[8 + n :]
    values = {}
    for name, info in header.items():
        if name == "__metadata__":
            continue
        lo, hi = info["data_offsets"]
        count = (hi - lo) // 4
        values[name] = list(struct.unpack("<%df" % count, body[lo:hi]))
    return {"header": header, "values": values, "size": len(raw), "header_len": n}


class SafetensorsReadTest(unittest.TestCase):
    # {"責務":{"SafetensorsReadTest":"書き出した重みの長さ・境界・型・値を独立の読み取りで確かめる"}}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダを作る"},"処理":["書き出し先のフォルダを用意する"]}
        self.dir = tempfile.mkdtemp(prefix="st-test-")

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["作ったファイルを消す"]}
        for name in os.listdir(self.dir):
            os.remove(os.path.join(self.dir, name))
        os.rmdir(self.dir)

    def write(self, state):
        # {"責務":{"write":"重みを書き、保存先のパスを返す"},"引数":{"state":"テンソルの辞書"},"戻り値":"パス（str）"}
        path = os.path.join(self.dir, "w.safetensors")
        size = trainer.write_safetensors(path, state)
        self.assertEqual(size, os.path.getsize(path))
        return path

    def test_header_is_aligned_and_sized(self):
        # {"責務":{"test_header_is_aligned_and_sized":"ヘッダーが8バイト境界に揃い、ファイルの大きさが本体の和と一致することを確かめる"}}
        path = self.write({"a": torch.zeros(2, 3), "b": torch.ones(4)})
        got = read_safetensors(path)
        self.assertEqual(got["header_len"] % 8, 0)
        body = sum(hi - lo for lo, hi in (v["data_offsets"] for k, v in got["header"].items() if k != "__metadata__"))
        self.assertEqual(got["size"], 8 + got["header_len"] + body)

    def test_offsets_are_contiguous_and_shapes_match(self):
        # {"責務":{"test_offsets_are_contiguous_and_shapes_match":"各テンソルの範囲が隙間なく並び、形の要素数と範囲の大きさが合うことを確かめる"}}
        path = self.write({"x": torch.zeros(3, 2), "y": torch.zeros(5)})
        header = read_safetensors(path)["header"]
        spans = sorted((v["data_offsets"][0], v["data_offsets"][1], v["shape"]) for k, v in header.items() if k != "__metadata__")
        pos = 0
        for lo, hi, shape in spans:
            self.assertEqual(lo, pos)
            self.assertEqual(hi - lo, 4 * _product(shape))
            pos = hi

    def test_values_round_trip_and_dtype_is_f32(self):
        # {"責務":{"test_values_round_trip_and_dtype_is_f32":"値が読み戻すと一致し、型が F32 で書かれることを確かめる"}}
        state = {"w": torch.tensor([[1.5, -2.0], [0.25, 3.0]]), "v": torch.tensor([7.0])}
        got = read_safetensors(self.write(state))
        self.assertEqual(got["header"]["w"]["dtype"], "F32")
        self.assertEqual(got["values"]["w"], [1.5, -2.0, 0.25, 3.0])
        self.assertEqual(got["values"]["v"], [7.0])


    def test_state_dict_round_trip(self):
        # {"責務":{"test_state_dict_round_trip":"実際の state_dict を書き出して読み戻し、全テンソルの値が元と一致することを確かめる（書き出しの往復）"}}
        torch.manual_seed(0)
        layer = torch.nn.Linear(3, 2)
        state = layer.state_dict()
        got = read_safetensors(self.write(state))
        for name, tensor in state.items():
            self.assertEqual(got["values"][name], tensor.reshape(-1).tolist(), name)
            self.assertEqual(got["header"][name]["shape"], list(tensor.shape), name)


def _product(shape):
    # {"責務":{"_product":"形の要素数を求める（空の形は1）"},"引数":{"shape":"形（list）"},"戻り値":"要素数（int）"}
    n = 1
    for d in shape:
        n *= d
    return n


if __name__ == "__main__":
    unittest.main()
