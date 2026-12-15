# gguf_chat_check（U3812）の試験。llama_cpp が import できない環境では全体をスキップする。
# 存在しないパスで ok が False になることを確かめ、環境変数 OLL_GGUF に実在する GGUF を指定したときだけ一度の生成を確かめる。

import importlib.util
import os
import unittest

import gguf_chat_check

HAS_LLAMA = importlib.util.find_spec("llama_cpp") is not None
GGUF_PATH = os.environ.get("OLL_GGUF", "")


# {"責務":{"TestGgufChatCheck":"reply_once の成功・失敗の返り値を確かめる"},
#  "処理":["存在しないパスで ok が False・error が文字列・text が None になることを確かめる","OLL_GGUF が指定された時だけ実ファイルで ok が True・text が文字列になることを確かめる"],
#  "引数":{},"戻り値":{},
#  "副作用":{"ファイル":"OLL_GGUF のファイルを読むだけで書き込まない","ネットワーク":"なし"}}
@unittest.skipUnless(HAS_LLAMA, "llama_cpp が import できないためスキップする")
class TestGgufChatCheck(unittest.TestCase):

    # 存在しないパスは ok が False で error に理由が入ることを確かめる
    def test_missing_file_returns_error(self):
        r = gguf_chat_check.reply_once("/nonexistent/none.gguf", "Once upon a time")
        self.assertFalse(r["ok"])
        self.assertIsNone(r["text"])
        self.assertIsInstance(r["error"], str)

    # OLL_GGUF が指定された時だけ、実ファイルで一度の生成が成功することを確かめる
    @unittest.skipUnless(GGUF_PATH, "OLL_GGUF が未指定のためスキップする")
    def test_real_model_generates_text(self):
        r = gguf_chat_check.reply_once(GGUF_PATH, "Once upon a time", max_tokens=8)
        self.assertTrue(r["ok"], r["error"])
        self.assertIsInstance(r["text"], str)
        self.assertGreater(len(r["text"]), 0)
        self.assertIsNone(r["error"])


if __name__ == "__main__":
    unittest.main()
