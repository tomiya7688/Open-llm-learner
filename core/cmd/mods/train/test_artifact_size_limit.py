# 成果物の大きさの上限の境界試験（U673）。上限ちょうどは読め、1 バイト超は ValueError になることを確かめる。
# {"責務":{"module":"既定の上限（64 MiB）と、上限ちょうど・1 バイト超の境界を確かめ、embed と bm25 の読込みも同じ境界を使うことを確かめる"},
#  "処理":["既定の上限が 64 MiB であることを確かめる","上限を一時的に小さくし、ちょうどの大きさは読めることを確かめる","上限より 1 バイト大きければ ValueError になることを確かめる","実際の embed.json と bm25.json で、同じ境界が効くことを確かめる"],
#  "補足":"既定の 64 MiB の実ファイルは作らず、上限の値を一時的に変えて境界を確かめる（試験を速くするため）"}
import os
import tempfile
import unittest
from unittest import mock

import artifact_size
import bm25
import embed_search


# {"責務":{"_write_bytes":"指定した大きさの ASCII のファイルを作る"},
#  "引数":{"name":"ファイル名","size":"バイト数"},"戻り値":"ファイルのパス","副作用":"一時フォルダにファイルを書く"}
def _write_bytes(name, size):
    d = tempfile.mkdtemp()
    p = os.path.join(d, name)
    head = '{"x": "'
    tail = '"}'
    body = "a" * (size - len(head) - len(tail))
    with open(p, "w", encoding="utf-8") as f:
        f.write(head + body + tail)
    return p


class ArtifactSizeLimitTest(unittest.TestCase):
    # {"責務":{"ArtifactSizeLimitTest":"成果物の大きさの上限の境界を確かめる"}}

    def test_default_limit_is_64_mib(self):
        # 既定の上限は 64 MiB（設定値として定数になっている）
        self.assertEqual(artifact_size.MAX_ARTIFACT_BYTES, 64 * 1024 * 1024)

    def test_exact_limit_is_read(self):
        # 上限ちょうどの大きさは拒否せず読める
        p = _write_bytes("exact.json", 1000)
        with mock.patch.object(artifact_size, "MAX_ARTIFACT_BYTES", 1000):
            text = artifact_size.read_artifact_text(p)
        self.assertEqual(len(text), 1000)

    def test_one_byte_over_limit_is_refused(self):
        # 上限より 1 バイトだけ大きければ ValueError
        p = _write_bytes("over.json", 1001)
        with mock.patch.object(artifact_size, "MAX_ARTIFACT_BYTES", 1000):
            with self.assertRaises(ValueError):
                artifact_size.read_artifact_text(p)

    def test_embed_and_bm25_use_the_same_boundary(self):
        # 実際の embed.json と bm25.json の大きさを測り、その大きさちょうどは通り、1 バイト小さい上限では拒否される
        d = tempfile.mkdtemp()
        jl = os.path.join(d, "docs.jsonl")
        with open(jl, "w", encoding="utf-8") as f:
            f.write('{"id": "0", "text": "the cat sat"}\n{"id": "1", "text": "a red car"}\n')
        txt = os.path.join(d, "docs.txt")
        with open(txt, "w", encoding="utf-8") as f:
            f.write("the cat sat\na red car\n")
        emb_dir = os.path.join(d, "embed")
        bm_dir = os.path.join(d, "bm25")
        embed_search.embed_build({"dataset": jl, "out_dir": emb_dir})
        bm25.bm25_build({"dataset": txt, "out_dir": bm_dir})
        cases = [
            (embed_search.embed_search, emb_dir, "embed.json", {"query": "cat"}),
            (bm25.bm25_search, bm_dir, "bm25.json", {"query": "cat"}),
        ]
        for fn, model_dir, name, extra in cases:
            size = os.path.getsize(os.path.join(model_dir, name))
            req = dict(extra, model_dir=model_dir)
            with self.subTest(artifact=name):
                with mock.patch.object(artifact_size, "MAX_ARTIFACT_BYTES", size):
                    self.assertTrue(fn(req))
                with mock.patch.object(artifact_size, "MAX_ARTIFACT_BYTES", size - 1):
                    with self.assertRaises(ValueError):
                        fn(req)


if __name__ == "__main__":
    unittest.main()
