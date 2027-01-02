import os
import shutil
import struct
import unittest

import gguf_header
import safetensors_header

# 実際のファイルを使う試験。ファイルや実行系が無い環境では、その試験だけを飛ばす。
# {"責務":{"RealHeaderFileTest":"公式ライブラリで作った safetensors と、公開の GGUF の先頭を検査する"},
#  "補足":["safetensors は環境変数 SAFETENSORS_SAMPLE、GGUF は GGUF_SAMPLE のパスで指定する"]}
class RealHeaderFileTest(unittest.TestCase):
    # 試験の前に、safetensors の実ファイルがあるかを確かめる（無ければ飛ばす）。
    @unittest.skipUnless(os.environ.get("SAFETENSORS_SAMPLE"), "SAFETENSORS_SAMPLE が無いので飛ばします")
    def test_safetensors_real_file_header(self):
        raw = open(os.environ["SAFETENSORS_SAMPLE"], "rb").read()
        n = struct.unpack("<Q", raw[:8])[0]
        parsed = safetensors_header.parse_header(raw)
        names = [t["name"] for t in parsed["tensors"]]
        self.assertEqual(sorted(names), ["b", "w"])
        self.assertEqual(parsed["tensors"][0]["end"] - parsed["tensors"][0]["start"], 24)
        self.assertLessEqual(8 + n, len(raw))

    # 試験の前に、GGUF の実ファイルがあるかを確かめる（無ければ飛ばす）。
    @unittest.skipUnless(os.environ.get("GGUF_SAMPLE"), "GGUF_SAMPLE が無いので飛ばします")
    def test_gguf_real_file_header(self):
        head = open(os.environ["GGUF_SAMPLE"], "rb").read(24)
        result = gguf_header.check_header(head)
        self.assertTrue(result["magic_ok"])
        self.assertEqual(result["problems"], [])


if __name__ == "__main__":
    unittest.main()
