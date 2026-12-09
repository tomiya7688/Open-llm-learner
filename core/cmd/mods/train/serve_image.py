# 画像生成（txt2img）の配信（U150）。txt2img_generate と同じ規則で画素を作り、行ごとの NDJSON で返す。
# {"責務":{"module":"txt2img の成果物を、ループバックの POST /image で、画素の行ごとに NDJSON で返すサーバー"},
#  "処理":["要求（prompt・temperature・seed）を検査する","txt2img_generate で画素を作る","最初に大きさの行、続けて画素の行、最後に done を書く"],
#  "引数":{"model_dir":"txt2img の成果物のフォルダ","host":"127.0.0.1 だけ","port":"0 なら空き"},
#  "戻り値":{"server":"HTTPServer"},"副作用":{"通信":"ループバックへの応答のみ"},
#  "エラー":"要求の誤りは 400 と理由の JSON、成果物の誤りは起動の時点で ValueError"}
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

import serve
import serve_common
import txt2img

LOOPBACK = {"127.0.0.1"}


# {"責務":{"make_image_handler":"txt2img の成果物を読み、POST /image を扱うハンドラの型を作る"},
#  "引数":{"model_dir":"成果物のフォルダ"},"戻り値":"BaseHTTPRequestHandler の派生クラス",
#  "副作用":{"ファイル":"成果物を読む"},"エラー":"成果物の読込みの失敗は ValueError"}
def make_image_handler(model_dir):
    # 成果物の読込みを起動時に一度だけ行い、誤りは起動の時点で分かるようにする
    txt2img._load(model_dir)

    class Handler(BaseHTTPRequestHandler):
        # {"責務":{"do_POST":"/image の要求を読み、画素の行を NDJSON で返す"},"引数":{},"戻り値":"なし","エラー":"誤りは 400 の JSON"}
        def do_POST(self):
            # 生成の枠を取れた要求だけ処理する（同時の要求は 429 で返す）
            with serve_common.slot() as got:
                if not got:
                    return self._error(429, "別の要求を処理中です。あとで送ってください")
                return self._handle_post()

        def _handle_post(self):
            if self.path != "/image":
                return self._error(404, "POST /image だけを受け付けます")
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                return self._error(400, "Content-Length が不正です")
            if not (0 < length <= serve.MAX_BODY):
                return self._error(400, "要求の大きさが範囲外です")
            try:
                body = json.loads(self.rfile.read(length).decode("utf-8"))
                if not isinstance(body, dict):
                    raise ValueError("要求は JSON のオブジェクトにしてください")
                req = dict(body, model_dir=model_dir)
                out = txt2img.txt2img_generate(req)  # 検査と生成は txt2img_generate が行う
            except (ValueError, UnicodeDecodeError) as exc:
                return self._error(400, str(exc))
            self._line({"height": out["height"], "width": out["width"]})
            for r, row in enumerate(out["pixels"]):
                self._line({"row": r, "pixels": row})
            self._line({"done": True, "rows": len(out["pixels"])})

        # {"責務":{"_line":"一行の JSON を NDJSON で書く"},"引数":{"obj":"書く辞書"},"戻り値":"なし","副作用":{"通信":"応答を書く"}}
        def _line(self, obj):
            if not hasattr(self, "_started"):
                self._started = True
                self.send_response(200)
                self.send_header("Content-Type", "application/x-ndjson")
                self.send_header("Connection", "close")
                self.end_headers()
            self.wfile.write((json.dumps(obj) + "\n").encode("utf-8"))
            self.wfile.flush()

        # {"責務":{"_error":"誤りの JSON を返す"},"引数":{"status":"HTTP の状態","message":"理由"},"戻り値":"なし","副作用":{"通信":"応答を書く"}}
        def _error(self, status, message):
            data = json.dumps({"error": message}, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    return Handler


# {"責務":{"start_image":"画像生成の配信サーバーを作る（起動はしない）"},
#  "引数":{"model_dir":"成果物のフォルダ","host":"127.0.0.1 だけ","port":"0 で空き"},
#  "戻り値":{"server":"HTTPServer"},"エラー":"ループバック以外・成果物の誤りは ValueError"}
def start_image(model_dir, host="127.0.0.1", port=0):
    if host not in LOOPBACK:
        raise ValueError("配信はループバック（127.0.0.1）だけにしてください")
    return HTTPServer((host, port), make_image_handler(model_dir))
