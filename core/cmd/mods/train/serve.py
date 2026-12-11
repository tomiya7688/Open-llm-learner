# 純正 Runtime の配信。ループバックの HTTP で、N-gram の生成を一字ずつ NDJSON で返す。
# {"責務":{"module":"POST /generate の要求を検査し、生成した字を段階的に返すループバックのサーバー"},
#  "処理":["要求（model_dir・prompt・max_new_tokens・seed）を検査する","成果物を読み、ngram.generate_iter で一字ずつ NDJSON に書く","最後に done の行を書く"],
#  "引数":{"host":"ループバックのアドレス（127.0.0.1 だけ）","port":"0 なら空きポート"},
#  "戻り値":{"server":"起動した HTTPServer"},"副作用":{"通信":"ループバックへの応答のみ"},
#  "エラー":"要求の誤りは 400 と JSON の理由、成果物の誤りも 400"}
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

import ngram
import stopping
import serve_common

LOOPBACK = {"127.0.0.1"}
MAX_BODY = serve_common.MAX_BODY  # 要求の上限は共通の定義に従う
MAX_NEW = 4096


# {"責務":{"parse_request":"配信の要求を検査して、生成に使う値の辞書を返す"},
#  "引数":{"req":"JSON を読んだ要求"},"戻り値":"検査した値の辞書","エラー":"形・範囲の誤りは ValueError"}
def parse_request(req):
    if not isinstance(req, dict):
        raise ValueError("要求は JSON のオブジェクトにしてください")
    model_dir = ngram.need(req, "model_dir")
    prompt = req.get("prompt")
    if not isinstance(prompt, str):
        raise ValueError("prompt は文字列で指定してください")
    n = req.get("max_new_tokens")
    if not isinstance(n, int) or isinstance(n, bool) or not (1 <= n <= MAX_NEW):
        raise ValueError(f"max_new_tokens は 1 から {MAX_NEW} の整数で指定してください")
    seed = req.get("seed", 0)
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError("seed は整数で指定してください")
    stop = stopping.check_stops(req.get("stop"))
    return {"model_dir": model_dir, "prompt": prompt, "max_new": n, "seed": seed, "stop": stop}


# {"責務":{"make_handler":"成果物を一つ読み、POST /generate を扱うハンドラの型を作る"},
#  "引数":{"model_dir":"N-gram の成果物のフォルダ"},"戻り値":"BaseHTTPRequestHandler の派生クラス",
#  "副作用":{"ファイル":"成果物を読む"},"エラー":"成果物が読めない場合は ValueError（起動の前に止める）"}
def make_handler(model_dir):
    table, order, k = ngram.ngram_load(ngram.need({"model_dir": model_dir}, "model_dir"))

    class Handler(BaseHTTPRequestHandler):
        # {"責務":{"do_POST":"/generate の要求を読み、字を一つずつ NDJSON で返す"},"引数":{},"戻り値":"なし","エラー":"誤りは 400 の JSON"}
        def do_POST(self):
            # 生成の枠を取れた要求だけ処理する（同時の要求は 429 で返す）
            with serve_common.slot() as got:
                if not got:
                    return self._error(429, "別の要求を処理中です。あとで送ってください")
                return self._handle_post()

        def _handle_post(self):
            if self.path != "/generate":
                return self._error(404, "POST /generate だけを受け付けます")
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                return self._error(400, "Content-Length が不正です")
            if not (0 < length <= MAX_BODY):
                return self._error(400, "要求の大きさが範囲外です")
            try:
                req = parse_request(json.loads(self.rfile.read(length).decode("utf-8")))
            except (ValueError, UnicodeDecodeError) as exc:
                return self._error(400, str(exc))
            prompt = req["prompt"].encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/x-ndjson")
            self.send_header("Connection", "close")
            self.end_headers()
            count = 0
            # 停止の文字列は UTF-8 のバイトの並びとして探す（1 バイトを 1 文字に写す latin-1 で照合する）
            stopper = stopping.StreamStopper([x.encode("utf-8").decode("latin-1") for x in req["stop"]])

            def write_bytes(text):
                nonlocal count
                for ch in text:
                    # 字は UTF-8 のバイトなので、途中の字を正しく作れるよう値はバイトのまま返す
                    line = {"i": count, "byte": ord(ch)}
                    self.wfile.write((json.dumps(line) + "\n").encode("utf-8"))
                    self.wfile.flush()
                    count += 1

            gen = ngram.generate_iter(table, prompt, order, k, req["max_new"], req["seed"])
            try:
                for b in gen:
                    # クライアントが切れたら生成を止める（U530）
                    if serve_common.client_gone(self.connection):
                        gen.close()
                        return
                    write_bytes(stopper.feed(chr(b)))
                    if stopper.done:
                        break
                write_bytes(stopper.finish())
            except OSError:  # 書込みの失敗も切断として止める
                gen.close()
                return
            self.wfile.write((json.dumps({"done": True, "tokens": count, "stopped": stopper.done})
                              + "\n").encode("utf-8"))

        # {"責務":{"_error":"誤りの JSON を返す"},"引数":{"status":"HTTP の状態","message":"理由"},"戻り値":"なし","副作用":{"通信":"応答を書く"}}
        def _error(self, status, message):
            body = json.dumps({"error": message}, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    return Handler


# {"責務":{"start":"ループバックのアドレスで配信サーバーを作る（起動はしない）"},
#  "引数":{"model_dir":"成果物のフォルダ","host":"127.0.0.1 だけ","port":"0 で空きポート"},
#  "戻り値":{"server":"HTTPServer（serve_forever で起動する）"},"エラー":"ループバック以外・成果物の誤りは ValueError"}
def start(model_dir, host="127.0.0.1", port=0):
    if host not in LOOPBACK:
        raise ValueError("配信はループバック（127.0.0.1）だけにしてください")
    return HTTPServer((host, port), make_handler(model_dir))
