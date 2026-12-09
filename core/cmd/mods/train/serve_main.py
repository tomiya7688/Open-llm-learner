# 配信の起動口（U143）。N-gram か神経の成果物を、ループバックの一時または指定のポートで配信する。
# {"責務":{"module":"配信の引数を読み、N-gram または神経の配信サーバーを起動する小さな入口"},
#  "処理":["--kind・--model-dir・--port を読む（host は 127.0.0.1 に固定）","種類に応じて serve.start か serve_neural.start_neural を呼ぶ","起動した URL を一行の JSON で書き、serve_forever で待つ"],
#  "引数":{"argv":"コマンドライン引数（省略時は sys.argv）"},
#  "戻り値":{"exit":"0 は正常終了、2 は引数の誤り"},"副作用":{"通信":"ループバックのみ","標準出力":"起動した URL を一行書く"},
#  "エラー":"引数の誤り・成果物の誤りは終了コード 2 と理由を標準エラーへ書く"}
import argparse
import json
import sys

import serve
import serve_neural
import serve_package

HOST = "127.0.0.1"  # 配信は常にループバック（引数で変えられない）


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
    try:
        if args.kind == "ngram":
            srv = serve.start(args.model_dir, HOST, args.port)
        elif args.kind == "package":
            # パッケージは会話・画像生成・画像説明の役割をまとめて配る（U204）
            srv = serve_package.start_package(args.model_dir, HOST, args.port)
        else:
            srv = serve_neural.start_neural(args.model_dir, HOST, args.port)
    except (ValueError, OSError) as exc:
        print(f"起動できません: {exc}", file=sys.stderr)
        return 2
    path = "/package" if args.kind == "package" else "/generate"
    print(json.dumps({"url": f"http://{HOST}:{srv.server_address[1]}{path}"}), flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
