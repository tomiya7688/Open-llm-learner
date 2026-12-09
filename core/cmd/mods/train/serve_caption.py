# 説明文（img2txt）の配信（U151）。img2txt_generate と同じ規則で説明文を作り、NDJSON で返す。
# {"責務":{"module":"img2txt の成果物を、ループバックの POST /caption で、説明文と done の行として返すサーバー"},
#  "処理":["要求（pixels・max_new_tokens）を検査する（最初の byte の取り出しで行う）","作るたびに UTF-8 として読めた分を text の行で書く","done の行を書く"],
#  "引数":{"model_dir":"img2txt の成果物のフォルダ","host":"127.0.0.1 だけ","port":"0 なら空き"},
#  "戻り値":{"server":"HTTPServer"},"副作用":{"通信":"ループバックへの応答のみ"},
#  "エラー":"要求の誤りは 400 と理由の JSON、成果物の誤りは起動の時点で ValueError"}
import codecs
import itertools
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

import img2txt
import serve
import serve_common

LOOPBACK = {"127.0.0.1"}


# {"責務":{"make_caption_handler":"img2txt の成果物を読み、POST /caption を扱うハンドラの型を作る"},
#  "引数":{"model_dir":"成果物のフォルダ"},"戻り値":"BaseHTTPRequestHandler の派生クラス",
#  "副作用":{"ファイル":"成果物を読む"},"エラー":"成果物の読込みの失敗は ValueError"}
def make_caption_handler(model_dir):
    img2txt._load(model_dir)  # 誤りは起動の時点で分かるように、一度読む

    class Handler(BaseHTTPRequestHandler):
        # {"責務":{"do_POST":"/caption の要求を読み、説明文を NDJSON で返す"},"引数":{},"戻り値":"なし","エラー":"誤りは 400 の JSON"}
        def do_POST(self):
            # 生成の枠を取れた要求だけ処理する（同時の要求は 429 で返す）
            with serve_common.slot() as got:
                if not got:
                    return self._error(429, "別の要求を処理中です。あとで送ってください")
                return self._handle_post()

        def _handle_post(self):
            if self.path != "/caption":
                return self._error(404, "POST /caption だけを受け付けます")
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
                pieces = img2txt.img2txt_generate_iter(dict(body, model_dir=model_dir))
                # 最初の byte を先に取る。検査の誤りはここで起きるので、見出しを送る前に 400 にできる
                first = next(pieces)
            except (ValueError, UnicodeDecodeError, TypeError, StopIteration) as exc:
                return self._error(400, str(exc))
            decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
            for b in itertools.chain([first], pieces):
                # 途中で切れた UTF-8 の字は、次の byte と合わせてから返す
                text = decoder.decode(bytes([b]))
                if text:
                    self._line({"text": text})
            tail = decoder.decode(b"", final=True)
            if tail:
                self._line({"text": tail})
            self._line({"done": True})

        # {"責務":{"_line":"一行の JSON を NDJSON で書く"},"引数":{"obj":"書く辞書"},"戻り値":"なし","副作用":{"通信":"応答を書く"}}
        def _line(self, obj):
            if not hasattr(self, "_started"):
                self._started = True
                self.send_response(200)
                self.send_header("Content-Type", "application/x-ndjson")
                self.send_header("Connection", "close")
                self.end_headers()
            self.wfile.write((json.dumps(obj, ensure_ascii=False) + "\n").encode("utf-8"))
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


# {"責務":{"start_caption":"説明文の配信サーバーを作る（起動はしない）"},
#  "引数":{"model_dir":"成果物のフォルダ","host":"127.0.0.1 だけ","port":"0 で空き"},
#  "戻り値":{"server":"HTTPServer"},"エラー":"ループバック以外・成果物の誤りは ValueError"}
def start_caption(model_dir, host="127.0.0.1", port=0):
    if host not in LOOPBACK:
        raise ValueError("配信はループバック（127.0.0.1）だけにしてください")
    return HTTPServer((host, port), make_caption_handler(model_dir))
