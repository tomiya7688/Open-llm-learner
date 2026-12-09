# 外部の画像生成 Runtime（OpenAI 互換の /v1/images/generations）へ一つの文を送り、PNG を保存する（U195）。
# {"責務":{"module":"ループバックの画像生成サーバーへ文を送り、返った PNG を out_path に保存する"},
#  "処理":["接続先と要求を検査する","POST /v1/images/generations に文と大きさを送る","応答の b64_json を PNG として確かめ、保存する"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"openai_image_generate の時だけ out_path に PNG を書く","ネットワーク":"ループバックの画像生成サーバーへ送る"}}
import base64
import json
import os
import urllib.error
import urllib.request

import openai_client

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_PROMPT = 1000
SIZE_MIN, SIZE_MAX = 64, 2048


# {"責務":{"build_image_body":"画像生成の要求本文を作る（大きさは WxH の文字列、応答は b64_json）"},
#  "引数":{"prompt":"文（1〜1000 字）","width":"幅（64〜2048）","height":"高さ（64〜2048）"},
#  "戻り値":"送る辞書","エラー":"形の誤りは ValueError"}
def build_image_body(prompt, width, height):
    if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > MAX_PROMPT:
        raise ValueError(f"prompt は 1〜{MAX_PROMPT} 字の文字列にしてください")
    for name, v in (("width", width), ("height", height)):
        if not isinstance(v, int) or isinstance(v, bool) or not (SIZE_MIN <= v <= SIZE_MAX):
            raise ValueError(f"{name} は {SIZE_MIN}〜{SIZE_MAX} の整数にしてください")
    return {"prompt": prompt, "n": 1, "size": f"{width}x{height}", "response_format": "b64_json"}


# {"責務":{"parse_image_reply":"応答から PNG のバイト列を取り出し、PNG であることを確かめる"},
#  "引数":{"obj":"応答の JSON（辞書）"},"戻り値":"PNG のバイト列",
#  "エラー":"応答の形が違う・PNG でない時は openai_client.RuntimeFault"}
def parse_image_reply(obj):
    try:
        data = base64.b64decode(obj["data"][0]["b64_json"], validate=True)
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise openai_client.RuntimeFault("画像の応答の形が違います") from exc
    if not data.startswith(PNG_SIGNATURE):
        raise openai_client.RuntimeFault("応答の画像が PNG ではありません")
    return data


# {"責務":{"ImageClient":"ループバックの画像生成サーバーへ、文を一つ送って PNG を受け取る"},
#  "フィールド":{"base_url":"接続先（ループバックの http）","timeout":"秒"},
#  "副作用":{"ネットワーク":"generate の時だけループバックへ送る"}}
class ImageClient:
    def __init__(self, base_url, timeout=openai_client.DEFAULT_TIMEOUT):
        self.base_url = openai_client.check_base_url(base_url)
        self.timeout = timeout

    # {"責務":{"generate":"文と大きさを送り、PNG のバイト列を返す"},"引数":{"prompt":"文","width":"幅","height":"高さ"},
    #  "戻り値":"PNG のバイト列","エラー":"接続失敗は RuntimeUnavailable、応答の誤りは RuntimeFault"}
    def generate(self, prompt, width, height):
        body = json.dumps(build_image_body(prompt, width, height)).encode("utf-8")
        req = urllib.request.Request(self.base_url + "/v1/images/generations", data=body,
                                     headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read(openai_client.MAX_RESPONSE_BYTES + 1)
        except urllib.error.HTTPError as exc:
            raise openai_client.RuntimeFault(f"サーバーが誤りを返しました（HTTP {exc.code}）") from exc
        except (urllib.error.URLError, OSError) as exc:
            raise openai_client.RuntimeUnavailable(f"接続できません: {exc}") from exc
        if len(raw) > openai_client.MAX_RESPONSE_BYTES:
            raise openai_client.RuntimeFault("応答が大きすぎます")
        try:
            obj = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise openai_client.RuntimeFault("応答が JSON ではありません") from exc
        return parse_image_reply(obj)


# {"責務":{"openai_image_generate":"外部の画像生成 Runtime で文から画像を作り、PNG として保存する（op: openai_image_generate）"},
#  "処理":["要求を検査する","ImageClient で PNG を得る","out_path の親フォルダを確かめ、PNG を書く"],
#  "引数":{"req":"base_url・prompt・width・height・out_path（.png の保存先）・timeout（省略可）"},
#  "戻り値":{"out_path":"保存先","bytes":"書いた大きさ","width":"幅","height":"高さ"},
#  "副作用":{"ファイル":"out_path に PNG を書く"},"エラー":"接続・応答・保存の誤りは ValueError"}
def openai_image_generate(req):
    out_path = req.get("out_path")
    if not isinstance(out_path, str) or not out_path:
        raise ValueError("out_path は空でない文字列にしてください")
    folder = os.path.dirname(os.path.abspath(out_path))
    if not os.path.isdir(folder):
        raise ValueError("out_path の親フォルダがありません")
    timeout = req.get("timeout", openai_client.DEFAULT_TIMEOUT)
    if not isinstance(timeout, (int, float)) or isinstance(timeout, bool) or not timeout > 0:
        raise ValueError("timeout は正の数にしてください")
    width, height = req.get("width", 512), req.get("height", 512)
    try:
        data = ImageClient(req.get("base_url"), timeout).generate(req.get("prompt"), width, height)
    except (openai_client.RuntimeUnavailable, openai_client.RuntimeFault) as exc:
        raise ValueError(str(exc)) from exc
    try:
        with open(out_path, "wb") as f:
            f.write(data)
    except OSError as exc:
        raise ValueError(f"画像を書けません: {exc}") from exc
    return {"out_path": out_path, "bytes": len(data), "width": width, "height": height}
