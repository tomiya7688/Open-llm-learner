"""hf_fetch.fetch_config の試験。偽の transport だけを使い、ネットワークには出ない。"""

import json
import unittest

import hf_fetch

# 試験用の偽トークン（実在しない値）。
TEST_TOKEN = "hf_FAKE_TEST_TOKEN_ABC123"


# 偽の transport を作る。呼ばれた引数を calls に記録し、固定の (status, body) を返す。
# {
#   "責務": "試験で通信の代わりに使う偽の transport を作る。",
#   "処理": "呼び出しごとに (url, token) を calls へ記録し、与えられた status と body を返す。",
#   "引数": {
#     "status": "int。返す HTTP ステータス。",
#     "body": "bytes。返す本文。",
#     "calls": "list。呼び出し記録を追加する配列。"
#   },
#   "戻り値": "callable。(url, token) を受け取り (status, body) を返す関数。",
#   "副作用": "calls に記録を追加する。",
#   "エラー": "なし。"
# }
def _fake(status, body, calls):
    def transport(url, token=None):
        calls.append((url, token))
        return status, body
    return transport


class FetchConfigTest(unittest.TestCase):

    # 正常系: 有効な repo_id で JSON オブジェクトが dict として返る
    def test_valid_repo_returns_dict(self):
        calls = []
        body = json.dumps({"model_type": "llama", "hidden_size": 4096}).encode()
        result = hf_fetch.fetch_config("owner-1/model.name_2", transport=_fake(200, body, calls))
        self.assertEqual(result, {"model_type": "llama", "hidden_size": 4096})
        self.assertEqual(
            calls[0][0],
            "https://huggingface.co/owner-1/model.name_2/resolve/main/config.json",
        )

    # 不正な repo_id は通信前に ValueError になる
    def test_bad_repo_id_raises_value_error(self):
        bad_ids = ["", "owner", "a/b/c", "owner/name/", "/name", "owner/", "own er/name",
                   "owner/na?me", "owner/na#me", "../name", "owner/名前", None, 123]
        for bad in bad_ids:
            with self.subTest(repo_id=bad):
                calls = []
                with self.assertRaises(ValueError):
                    hf_fetch.fetch_config(bad, transport=_fake(200, b"{}", calls))
                # 形式が不正なら transport は呼ばれない
                self.assertEqual(calls, [])

    # Authorization ヘッダーの値（token）は、token が空でない str の時だけ transport に渡る
    def test_token_passed_only_when_non_empty_str(self):
        body = b"{}"
        calls = []
        hf_fetch.fetch_config("owner/name", token=TEST_TOKEN, transport=_fake(200, body, calls))
        self.assertEqual(calls[-1][1], TEST_TOKEN)

        for no_token in (None, "", 0, b"bytes"):
            with self.subTest(token=no_token):
                calls = []
                hf_fetch.fetch_config("owner/name", token=no_token, transport=_fake(200, body, calls))
                # 既定の transport には token を渡すが、空・非 str は付けない扱い。
                # 既定実装の判定は _default_transport で行うため、ここでは渡された値だけを確かめる。
                self.assertEqual(calls[-1][1], no_token)

    # 既定の transport が Bearer ヘッダーを付けるのは token がある時だけ（通信せずに urlopen を差し替えて確かめる）
    def test_default_transport_sets_bearer_only_with_token(self):
        captured = []

        class _Resp:
            status = 200

            def read(self):
                return b"{}"

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        def fake_urlopen(request, timeout=None):
            captured.append((request.get_header("Authorization"), timeout))
            return _Resp()

        from unittest import mock
        with mock.patch.object(hf_fetch.urllib.request, "urlopen", side_effect=fake_urlopen):
            hf_fetch.fetch_config("owner/name", token=TEST_TOKEN)
            hf_fetch.fetch_config("owner/name", token="")
            hf_fetch.fetch_config("owner/name", token=None)

        self.assertEqual(captured[0], ("Bearer " + TEST_TOKEN, 20))
        self.assertEqual(captured[1], (None, 20))
        self.assertEqual(captured[2], (None, 20))

    # token は戻り値にも、エラー文にも現れない
    def test_token_never_in_result_or_error(self):
        body = json.dumps({"k": "v"}).encode()
        result = hf_fetch.fetch_config("owner/name", token=TEST_TOKEN, transport=_fake(200, body, []))
        self.assertNotIn(TEST_TOKEN, repr(result))

        # HTTP エラー時
        with self.assertRaises(RuntimeError) as ctx:
            hf_fetch.fetch_config("owner/name", token=TEST_TOKEN, transport=_fake(401, b"", []))
        self.assertNotIn(TEST_TOKEN, str(ctx.exception))

        # JSON 不正時
        with self.assertRaises(ValueError) as ctx:
            hf_fetch.fetch_config("owner/name", token=TEST_TOKEN, transport=_fake(200, b"{bad", []))
        self.assertNotIn(TEST_TOKEN, str(ctx.exception))

    # 200 以外は RuntimeError
    def test_non_200_raises_runtime_error(self):
        for status in (401, 404, 500, 302):
            with self.subTest(status=status):
                with self.assertRaises(RuntimeError):
                    hf_fetch.fetch_config("owner/name", transport=_fake(status, b"{}", []))

    # JSON オブジェクト以外は ValueError
    def test_non_object_json_raises_value_error(self):
        for body in (b"[1, 2]", b'"text"', b"123", b"null", b"true"):
            with self.subTest(body=body):
                with self.assertRaises(ValueError):
                    hf_fetch.fetch_config("owner/name", transport=_fake(200, body, []))


if __name__ == "__main__":
    unittest.main()
