#!/usr/bin/env python3
# 取得先（基底 URL）の決め方を試験する（U943）。実際の通信はせず、組み立てられた URL だけを確かめる。
# {"責務":{"module":"取得先の指定（endpoint・HF_ENDPOINT・既定）と、https 以外の拒否を試験する"},
#  "処理":["既定の huggingface.co になることを確かめる","https のミラーが URL に使われることを確かめる","http・空・認証情報付き・改行を含む値が拒否されることを確かめる","HF_ENDPOINT が使われることを確かめる"],
#  "副作用":{"通信":"無し（_get を差し替えて URL を記録する）","環境変数":"試験の中だけ HF_ENDPOINT を一時的に変える"}}
import os
import tempfile
import unittest
from unittest import mock

import model_fetch


class _Captured(Exception):
    # {"責務":{"_Captured":"_get に届いた URL を試験へ渡すための、試験専用の打ち切りの例外"}}
    pass


class EndpointTest(unittest.TestCase):
    # {"責務":{"EndpointTest":"取得先の決め方と、URL の組み立てを試験するテストクラス"}}

    def setUp(self):
        # 処理：一時フォルダを作り、HF_ENDPOINT を外した環境で各試験を始める
        self.tmp = tempfile.TemporaryDirectory()
        self.env = mock.patch.dict(os.environ, {}, clear=False)
        self.env.start()
        os.environ.pop("HF_ENDPOINT", None)

    def tearDown(self):
        # 処理：環境変数と一時フォルダを元に戻す
        self.env.stop()
        self.tmp.cleanup()

    def _captured_url(self, **kwargs):
        # {"責務":{"_captured_url":"fetch を通信なしで呼び、一覧の取得に使われる URL を返す"},
        #  "引数":{"kwargs":"fetch に渡す引数（base など）"},"戻り値":"一覧の URL",
        #  "副作用":"通信はしない（_get を差し替える）"}
        seen = {}

        def fake_get(url, token=None):
            # 処理：URL を記録し、打ち切りの例外を投げる（通信は行わない）
            seen["url"] = url
            raise _Captured()

        out = os.path.join(self.tmp.name, "m")
        with mock.patch.object(model_fetch, "_get", side_effect=fake_get):
            with self.assertRaises(_Captured):
                model_fetch.fetch("org/m", out, **kwargs)
        return seen["url"]

    def test_default_is_huggingface(self):
        # 指定も環境変数も無い時、既定の huggingface.co が使われる（今までと同じ）
        self.assertEqual(model_fetch.resolve_base(), "https://huggingface.co")
        self.assertEqual(self._captured_url(), "https://huggingface.co/api/models/org/m/revision/main")

    def test_https_mirror_is_used(self):
        # https のミラーを指定すると、その基底 URL が使われる（末尾の / は除く）
        self.assertEqual(model_fetch.resolve_base("https://mirror.example.internal/"),
                         "https://mirror.example.internal")
        self.assertEqual(self._captured_url(base="https://mirror.example.internal"),
                         "https://mirror.example.internal/api/models/org/m/revision/main")

    def test_non_https_or_unsafe_values_are_refused(self):
        # http・空・空白・改行・認証情報付き・クエリを含む値は ValueError で拒否される
        bad = [
            "http://mirror.example.internal",
            "",
            "   ",
            "https://mirror.example.internal/\n",
            "https://mirror.example.internal\r\n",
            "https://mirror example.internal",
            "https://user:secret@mirror.example.internal",
            "https://user@mirror.example.internal",
            "https://mirror.example.internal/?x=1",
            "https://",
            "ftp://mirror.example.internal",
        ]
        for value in bad:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    model_fetch.resolve_base(value)

    def test_hf_endpoint_is_used(self):
        # 指定が無く HF_ENDPOINT があれば、その値が使われる。空の HF_ENDPOINT は無視される
        with mock.patch.dict(os.environ, {"HF_ENDPOINT": "https://hf-mirror.example.internal/"}):
            self.assertEqual(model_fetch.resolve_base(), "https://hf-mirror.example.internal")
            self.assertEqual(self._captured_url(),
                             "https://hf-mirror.example.internal/api/models/org/m/revision/main")
        with mock.patch.dict(os.environ, {"HF_ENDPOINT": ""}):
            self.assertEqual(model_fetch.resolve_base(), "https://huggingface.co")

    def test_explicit_endpoint_takes_precedence_over_env(self):
        # 指定の endpoint があれば、HF_ENDPOINT より優先される
        with mock.patch.dict(os.environ, {"HF_ENDPOINT": "https://hf-mirror.example.internal"}):
            self.assertEqual(model_fetch.resolve_base("https://mirror.example.internal"),
                             "https://mirror.example.internal")

    def test_unsafe_env_value_is_refused(self):
        # HF_ENDPOINT が http などの不正な値なら、取得の前に ValueError で拒否される
        with mock.patch.dict(os.environ, {"HF_ENDPOINT": "http://mirror.example.internal"}):
            with self.assertRaises(ValueError):
                model_fetch.resolve_base()

    def test_model_fetch_op_endpoint_key(self):
        # Go の入口の要求で endpoint を https で指定でき、http の endpoint は拒否される
        with self.assertRaises(ValueError):
            model_fetch.model_fetch_op({"repo": "org/m", "out": os.path.join(self.tmp.name, "m"),
                                        "endpoint": "http://mirror.example.internal"})

    def test_loopback_base_for_tests_is_kept(self):
        # テスト用の base（ループバックの http）は従来どおり使える
        self.assertEqual(model_fetch.check_base("http://127.0.0.1:9999/"), "http://127.0.0.1:9999")


if __name__ == "__main__":
    unittest.main()
