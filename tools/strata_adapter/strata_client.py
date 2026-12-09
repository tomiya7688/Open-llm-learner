"""Strataへ接続する導入機の通信部分（標準ライブラリのみ・外部通信なし）。

使い方: from strata_client import StrataClient
Strataは同梱しない。利用者が起動したStrataのローカルAPIへ接続する。
設計: docs/design/strata-runtime-adapter.md
"""

import json
import socket
import threading
import urllib.error
import urllib.parse
import urllib.request

DEFAULT_BASE_URL = "http://127.0.0.1:8080"
# CPU実行では生成に数十秒以上かかるため、既定は長めにする
DEFAULT_TIMEOUT = 600.0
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


class ContextTooLong(Exception):
    """入力と出力の上限の合計が、コンテキストの上限を超える時の例外。Strataへは送らない。"""

    def __init__(self, input_tokens, max_tokens, limit):
        # 責務・処理・引数・戻り値: 例外の作成。入力・出力・上限の数値を保持し、利用者向けの文を作る。
        super().__init__(
            f"入力 {input_tokens} トークンと出力 {max_tokens} トークンの合計が、"
            f"コンテキストの上限 {limit} を超えます。入力を短くするか、出力の上限を下げてください。"
        )
        self.input_tokens = input_tokens
        self.max_tokens = max_tokens
        self.limit = limit


# 導入機が提供する能力の一覧（設計書の「導入機の能力」と同じ内容）。
# {"責務":{"CAPABILITIES":"導入機の能力（名前・意味・Strataの接続先）を、機械が読める形で持つ"},
#  "フィールド":{"name":"能力の名前","meaning":"意味","method":"HTTPの方法","path":"Strataの接続先"}}
CAPABILITIES = (
    {"name": "model.text.generate", "meaning": "テキストを生成する", "method": "POST", "path": "/v1/chat/completions"},
    {"name": "runtime.health", "meaning": "起動状態を返す", "method": "GET", "path": "/health"},
    {"name": "runtime.models", "meaning": "利用可能なモデル一覧を返す", "method": "GET", "path": "/v1/models"},
)


# {"責務":{"capabilities":"導入機の能力の一覧を、名前・意味・接続先の辞書の列として返す"},
#  "処理":["CAPABILITIES の各項目を辞書に写す"],
#  "引数":{},"戻り値":{"capabilities":"能力の辞書の列"}}
def capabilities():
    return [dict(c) for c in CAPABILITIES]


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
    def __init__(self, base_url=DEFAULT_BASE_URL, timeout=DEFAULT_TIMEOUT, api_key=None):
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
        except (TimeoutError, socket.timeout) as e:
            # 接続はできたが、時間内に応答が返らなかった（CPU実行は生成に時間がかかる）
            raise StrataUnavailable(
                f"Strataの応答が{self.timeout:g}秒以内に返りませんでした。CPU実行は生成に時間がかかるため、"
                "--timeout を大きくして再試行してください。"
            ) from e
        except urllib.error.URLError as e:
            if isinstance(e.reason, (TimeoutError, socket.timeout)):
                raise StrataUnavailable(
                    f"Strataの応答が{self.timeout:g}秒以内に返りませんでした。--timeout を大きくして再試行してください。"
                ) from e
            raise StrataUnavailable(f"Strataに接続できません（{self.base_url}）。Strataが起動しているか確認してください。") from e
        except OSError as e:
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

    # {"責務":{"count_tokens":"メッセージの入力トークン数を、Strataに数えさせる（生成はしない）"},
    #  "処理":["POST /v1/messages/count_tokens を送る","input_tokens を取り出す"],
    #  "引数":{"messages":"[{role, content}] の列"},
    #  "戻り値":{"input_tokens":"入力のトークン数（整数）"},
    #  "エラー":{"StrataUnavailable":"接続できない","StrataError":"HTTPの誤り（古いStrataでは404）または形式が違う"}}
    def count_tokens(self, messages):
        res = self._request("POST", "/v1/messages/count_tokens", {"model": "strata", "messages": messages})
        n = res.get("input_tokens") if isinstance(res, dict) else None
        if not isinstance(n, int) or isinstance(n, bool):
            raise StrataError(200, json.dumps(res, ensure_ascii=False))
        return n

    # {"責務":{"check_context":"入力と出力の合計が、Strataのコンテキスト上限に収まるかを、送る前に確かめる"},
    #  "処理":["健康確認からmax_contextを得る","入力のトークン数を数える",
    #         "合計が上限を超えればContextTooLongを出す","数えるAPIが無い古いStrataでは確認を飛ばす"],
    #  "引数":{"messages":"メッセージ列","max_tokens":"出力の上限（未指定は0として数える）"},
    #  "戻り値":{},"エラー":{"ContextTooLong":"上限を超える"}}
    def check_context(self, messages, max_tokens=None):
        limit = self.health().get("max_context")
        if not isinstance(limit, int) or isinstance(limit, bool):
            return
        try:
            n = self.count_tokens(messages)
        except StrataError as e:
            if e.status == 404:  # 数えるAPIが無い古いStrataでは、確認を飛ばしてStrataに任せる
                return
            raise
        if n + (max_tokens or 0) > limit:
            raise ContextTooLong(n, max_tokens or 0, limit)

    # {"責務":{"chat":"メッセージ列を送り、生成された本文を返す"},
    #  "処理":["同時実行のロックを取る","送る前にコンテキストの上限を確かめる","POST /v1/chat/completions を送る","最初の候補の本文を取り出す"],
    #  "引数":{"messages":"[{role, content}] の列","max_tokens":"生成の上限（任意）"},
    #  "戻り値":{"text":"生成された本文"},
    #  "エラー":{"StrataUnavailable":"接続できない","StrataError":"HTTPの誤りまたは応答の形式が違う","ContextTooLong":"上限を超えるため送らなかった"}}
    def chat(self, messages, max_tokens=None):
        payload = {"model": "strata", "messages": messages}
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens
        with self._lock:
            self.check_context(messages, max_tokens)
            res = self._request("POST", "/v1/chat/completions", payload)
        try:
            return res["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as e:
            raise StrataError(200, json.dumps(res, ensure_ascii=False)) from e
