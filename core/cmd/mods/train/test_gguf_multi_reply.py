# 実 GGUF で reply_once を続けて三回呼ぶ試験（gguf_chat_check・V4116）。
# 環境変数 OLL_GGUF に実在する GGUF のパスが無い時、または llama_cpp が無い時は skip として記録する。
import importlib.util
import os
import unittest

import gguf_chat_check

HAS_LLAMA = importlib.util.find_spec("llama_cpp") is not None
GGUF_PATH = os.environ.get("OLL_GGUF", "")
HAS_GGUF = GGUF_PATH != "" and os.path.isfile(GGUF_PATH)


# {"責務":{"TestGgufMultiReply":"実 GGUF で reply_once を三回続けて呼び、どれも例外なく空でない応答になることを確かめる"},
#  "処理":["OLL_GGUF が実在しない時と llama_cpp が無い時は skip する","三回続けて reply_once を呼ぶ","三回とも ok が True・text が空でない str・error が None か確かめる"],
#  "引数":{},"戻り値":{},
#  "副作用":{"ファイル":"OLL_GGUF のファイルを読むだけで書き込まない","ネットワーク":"なし"}}
@unittest.skipUnless(HAS_LLAMA, "llama_cpp が import できないためスキップする")
@unittest.skipUnless(HAS_GGUF, "OLL_GGUF に実在する GGUF が指定されていないためスキップする")
class TestGgufMultiReply(unittest.TestCase):
    # {"責務":{"test_three_replies_in_a_row":"同じ GGUF で三回続けて応答を作り、毎回空でない文字列が返ることを確かめる"},
    #  "処理":["三回の反復で reply_once を呼ぶ","各回の結果の ok・text・error を確かめる"],"引数":{},"戻り値":[]}
    def test_three_replies_in_a_row(self):
        for attempt in range(3):
            with self.subTest(attempt=attempt):
                result = gguf_chat_check.reply_once(GGUF_PATH, "こんにちは", max_tokens=8)
                self.assertIsNone(result["error"])
                self.assertTrue(result["ok"])
                self.assertIsInstance(result["text"], str)
                self.assertNotEqual(result["text"], "")


if __name__ == "__main__":
    unittest.main()
