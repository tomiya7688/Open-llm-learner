# 神経の成果物（transformer・lstm・gru）の配信。純正 Runtime の逐次生成（runtime_generate_stream）と同じ規則で、
# 生成の字の差分をループバックの NDJSON で返す。N-gram の配信（serve.py）と同じ応答の形にする。
# {"責務":{"module":"神経の成果物を照合してから、生成した差分を字ごとに NDJSON で返すループバックのサーバー"},
#  "処理":["起動時に成果物を照合する（manifest の sha256）","POST /generate の要求を検査し、_generate_core の on_token で差分を書く","最後に done の行を書く"],
#  "引数":{"model_dir":"神経の成果物のフォルダ","host":"127.0.0.1 だけ","port":"0 なら空き"},
#  "戻り値":{"server":"HTTPServer"},"副作用":{"通信":"ループバックへの応答のみ"},
#  "エラー":"照合の失敗・要求の誤りは INVALID_INPUT 相当（起動時は ValueError、要求は 400）"}
import codecs
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

import serve
import serve_common
import stopping

LOOPBACK = {"127.0.0.1"}


# {"責務":{"make_neural_handler":"神経の成果物を照合してから、配信のハンドラの型を作る"},
#  "引数":{"model_dir":"神経の成果物のフォルダ"},"戻り値":"BaseHTTPRequestHandler の派生クラス",
#  "副作用":{"ファイル":"manifest を照合するために読む"},"エラー":"照合の失敗は ValueError"}
def make_neural_handler(model_dir):
    import trainer  # 神経の学習 MOD は重いため、配信を作る時だけ読み込む
    trainer.verify_manifest(model_dir)

    class Handler(BaseHTTPRequestHandler):
        # {"責務":{"do_POST":"/generate の要求を読み、生成の字の差分を NDJSON で返す"},"引数":{},"戻り値":"なし","エラー":"誤りは 400 の JSON"}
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
            if not (0 < length <= serve.MAX_BODY):
                return self._error(400, "要求の大きさが範囲外です")
            try:
                body = json.loads(self.rfile.read(length).decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                return self._error(400, "要求は JSON にしてください")
            if not isinstance(body, dict):
                return self._error(400, "要求は JSON のオブジェクトにしてください")
            req = dict(body, model_dir=model_dir, device=body.get("device", "cpu"))
            dec = codecs.getincrementaldecoder("utf-8")(errors="replace")
            state = {"prev": b"", "count": 0, "started": False}

            def start_stream():
                # 最初の字が出るまで（検査の誤りを 400 で返せるように）ヘッダを送らない
                if not state["started"]:
                    state["started"] = True
                    self.send_response(200)
                    self.send_header("Content-Type", "application/x-ndjson")
                    self.send_header("Connection", "close")
                    self.end_headers()

            def write_line(obj):
                start_stream()
                self.wfile.write((json.dumps(obj, ensure_ascii=False) + "\n").encode("utf-8"))
                self.wfile.flush()

            # 停止の文字列は、見出しを送る前に検査する（誤りは 400 で返す）
            try:
                stopper = stopping.StreamStopper(stopping.check_stops(body.get("stop")))
            except ValueError as exc:
                return self._error(400, str(exc))

            def on_token(ids, prompt_len, merges):
                # クライアントが切れたら生成を止める（U530）
                if serve_common.client_gone(self.connection):
                    state["gone"] = True
                    raise stopping.StopGeneration()
                cont = ids[prompt_len:]
                cur = trainer.decode_bpe(cont, merges)
                text = dec.decode(cur[len(state["prev"]):])
                state["prev"] = cur
                out = stopper.feed(text)
                if out:
                    write_line({"i": state["count"], "text": out})
                    state["count"] += 1
                if stopper.done:
                    # 停止の文字列を見つけたら、生成を止める
                    raise stopping.StopGeneration()

            try:
                trainer._generate_core(req, on_token=on_token)
            except stopping.StopGeneration:
                if state.get("gone"):
                    return  # 切れた接続には何も書かない
            except OSError:  # 書込みの失敗も切断として止める
                return
            except ValueError as exc:
                if not state["started"]:
                    return self._error(400, str(exc))
                return write_line({"error": str(exc)})
            # 停止で終わった時は、残りの字と UTF-8 の端を返さない（停止の手前までが答え）
            rest = stopper.finish() + ("" if stopper.done else dec.decode(b"", final=True))
            if rest:
                write_line({"i": state["count"], "text": rest})
                state["count"] += 1
            write_line({"done": True, "tokens": state["count"], "stopped": stopper.done})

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


# {"責務":{"start_neural":"神経の成果物のループバック配信サーバーを作る（起動はしない）"},
#  "引数":{"model_dir":"成果物のフォルダ","host":"127.0.0.1 だけ","port":"0 で空き"},
#  "戻り値":{"server":"HTTPServer"},"エラー":"ループバック以外・照合の失敗は ValueError"}
def start_neural(model_dir, host="127.0.0.1", port=0):
    if host not in LOOPBACK:
        raise ValueError("配信はループバック（127.0.0.1）だけにしてください")
    return HTTPServer((host, port), make_neural_handler(model_dir))
