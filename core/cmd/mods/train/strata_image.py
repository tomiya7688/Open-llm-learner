# Strata の画像入力（U205）。画像と文を OpenAI 互換の chat（image_url の内容部品）で Strata へ送り、文の返答を得る。
# {"責務":{"module":"画像（PNG・JPEG・GIF・WebP の先頭で形式を確かめる）を data URL にして、ループバックの Strata へ一度の要求で送る"},
#  "処理":["画像の形式と大きさ（1〜4 枚、合計 16 MiB 以下）を検査する","data URL の内容部品と文を一つの user 発言にまとめる","ループバックの /v1/chat/completions へ送り、本文を返す"],
#  "引数":{"req":"base_url・prompt・images（base64 の文字列の一覧）・max_tokens・seed"},
#  "戻り値":{"text":"本文"},"副作用":{"通信":"ループバックへの HTTP のみ"},
#  "エラー":"形式・大きさ・接続の誤りは ValueError（INVALID_INPUT）"}
#  注意: Strata の公式 API ページ（stratallm.org）はこの環境から到達できず、画像の形は公開の解説（OpenAI 互換の image_url）に基づく。実機で要確認。
import base64
import json
import urllib.error
import urllib.request

import openai_client

MAX_IMAGES = 4
MAX_TOTAL_BYTES = 16 * 1024 * 1024
MODEL = "strata"
SIGNATURES = (
    (b"\x89PNG\r\n\x1a\n", "image/png"),
    (b"\xff\xd8\xff", "image/jpeg"),
    (b"GIF8", "image/gif"),
)


# {"責務":{"_mime":"画像の先頭バイトから形式（MIME）を決める"},"引数":{"data":"画像のバイト列"},
#  "戻り値":"MIME の文字列","エラー":"対応しない形式は ValueError"}
def _mime(data):
    for sig, mime in SIGNATURES:
        if data.startswith(sig):
            return mime
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    raise ValueError("画像は PNG・JPEG・GIF・WebP のどれかにしてください")


# {"責務":{"build_message":"文と画像を、OpenAI 互換の user 発言（image_url の内容部品つき）にまとめる"},
#  "引数":{"prompt":"文","images":"base64 の文字列の一覧"},"戻り値":"発言の辞書",
#  "エラー":"枚数・大きさ・形式の誤りは ValueError"}
def build_message(prompt, images):
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("prompt は空でない文字列にしてください")
    if not isinstance(images, list) or not (1 <= len(images) <= MAX_IMAGES):
        raise ValueError(f"images は 1〜{MAX_IMAGES} 枚の配列にしてください")
    parts = [{"type": "text", "text": prompt}]
    total = 0
    for img in images:
        if not isinstance(img, str):
            raise ValueError("各画像は base64 の文字列にしてください")
        try:
            data = base64.b64decode(img, validate=True)
        except ValueError as exc:
            raise ValueError("画像の base64 が正しくありません") from exc
        total += len(data)
        if total > MAX_TOTAL_BYTES:
            raise ValueError("画像の合計は 16 MiB 以下にしてください")
        url = f"data:{_mime(data)};base64,{img}"
        parts.append({"type": "image_url", "image_url": {"url": url}})
    return {"role": "user", "content": parts}


# {"責務":{"strata_image_describe":"画像と文を Strata へ送り、本文を返す（op: strata_image_describe）"},
#  "引数":{"req":"base_url・prompt・images・max_tokens（既定 128）・seed（既定 0）"},
#  "戻り値":{"text":"本文"},"副作用":{"通信":"ループバックのみ"},"エラー":"入力の誤り・接続の失敗は ValueError"}
def strata_image_describe(req):
    base = openai_client.check_base_url(req.get("base_url"))
    max_tokens = req.get("max_tokens", 128)
    if not isinstance(max_tokens, int) or isinstance(max_tokens, bool) or not 1 <= max_tokens <= 512:
        raise ValueError("max_tokens は 1 から 512 の整数にしてください")
    msg = build_message(req.get("prompt"), req.get("images"))
    body = json.dumps({"model": MODEL, "messages": [msg], "max_tokens": max_tokens,
                       "seed": req.get("seed", 0), "temperature": 0}).encode("utf-8")
    http = urllib.request.Request(base + "/v1/chat/completions", data=body,
                                  headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(http, timeout=openai_client.DEFAULT_TIMEOUT) as resp:
            raw = resp.read(openai_client.MAX_RESPONSE_BYTES + 1)
    except urllib.error.HTTPError as exc:
        raise ValueError(f"Strata が誤りを返しました（HTTP {exc.code}）") from exc
    except (urllib.error.URLError, OSError) as exc:
        raise ValueError(f"Strata に接続できません: {exc}") from exc
    if len(raw) > openai_client.MAX_RESPONSE_BYTES:
        raise ValueError("応答が大きすぎます")
    try:
        obj = json.loads(raw.decode("utf-8"))
        text = obj["choices"][0]["message"]["content"]
    except (UnicodeDecodeError, json.JSONDecodeError, KeyError, IndexError, TypeError) as exc:
        raise ValueError("Strata の応答の形が違います") from exc
    if not isinstance(text, str):
        raise ValueError("Strata の応答の本文が文字列ではありません")
    return {"text": text}
