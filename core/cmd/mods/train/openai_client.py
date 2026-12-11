"""OpenAI 互換のローカルサーバー（chat/completions）を読む薄い通信部分。標準ライブラリのみ。

使い方: from client import ChatClient
接続先はループバック（127.0.0.1・localhost・::1）の http だけに限る（外部へは出さない）。
設計: docs/design/openai-compatible-runtime.md（試験は test_openai_client.py）
"""

import http.client
import json
import urllib.error
import urllib.parse
import urllib.request

LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "::1"}
DEFAULT_TIMEOUT = 600.0
MAX_RESPONSE_BYTES = 4 * 1024 * 1024
# 既定の停止語（空行で止める）。文の途中で改行が入る場合は、利用者が stop で変える（U473）
DEFAULT_STOP = ("\n\n",)
MAX_STOP_COUNT = 4
MAX_STOP_LEN = 64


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


# {"責務":{"check_stop":"停止語の一覧を検査し、送る形（list）にする（空なら既定の停止語）"},
#  "処理":["None なら既定の停止語を使う","件数（1〜4）・空でない文字列・長さ（64 字以下）を検査する"],
#  "引数":{"stop":"停止語の文字列の配列（省略可）"},"戻り値":{"stop":"検査済みの list"},
#  "エラー":"形や件数の誤りは ValueError"}
def check_stop(stop):
    if stop is None:
        return list(DEFAULT_STOP)
    if not isinstance(stop, (list, tuple)) or not 1 <= len(stop) <= MAX_STOP_COUNT:
        raise ValueError(f"stop は 1 から {MAX_STOP_COUNT} 件の文字列の配列にしてください")
    for s in stop:
        if not isinstance(s, str) or not s or len(s) > MAX_STOP_LEN:
            raise ValueError(f"各停止語は 1 から {MAX_STOP_LEN} 字の空でない文字列にしてください")
    return list(stop)


# {"責務":{"apply_stop":"本文の中で最初に現れた停止語より前だけを残す（停止語は応答に含めない）"},
#  "処理":["停止語の位置を全て探し、最も前のものを採る","見つかれば、その位置より前を返す"],
#  "引数":{"text":"本文","stop":"停止語の一覧"},"戻り値":{"text":"停止語より前の本文","hit":"停止語が見つかったか"}}
def apply_stop(text, stop):
    cut = -1
    for s in stop:
        pos = text.find(s)
        if pos >= 0 and (cut < 0 or pos < cut):
            cut = pos
    if cut < 0:
        return {"text": text, "hit": False}
    return {"text": text[:cut], "hit": True}


# {"責務":{"parse_usage":"応答の usage を、prompt_tokens と completion_tokens の整数に読む（取れない・誤りは None）"},
#  "引数":{"usage":"応答の usage（辞書でないことがある）"},
#  "戻り値":{"prompt_tokens":"入力のトークン数または None","completion_tokens":"出力のトークン数または None"}}
def parse_usage(usage):
    out = {"prompt_tokens": None, "completion_tokens": None}
    if not isinstance(usage, dict):
        return out
    for key in out:
        v = usage.get(key)
        if isinstance(v, int) and not isinstance(v, bool) and v >= 0:
            out[key] = v
    return out


# {"責務":{"build_body":"chat/completions へ送る本文を作る（温度と seed は既定で固定し、停止語と stream を送る）"},
#  "引数":{"model":"モデル名","prompt":"利用者の文（空でない文字列）","max_tokens":"1〜4096 の整数","seed":"整数",
#         "stop":"停止語の配列（省略時は既定）","stream":"true なら SSE で返すよう要求する"},
#  "戻り値":"送る辞書","エラー":"形の誤りは ValueError"}
def build_body(model, prompt, max_tokens=64, seed=0, stop=None, stream=False):
    if not isinstance(model, str) or not model:
        raise ValueError("model は空でない文字列にしてください")
    if not isinstance(prompt, str) or not prompt:
        raise ValueError("prompt は空でない文字列にしてください")
    if not isinstance(max_tokens, int) or isinstance(max_tokens, bool) or not 1 <= max_tokens <= 4096:
        raise ValueError("max_tokens は 1 から 4096 の整数にしてください")
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError("seed は整数にしてください")
    if not isinstance(stream, bool):
        raise ValueError("stream は真偽値にしてください")
    return {"model": model, "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens, "temperature": 0, "seed": seed, "stream": stream,
            "stop": check_stop(stop)}


# {"責務":{"parse_completion":"非ストリーミングの応答から、本文・終了の理由・usage を取り出す"},
#  "処理":["choices[0].message.content を本文にする（文字列でなければ誤り）","finish_reason を文字列なら採り、無ければ None","usage を parse_usage で読む"],
#  "引数":{"obj":"JSON を読んだ応答"},
#  "戻り値":{"text":"本文","finish_reason":"サーバーの終了理由または None","usage":"parse_usage の結果"},
#  "エラー":"choices や message.content が無い・文字列でない場合は RuntimeFault"}
def parse_completion(obj):
    try:
        choice = obj["choices"][0]
        content = choice["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise RuntimeFault("応答の形が違います（choices[0].message.content が無い）") from exc
    if not isinstance(content, str):
        raise RuntimeFault("応答の本文が文字列ではありません")
    reason = choice.get("finish_reason") if isinstance(choice, dict) else None
    return {"text": content, "finish_reason": reason if isinstance(reason, str) else None,
            "usage": parse_usage(obj.get("usage"))}


# {"責務":{"parse_reply":"chat/completions の応答から、最初の選択肢の本文を取り出す"},
#  "引数":{"obj":"JSON を読んだ応答"},"戻り値":"本文の文字列",
#  "エラー":"choices や message.content が無い・文字列でない場合は RuntimeFault"}
def parse_reply(obj):
    return parse_completion(obj)["text"]


# {"責務":{"ChatClient":"ループバックの OpenAI 互換サーバーへ、一つの文を送り本文を受け取る"},
#  "フィールド":{"base_url":"接続先（ループバック http）","timeout":"秒"},
#  "副作用":{"通信":"ループバックへの HTTP POST のみ"},"エラー":"接続・応答の誤りは RuntimeUnavailable・RuntimeFault"}
class ChatClient:
    def __init__(self, base_url, timeout=DEFAULT_TIMEOUT):
        self.base_url = check_base_url(base_url)
        self.timeout = timeout

    # {"責務":{"_read_stream":"SSE（stream=true）の応答を一行ずつ読み、本文・終了の理由・usage を集める（途中で切れたら、ここまでの本文を返す）"},
    #  "処理":["一行ずつ読み、合計が上限を超えたら誤り","data: の行の JSON から delta.content・finish_reason・usage を集める","[DONE] か終わりで止める","接続が途中で切れたら、ここまでの本文を返す（finish_reason は後で incomplete になる）"],
    #  "引数":{"resp":"開いた応答"},
    #  "戻り値":{"text":"連結した本文","finish_reason":"受け取った終了の理由または None","usage":"最後に受け取った usage"},
    #  "エラー":"JSON の誤り・error の応答・大きすぎる応答は RuntimeFault"}
    @staticmethod
    def _read_stream(resp):
        parts, finish, usage, total = [], None, parse_usage(None), 0
        try:
            while True:
                line = resp.readline(MAX_RESPONSE_BYTES + 1)
                if not line:
                    break
                total += len(line)
                if total > MAX_RESPONSE_BYTES:
                    raise RuntimeFault("応答が大きすぎます")
                s = line.strip()
                if not s.startswith(b"data:"):
                    continue
                data = s[5:].strip()
                if data == b"[DONE]":
                    break
                try:
                    obj = json.loads(data.decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                    raise RuntimeFault("SSE の一行が JSON ではありません") from exc
                if not isinstance(obj, dict) or "error" in obj:
                    raise RuntimeFault("SSE にサーバーの誤りが届きました")
                choices = obj.get("choices")
                if isinstance(choices, list) and choices and isinstance(choices[0], dict):
                    delta = choices[0].get("delta")
                    if isinstance(delta, dict) and isinstance(delta.get("content"), str):
                        parts.append(delta["content"])
                    reason = choices[0].get("finish_reason")
                    if isinstance(reason, str):
                        finish = reason
                if "usage" in obj:
                    usage = parse_usage(obj["usage"])
        except (OSError, http.client.HTTPException):
            # 接続が途中で切れた（時間切れを含む）。ここまでの本文を返し、終了の理由は呼び出し側で incomplete にする
            pass
        return {"text": "".join(parts), "finish_reason": finish, "usage": usage}

    # {"責務":{"chat_full":"一つの文を送り、本文・終了の理由・usage を辞書で返す（停止語は本文から除く）"},
    #  "処理":["本文を検査して送る形にする（停止語・stream を含む）","POST /v1/chat/completions を送る","stream なら SSE を逐次読み、そうでなければ JSON を読む","停止語より前だけを本文にし、一致したら finish_reason を stop にする","終了の理由が無ければ incomplete にする"],
    #  "引数":{"model":"モデル名","prompt":"文","max_tokens":"上限（1〜4096）","seed":"seed","stop":"停止語の配列（省略時は既定）","stream":"true なら SSE"},
    #  "戻り値":{"text":"本文","finish_reason":"stop・length など、または incomplete","usage":"prompt_tokens と completion_tokens（取れなければ None）"},
    #  "副作用":{"通信":"ループバックへの HTTP POST のみ"},
    #  "エラー":"接続失敗は RuntimeUnavailable、応答の誤りは RuntimeFault、入力の誤りは ValueError"}
    def chat_full(self, model, prompt, max_tokens=64, seed=0, stop=None, stream=False):
        body = json.dumps(build_body(model, prompt, max_tokens, seed, stop, stream)).encode("utf-8")
        req = urllib.request.Request(self.base_url + "/v1/chat/completions", data=body,
                                     headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                if stream:
                    got = self._read_stream(resp)
                else:
                    raw = resp.read(MAX_RESPONSE_BYTES + 1)
                    if len(raw) > MAX_RESPONSE_BYTES:
                        raise RuntimeFault("応答が大きすぎます")
                    try:
                        obj = json.loads(raw.decode("utf-8"))
                    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                        raise RuntimeFault("応答が JSON ではありません") from exc
                    got = parse_completion(obj)
        except urllib.error.HTTPError as exc:
            raise RuntimeFault(f"サーバーが誤りを返しました（HTTP {exc.code}）") from exc
        except (urllib.error.URLError, OSError) as exc:
            raise RuntimeUnavailable(f"接続できません: {exc}") from exc
        cut = apply_stop(got["text"], check_stop(stop))
        reason = "stop" if cut["hit"] else got["finish_reason"]
        return {"text": cut["text"], "finish_reason": reason or "incomplete", "usage": got["usage"]}

    # {"責務":{"chat":"一つの文を送り、応答の本文だけを返す（chat_full の本文）"},
    #  "引数":{"model":"モデル名","prompt":"文","max_tokens":"上限","seed":"seed","stop":"停止語（省略時は既定）","stream":"true なら SSE"},
    #  "戻り値":"本文の文字列","エラー":"接続失敗は RuntimeUnavailable、応答の誤りは RuntimeFault"}
    def chat(self, model, prompt, max_tokens=64, seed=0, stop=None, stream=False):
        return self.chat_full(model, prompt, max_tokens, seed, stop, stream)["text"]
