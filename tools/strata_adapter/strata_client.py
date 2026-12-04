"""Strataへ接続する導入機の通信部分（標準ライブラリのみ・外部通信なし）。

使い方: from strata_client import StrataClient
Strataは同梱しない。利用者が起動したStrataのローカルAPIへ接続する。
設計: docs/design/strata-runtime-adapter.md
"""

import json
import threading
import urllib.error
import urllib.parse
import urllib.request

DEFAULT_BASE_URL = "http://127.0.0.1:8080"
LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "::1"}


class StrataUnavailable(Exception):
    """Strataに接続できない時の例外。"""


class StrataError(Exception):
    """Strataが誤りの応答を返した時の例外。"""

    def __init__(self, status, body):
        # 責務・処理・引数・戻り値: 例外の作成。HTTPの状態とStrataの本文を保持する。
        super().__init__(f"Strataが誤りを返しました（HTTP {status}）: {body[:200]}")
        self.status = status
        self.body = body


# {"責務":{"endpoint_warnings":"接続先が自分の端末（ループバック）以外の時に警告を返す"},
#  "処理":["接続先のホスト名を取り出す","ループバック以外なら警告文を作る"],
#  "引数":{"base_url":"接続先のURL"},"戻り値":{"warnings":"警告文の一覧（空なら問題なし）"}}
def endpoint_warnings(base_url):
    host = urllib.parse.urlparse(base_url).hostname or ""
    if host in LOOPBACK_HOSTS:
        return []
    return [f"接続先 {host} は自分の端末ではありません。Strataを外部公開する場合は、api_key の設定を確認してください。"]


class StrataClient:
    """Strataのローカル APIへ要求を送るクライアント。

    責務: Strataの健康確認、モデル一覧、チャット生成を行う。
    同時実行は1件に限る（Strataの既定と同じ）。
    """

    # {"責務":{"init":"接続先・タイムアウト・APIキーを保持し、同時実行の鍵を作る"},
    #  "処理":["接続先の末尾の / を除く","同時実行用のロックを作る"],
    #  "引数":{"base_url":"接続先URL","timeout":"秒数","api_key":"任意のAPIキー（保存しない）"},
    #  "戻り値":{},"フィールド":{"base_url":"接続先","timeout":"タイムアウト秒","_lock":"同時実行を1件にするロック"}}
    def __init__(self, base_url=DEFAULT_BASE_URL, timeout=30.0, api_key=None):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._api_key = api_key
        self._lock = threading.Lock()

    # {"責務":{"request":"HTTP要求を送り、JSONの応答を返す"},
    #  "処理":["ヘッダーを作る（APIキーがあれば付ける）","要求を送る","接続失敗はStrataUnavailableにする","HTTPの誤りはStrataErrorにする"],
    #  "引数":{"method":"GET か POST","path":"APIのパス","payload":"送る辞書（任意）"},
    #  "戻り値":{"data":"応答のJSON"},"エラー":{"StrataUnavailable":"接続できない","StrataError":"HTTPの誤り"}}
    def _request(self, method, path, payload=None):
        headers = {"Accept": "application/json"}
        data = None
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"
        req = urllib.request.Request(self.base_url + path, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as res:
                return json.loads(res.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            raise StrataError(e.code, e.read().decode("utf-8", errors="replace")) from e
        except (urllib.error.URLError, OSError) as e:
            raise StrataUnavailable(f"Strataに接続できません（{self.base_url}）。Strataが起動しているか確認してください。") from e

    # {"責務":{"health":"Strataが起動しているかを確認する"},
    #  "処理":["GET /health を送る","応答を返す"],
    #  "引数":{},"戻り値":{"status":"Strataの健康情報の辞書"},"エラー":{"StrataUnavailable":"接続できない"}}
    def health(self):
        return self._request("GET", "/health")

    # {"責務":{"list_models":"Strataに読み込まれている、利用可能なモデルの一覧を返す"},
    #  "処理":["GET /v1/models を送る","data欄の一覧を返す"],
    #  "引数":{},"戻り値":{"models":"モデル情報の一覧"},"エラー":{"StrataUnavailable":"接続できない"}}
    def list_models(self):
        return self._request("GET", "/v1/models").get("data", [])

    # {"責務":{"chat":"メッセージ列を送り、生成された本文を返す"},
    #  "処理":["同時実行のロックを取る","POST /v1/chat/completions を送る","最初の候補の本文を取り出す"],
    #  "引数":{"messages":"[{role, content}] の列","max_tokens":"生成の上限（任意）"},
    #  "戻り値":{"text":"生成された本文"},"エラー":{"StrataUnavailable":"接続できない","StrataError":"HTTPの誤りまたは応答の形式が違う"}}
    def chat(self, messages, max_tokens=None):
        payload = {"model": "strata", "messages": messages}
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens
        with self._lock:
            res = self._request("POST", "/v1/chat/completions", payload)
        try:
            return res["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as e:
            raise StrataError(200, json.dumps(res, ensure_ascii=False)) from e
