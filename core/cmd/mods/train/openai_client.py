"""OpenAI 互換のローカルサーバー（chat/completions）を読む薄い通信部分。標準ライブラリのみ。

使い方: from client import ChatClient
接続先はループバック（127.0.0.1・localhost・::1）の http だけに限る（外部へは出さない）。
設計: docs/design/openai-compatible-runtime.md（試験は test_openai_client.py）
"""

import json
import urllib.error
import urllib.parse
import urllib.request

LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "::1"}
DEFAULT_TIMEOUT = 600.0
MAX_RESPONSE_BYTES = 4 * 1024 * 1024


class RuntimeUnavailable(Exception):
    """サーバーに接続できない時の例外。"""


class RuntimeFault(Exception):
    """サーバーが誤りの応答を返した時、または応答の形が違う時の例外。"""


# {"責務":{"check_base_url":"接続先がループバックの http であることを確かめる"},
#  "引数":{"base_url":"接続先の URL"},"戻り値":"正規化した URL（末尾のスラッシュを除く）",
#  "エラー":"http 以外・ループバック以外・形の誤りは ValueError"}
def check_base_url(base_url):
    if not isinstance(base_url, str) or not base_url:
        raise ValueError("base_url は空でない文字列にしてください")
    parsed = urllib.parse.urlsplit(base_url)
    if parsed.scheme != "http":
        raise ValueError("接続先は http だけにしてください")
    host = parsed.hostname or ""
    if host not in LOOPBACK_HOSTS:
        raise ValueError("接続先はこの機器（ループバック）だけにしてください")
    return base_url.rstrip("/")


# {"責務":{"build_body":"chat/completions へ送る本文を作る（温度と seed は既定で固定し再現できるようにする）"},
#  "引数":{"model":"モデル名","prompt":"利用者の文（空でない文字列）","max_tokens":"1〜4096 の整数","seed":"整数"},
#  "戻り値":"送る辞書","エラー":"形の誤りは ValueError"}
def build_body(model, prompt, max_tokens=64, seed=0):
    if not isinstance(model, str) or not model:
        raise ValueError("model は空でない文字列にしてください")
    if not isinstance(prompt, str) or not prompt:
        raise ValueError("prompt は空でない文字列にしてください")
    if not isinstance(max_tokens, int) or isinstance(max_tokens, bool) or not 1 <= max_tokens <= 4096:
        raise ValueError("max_tokens は 1 から 4096 の整数にしてください")
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError("seed は整数にしてください")
    return {"model": model, "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens, "temperature": 0, "seed": seed, "stream": False}


# {"責務":{"parse_reply":"chat/completions の応答から、最初の選択肢の本文を取り出す"},
#  "引数":{"obj":"JSON を読んだ応答"},"戻り値":"本文の文字列",
#  "エラー":"choices や message.content が無い・文字列でない場合は RuntimeFault"}
def parse_reply(obj):
    try:
        content = obj["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise RuntimeFault("応答の形が違います（choices[0].message.content が無い）") from exc
    if not isinstance(content, str):
        raise RuntimeFault("応答の本文が文字列ではありません")
    return content


# {"責務":{"ChatClient":"ループバックの OpenAI 互換サーバーへ、一つの文を送り本文を受け取る"},
#  "フィールド":{"base_url":"接続先（ループバック http）","timeout":"秒"},
#  "副作用":{"通信":"ループバックへの HTTP POST のみ"},"エラー":"接続・応答の誤りは RuntimeUnavailable・RuntimeFault"}
class ChatClient:
    def __init__(self, base_url, timeout=DEFAULT_TIMEOUT):
        self.base_url = check_base_url(base_url)
        self.timeout = timeout

    # {"責務":{"chat":"一つの文を送り、応答の本文を返す"},"引数":{"model":"モデル名","prompt":"文","max_tokens":"上限","seed":"seed"},
    #  "戻り値":"本文の文字列","エラー":"接続失敗は RuntimeUnavailable、応答の誤りは RuntimeFault"}
    def chat(self, model, prompt, max_tokens=64, seed=0):
        body = json.dumps(build_body(model, prompt, max_tokens, seed)).encode("utf-8")
        req = urllib.request.Request(self.base_url + "/v1/chat/completions", data=body,
                                     headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read(MAX_RESPONSE_BYTES + 1)
        except urllib.error.HTTPError as exc:
            raise RuntimeFault(f"サーバーが誤りを返しました（HTTP {exc.code}）") from exc
        except (urllib.error.URLError, OSError) as exc:
            raise RuntimeUnavailable(f"接続できません: {exc}") from exc
        if len(raw) > MAX_RESPONSE_BYTES:
            raise RuntimeFault("応答が大きすぎます")
        try:
            obj = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise RuntimeFault("応答が JSON ではありません") from exc
        return parse_reply(obj)
