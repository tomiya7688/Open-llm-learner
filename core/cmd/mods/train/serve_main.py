# 配信の起動口（U143）。N-gram か神経の成果物を、ループバックの一時または指定のポートで配信する。
# {"責務":{"module":"配信の引数を読み、N-gram または神経の配信サーバーを起動する小さな入口"},
#  "処理":["--kind・--model-dir・--port を読む（host は設定 OLL_SERVE_HOST、既定 127.0.0.1。外部は OLL_SERVE_ALLOW_REMOTE=true と OLL_SERVE_TOKEN が必要）","種類に応じて serve.start か serve_neural.start_neural を呼ぶ","起動した URL を一行の JSON で書き、serve_forever で待つ"],
#  "引数":{"argv":"コマンドライン引数（省略時は sys.argv）"},
#  "戻り値":{"exit":"0 は正常終了、2 は引数の誤り"},"副作用":{"通信":"ループバックのみ","標準出力":"起動した URL を一行書く"},
#  "エラー":"引数の誤り・成果物の誤りは終了コード 2 と理由を標準エラーへ書く"}
import argparse
import hmac
import json
import os
import sys
from http.server import HTTPServer

import serve
import serve_neural
import serve_package

HOST = "127.0.0.1"  # 既定の配信先はループバック
TOKEN_ENV = "OLL_SERVE_TOKEN"  # トークンは環境変数（設定の値）から受け取る。保存もログ出力もしない
HOST_ENV = "OLL_SERVE_HOST"  # 待ち受けるアドレスの設定（既定は 127.0.0.1）
REMOTE_ENV = "OLL_SERVE_ALLOW_REMOTE"  # "true" の時だけ外部のアドレスを許す
MIN_TOKEN = 16  # トークンの最短の文字数


# {"責務":{"check_bind":"待ち受け先とトークンの組み合わせを検査する"},
#  "処理":["ループバックなら通す","それ以外は allow_remote が true かを確かめる","トークンが 16 文字以上かを確かめる"],
#  "引数":{"host":"待ち受けるアドレス","allow_remote":"外部のアドレスを許すか","token":"認証トークン（無ければ None）"},
#  "戻り値":[],"エラー":{"ValueError":"外部バインドで allow_remote が無い、またはトークンが無い・16 文字未満"}}
def check_bind(host, allow_remote=False, token=None):
    if host == HOST:
        return
    if allow_remote is not True:
        raise ValueError("外部のアドレスで待ち受けるには allow_remote が必要です")
    if not isinstance(token, str) or len(token) < MIN_TOKEN:
        raise ValueError(f"外部のアドレスで待ち受けるには {MIN_TOKEN} 文字以上のトークンが必要です")


# {"責務":{"token_ok":"Authorization ヘッダの Bearer トークンを定数時間で照合する"},
#  "引数":{"header":"Authorization ヘッダの値（無ければ None）","token":"設定のトークン"},
#  "戻り値":{"ok":"一致すれば True"},"補足":["hmac.compare_digest を使う"]}
def token_ok(header, token):
    if not isinstance(header, str) or not header.startswith("Bearer "):
        return False
    return hmac.compare_digest(header[7:].encode("utf-8"), token.encode("utf-8"))


# {"責務":{"with_auth":"既存の要求処理に、トークンの検査を一箇所足した派生クラスを返す"},
#  "引数":{"base":"既存の要求処理クラス","token":"設定のトークン"},"戻り値":"認証付きの要求処理クラス",
#  "補足":["トークンが無い・違う時は 401 を返し、元の処理は呼ばない"]}
def with_auth(base, token):
    class AuthHandler(base):
        # {"責務":{"do_POST":"認証を確かめてから元の do_POST へ渡す"},"引数":{},"戻り値":"なし","エラー":"認証の失敗は 401"}
        def do_POST(self):
            if not token_ok(self.headers.get("Authorization"), token):
                body = json.dumps({"error": "認証が必要です"}, ensure_ascii=False).encode("utf-8")
                self.send_response(401)
                self.send_header("WWW-Authenticate", "Bearer")
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Connection", "close")
                self.end_headers()
                self.wfile.write(body)
                self.close_connection = True
                return
            return super().do_POST()

    return AuthHandler


# {"責務":{"build_server":"検査と認証を足した配信サーバーを作る（起動はしない）"},
#  "処理":["check_bind で組み合わせを検査する","既存の start で成果物を読み込んだ一時サーバーから要求処理を取る","トークンがあれば認証を足し、指定のアドレスで HTTPServer を作る"],
#  "引数":{"kind":"ngram・neural・package","model_dir":"成果物のフォルダ","host":"待ち受けるアドレス","port":"ポート","allow_remote":"外部を許すか","token":"認証トークン（無ければ None）"},
#  "戻り値":{"server":"HTTPServer"},"副作用":{"通信":"ポートを開く"},"エラー":{"ValueError":"組み合わせ・成果物の誤り","OSError":"ポートを開けない"}}
def build_server(kind, model_dir, host=HOST, port=0, allow_remote=False, token=None):
    check_bind(host, allow_remote, token)
    if token is not None and (not isinstance(token, str) or len(token) < MIN_TOKEN):
        raise ValueError(f"トークンは {MIN_TOKEN} 文字以上にしてください")
    starter = {"ngram": serve.start, "package": serve_package.start_package, "neural": serve_neural.start_neural}[kind]
    if host == HOST and token is None:
        return starter(model_dir, HOST, port)
    # 成果物の読込みは既存の start（ループバック固定）に任せ、要求処理だけを借りる
    tmp = starter(model_dir, HOST, 0)
    handler = tmp.RequestHandlerClass
    tmp.server_close()
    if token is not None:
        handler = with_auth(handler, token)
    return HTTPServer((host, port), handler)


# {"責務":{"build_parser":"起動口の引数の定義を作る"},"引数":{},"戻り値":"argparse.ArgumentParser","エラー":"なし"}
def build_parser():
    p = argparse.ArgumentParser(description="純正 Runtime の配信（ループバックだけ）")
    p.add_argument("--kind", choices=["ngram", "neural", "package"], required=True, help="成果物の種類")
    p.add_argument("--model-dir", required=True, help="成果物のフォルダ")
    p.add_argument("--port", type=int, default=0, help="ポート（0 で空き）")
    return p


# {"責務":{"main":"引数を読み、配信サーバーを起動して待つ"},"引数":{"argv":"引数の一覧（省略時は sys.argv[1:]）"},
#  "戻り値":"終了コード（0 または 2）","副作用":{"通信":"ループバックで待ち受ける"},"エラー":"成果物や引数の誤りは 2"}
def main(argv=None):
    args = build_parser().parse_args(argv)
    if not (0 <= args.port <= 65535):
        print("port は 0 から 65535 の整数にしてください", file=sys.stderr)
        return 2
    host = os.environ.get(HOST_ENV) or HOST
    allow_remote = os.environ.get(REMOTE_ENV, "").lower() == "true"
    try:
        # トークンは環境変数からだけ受け取る（引数・ファイル・ログには出さない）
        srv = build_server(args.kind, args.model_dir, host, args.port, allow_remote, os.environ.get(TOKEN_ENV) or None)
    except (ValueError, OSError) as exc:
        print(f"起動できません: {exc}", file=sys.stderr)
        return 2
    path = "/package" if args.kind == "package" else "/generate"
    print(json.dumps({"url": f"http://{host}:{srv.server_address[1]}{path}"}), flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
