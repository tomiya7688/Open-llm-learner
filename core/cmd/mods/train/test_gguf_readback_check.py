# gguf_readback_check（U3712）の試験。llama_cpp が import できない環境では全体をスキップする。
# 壊れたファイルで error が返ることを確かめ、環境変数 OLL_GGUF に実在する GGUF を指定したときだけ ok を確かめる。

import importlib.util
import os
import tempfile
import unittest

import gguf_readback_check

HAS_LLAMA = importlib.util.find_spec("llama_cpp") is not None


# {"責務":{"TestGgufReadback":"readback の成功・失敗の返り値を確かめる"},
#  "処理":["存在しないパスと壊れたファイルで ok が False・error が文字列になることを確かめる","OLL_GGUF が指定された時だけ実ファイルで ok が True になることを確かめる"],
#  "引数":{},"戻り値":{},
#  "副作用":{"ファイル":"一時ディレクトリに壊れたファイルを作り、終了時に消す","ネットワーク":"なし"}}
@unittest.skipUnless(HAS_LLAMA, "llama_cpp が import できないためスキップする")
class TestGgufReadback(unittest.TestCase):

    # 存在しないパスは ok が False で error に理由が入ることを確かめる
    def test_missing_file_returns_error(self):
        r = gguf_readback_check.readback("/nonexistent/none.gguf")
        self.assertFalse(r["ok"])
        self.assertIsInstance(r["error"], str)

    # GGUF でない壊れたファイルは ok が False になることを確かめる
    def test_broken_file_returns_error(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "broken.gguf")
            with open(p, "wb") as f:
                f.write(b"not a gguf file")
            r = gguf_readback_check.readback(p)
        self.assertFalse(r["ok"])
        self.assertIsInstance(r["error"], str)

    # 実在する GGUF を指定したときは ok が True で error が None になることを確かめる
    @unittest.skipUnless(os.environ.get("OLL_GGUF"), "OLL_GGUF に GGUF のパスを指定したときだけ実行する")
    def test_real_gguf_ok(self):
        r = gguf_readback_check.readback(os.environ["OLL_GGUF"])
        self.assertEqual(r, {"ok": True, "error": None})


if __name__ == "__main__":
    unittest.main()
