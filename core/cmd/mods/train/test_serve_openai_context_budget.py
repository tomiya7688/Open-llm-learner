# OpenAI 互換の配信口の文脈の予算（D06 の trim_context の配線）の試験。
# 標準ライブラリの unittest だけを使い、通信もしない。成果物フォルダは tokenizer.json の無い空のフォルダにして、バイト数の概算で数える。
# {"責務":{"module":"parse_chat の予算の既定（None で全部送る）と、予算を超えた古い発言が prompt から落ちることを試験する"},
#  "処理":["既定（予算 None）では全部の発言が prompt に入ることを確かめる","予算を超える古い発言が落ち、最新の発言は残ることを確かめる","予算が 1 未満の時は ValueError になることを確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダを作る"}
import os
import tempfile
import unittest

import serve_openai

NAMES_KEY = "m"


# {"責務":{"ServeOpenAIContextBudgetTest":"parse_chat の文脈の予算を試験する"},
#  "補足":"各試験は一時フォルダを作り直し、他の試験の結果に依存しない。"}
class ServeOpenAIContextBudgetTest(unittest.TestCase):

    # 一時フォルダと、その中の成果物フォルダ（名前は m）を用意する
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = os.path.join(self.tmp.name, NAMES_KEY)
        os.makedirs(self.folder)
        self.names = {NAMES_KEY: self.folder}

    # 一時フォルダを片付ける
    def tearDown(self):
        self.tmp.cleanup()

    # 発言の列を作る。古い順に並べる
    def _body(self, texts):
        return {"model": NAMES_KEY, "messages": [{"role": "user", "content": t} for t in texts]}

    # 既定の予算（None）では、古い発言も含めて全部が prompt に入ることを確かめる
    def test_default_budget_sends_everything(self):
        body = self._body(["aaaa", "bbbb", "cccc"])
        prompt = serve_openai.parse_chat(body, self.names)[2]
        self.assertEqual(prompt, "aaaa\nbbbb\ncccc")

    # 予算を超える古い発言が落ち、最新の発言は残ることを確かめる（バイト数の概算で 4 バイトずつ数える）
    def test_old_messages_dropped_when_over_budget(self):
        body = self._body(["aaaa", "bbbb", "cccc"])
        prompt = serve_openai.parse_chat(body, self.names, budget_tokens=8)[2]
        self.assertEqual(prompt, "bbbb\ncccc")
        self.assertNotIn("aaaa", prompt)

    # 最新の 1 件は予算を超えても残ることを確かめる
    def test_latest_message_kept_even_if_over_budget(self):
        body = self._body(["aaaa", "bbbbbbbbbbbb"])
        prompt = serve_openai.parse_chat(body, self.names, budget_tokens=4)[2]
        self.assertEqual(prompt, "bbbbbbbbbbbb")

    # 予算が 1 未満の時は ValueError になることを確かめる
    def test_invalid_budget_raises(self):
        body = self._body(["aaaa"])
        with self.assertRaises(ValueError):
            serve_openai.parse_chat(body, self.names, budget_tokens=0)


if __name__ == "__main__":
    unittest.main()
