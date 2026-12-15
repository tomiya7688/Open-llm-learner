# hf_live_check（U3711）の試験。URL 組み立てとエラー変換はモックでオフラインに確かめ、
# 実通信の試験は環境変数 OLL_LIVE=1 のときだけ実行する。

import io
import json
import os
import unittest
import urllib.error
from unittest import mock

import hf_live_check


# {"責務":{"_FakeResponse":"urlopen の戻り値を模す最小のレスポンス"},
#  "処理":["with 文に対応する","read で固定の本文を返す"],
#  "引数":{"body":"返す本文（bytes）"},
#  "戻り値":{},
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"}}
class _FakeResponse:
    def __init__(self, body):
        self._body = body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def read(self):
        return self._body


# {"責務":{"_http_error":"指定した状態コードの HTTPError を作る"},
#  "処理":["HTTPError を組み立てる"],
#  "引数":{"code":"HTTP の状態コード"},
#  "戻り値":"urllib.error.HTTPError",
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"}}
def _http_error(code):
    return urllib.error.HTTPError("https://huggingface.co/x", code, "msg", None, io.BytesIO(b""))


# {"責務":{"TestHfLiveCheck":"fetch_config の URL 組み立て・認証ヘッダー・エラー変換を、モックで試験する"},
#  "処理":["URL の形を確かめる","token の有無でヘッダーが変わることを確かめる","401・403・404 が日本語の ValueError になることを確かめる","JSON の戻り値を確かめる"],
#  "引数":{},"戻り値":{},
#  "副作用":{"ファイル":"なし","ネットワーク":"なし（urlopen をモックする）"}}
class TestHfLiveCheck(unittest.TestCase):

    # URL が repo と revision と config.json から組み立てられることを確かめる
    def test_build_url(self):
        self.assertEqual(
            hf_live_check._build_url("gpt2", "main"),
            "https://huggingface.co/gpt2/resolve/main/config.json",
        )

    # token を渡さないとき Authorization ヘッダーを付けないことを確かめる
    def test_no_auth_header_without_token(self):
        with mock.patch("urllib.request.urlopen", return_value=_FakeResponse(b"{}")) as m:
            hf_live_check.fetch_config("gpt2")
        req = m.call_args[0][0]
        self.assertIsNone(req.get_header("Authorization"))
        self.assertEqual(req.full_url, "https://huggingface.co/gpt2/resolve/main/config.json")

    # token を渡したとき Bearer の Authorization ヘッダーを付けることを確かめる
    def test_auth_header_with_token(self):
        with mock.patch("urllib.request.urlopen", return_value=_FakeResponse(b"{}")) as m:
            hf_live_check.fetch_config("gpt2", token="hf_dummy")
        req = m.call_args[0][0]
        self.assertEqual(req.get_header("Authorization"), "Bearer hf_dummy")

    # revision と timeout が URL と通信に反映されることを確かめる
    def test_revision_and_timeout_passed(self):
        with mock.patch("urllib.request.urlopen", return_value=_FakeResponse(b"{}")) as m:
            hf_live_check.fetch_config("org/model", revision="abc123", timeout=5)
        req = m.call_args[0][0]
        self.assertEqual(req.full_url, "https://huggingface.co/org/model/resolve/abc123/config.json")
        self.assertEqual(m.call_args[1]["timeout"], 5)

    # 正常な JSON 本文が dict として返ることを確かめる
    def test_returns_parsed_json(self):
        body = json.dumps({"model_type": "gpt2"}).encode("utf-8")
        with mock.patch("urllib.request.urlopen", return_value=_FakeResponse(body)):
            cfg = hf_live_check.fetch_config("gpt2")
        self.assertEqual(cfg, {"model_type": "gpt2"})

    # 401・403・404 がそれぞれ日本語の ValueError になることを確かめる
    def test_http_errors_mapped_to_value_error(self):
        for code in (401, 403, 404):
            with self.subTest(code=code):
                with mock.patch("urllib.request.urlopen", side_effect=_http_error(code)):
                    with self.assertRaises(ValueError) as cm:
                        hf_live_check.fetch_config("gpt2")
                msg = str(cm.exception)
                self.assertIn(str(code), msg)
                self.assertIn("gpt2", msg)
                # 日本語の文であることを、かな・漢字の存在で確かめる
                self.assertTrue(any("぀" <= ch <= "鿿" for ch in msg))

    # 401 と 403 は認証、404 は見つからない旨の文になることを確かめる
    def test_error_message_wording(self):
        with mock.patch("urllib.request.urlopen", side_effect=_http_error(401)):
            with self.assertRaises(ValueError) as cm:
                hf_live_check.fetch_config("gpt2")
        self.assertIn("アクセス", str(cm.exception))
        with mock.patch("urllib.request.urlopen", side_effect=_http_error(404)):
            with self.assertRaises(ValueError) as cm:
                hf_live_check.fetch_config("gpt2")
        self.assertIn("見つかりません", str(cm.exception))

    # 接続失敗は ValueError に変換されることを確かめる
    def test_url_error_mapped(self):
        with mock.patch("urllib.request.urlopen", side_effect=urllib.error.URLError("timed out")):
            with self.assertRaises(ValueError):
                hf_live_check.fetch_config("gpt2")

    # JSON でない本文は ValueError になることを確かめる
    def test_invalid_json_mapped(self):
        with mock.patch("urllib.request.urlopen", return_value=_FakeResponse(b"<html>")):
            with self.assertRaises(ValueError):
                hf_live_check.fetch_config("gpt2")


# {"責務":{"TestHfLiveCheckRedact":"エラーの文にトークンの値が出ないことを、HTTP・通信・JSON の三つの失敗で確かめる"},
#  "処理":["トークンを送って失敗させ、ValueError の文に値が無いか確かめる","伏せ字の *** が入ることを確かめる"],
#  "引数":{},"戻り値":{},
#  "副作用":{"ファイル":"なし","ネットワーク":"なし（urlopen をモックする）"}}
class TestHfLiveCheckRedact(unittest.TestCase):
    _SECRET = "hf_SECRETVALUE_987654"

    # 認証の失敗（401）の文にトークンが出ないことを確かめる
    def test_http_error_message_has_no_token(self):
        with mock.patch("urllib.request.urlopen", side_effect=_http_error(401)):
            with self.assertRaises(ValueError) as cm:
                hf_live_check.fetch_config("gpt2", token=self._SECRET)
        self.assertNotIn(self._SECRET, str(cm.exception))

    # 通信の失敗の文に、理由の中のトークンも出ないことを確かめる
    def test_url_error_message_has_no_token(self):
        err = urllib.error.URLError(f"reset by peer {self._SECRET}")
        with mock.patch("urllib.request.urlopen", side_effect=err):
            with self.assertRaises(ValueError) as cm:
                hf_live_check.fetch_config("gpt2", token=self._SECRET)
        self.assertNotIn(self._SECRET, str(cm.exception))
        self.assertIn("***", str(cm.exception))

    # JSON として読めない時の文にもトークンが出ないことを確かめる
    def test_json_error_message_has_no_token(self):
        with mock.patch("urllib.request.urlopen", return_value=_FakeResponse(b"not json")):
            with self.assertRaises(ValueError) as cm:
                hf_live_check.fetch_config("gpt2", token=self._SECRET)
        self.assertNotIn(self._SECRET, str(cm.exception))


# {"責務":{"TestHfLiveCheckLive":"実際の Hugging Face から gpt2 の config.json を取得する試験"},
#  "処理":["環境変数 OLL_LIVE が 1 のときだけ実行する","model_type が含まれることを確かめる"],
#  "引数":{},"戻り値":{},
#  "副作用":{"ファイル":"なし","ネットワーク":"HTTPS で公開の config.json を 1 回取得する（OLL_LIVE=1 のときのみ）"}}
@unittest.skipUnless(os.environ.get("OLL_LIVE") == "1", "OLL_LIVE=1 のときだけ実通信の試験を行う")
class TestHfLiveCheckLive(unittest.TestCase):

    # 公開の gpt2 の config.json に model_type があることを確かめる
    def test_live_gpt2_has_model_type(self):
        cfg = hf_live_check.fetch_config("gpt2")
        self.assertIn("model_type", cfg)


if __name__ == "__main__":
    unittest.main()
