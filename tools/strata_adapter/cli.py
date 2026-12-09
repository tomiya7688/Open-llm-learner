"""導入機の入口コマンド（標準ライブラリのみ）。

使い方:
  python3 cli.py status [--url URL]                       # Strataの起動確認と、モデル一覧
  python3 cli.py chat "質問" [--url URL] [--max-tokens N]  # 生成結果を表示
  python3 cli.py preset-install PRESET.json --dest DIR [--download]

APIキーは環境変数 STRATA_API_KEY から読む。ファイルには保存しない。
設計: docs/design/strata-runtime-adapter.md
"""

import argparse
import json
import os
import sys

import preset_install
import registry
from strata_client import DEFAULT_BASE_URL, DEFAULT_TIMEOUT, ContextTooLong, StrataClient, StrataError, StrataUnavailable, capabilities, endpoint_warnings


# {"責務":{"make_client":"接続先と任意のAPIキーからクライアントを作り、外部接続の警告を表示する"},
#  "処理":["環境変数からAPIキーを読む","接続先の警告を標準エラーへ出す","クライアントを返す"],
#  "引数":{"url":"接続先URL"},"戻り値":{"client":"StrataClient"}}
def make_client(url, timeout=DEFAULT_TIMEOUT):
    for w in endpoint_warnings(url):
        print(f"警告: {w}", file=sys.stderr)
    return StrataClient(url, timeout=timeout, api_key=os.environ.get("STRATA_API_KEY") or None)


# {"責務":{"cmd_status":"Strataの起動状態と利用可能なモデルを表示する"},
#  "処理":["健康確認を行う","モデル一覧を表示する"],
#  "引数":{"args":"解析済みの引数"},"戻り値":{"code":"終了コード"}}
def cmd_status(args):
    client = make_client(args.url, args.timeout)
    try:
        health = client.health()
        models = client.list_models()
    except StrataUnavailable as e:
        print(f"エラー: {e}", file=sys.stderr)
        return 1
    except StrataError as e:
        print(f"エラー: {e}", file=sys.stderr)
        return 1
    print(f"状態: {health}")
    for m in models:
        print(f"モデル: {m.get('id', '(id なし)')}")
    return 0


# {"責務":{"cmd_chat":"メッセージを送り、生成された本文を表示する"},
#  "処理":["クライアントを作る","チャットを送る","本文を表示する"],
#  "引数":{"args":"解析済みの引数"},"戻り値":{"code":"終了コード"}}
def cmd_chat(args):
    client = make_client(args.url, args.timeout)
    try:
        text = client.chat([{"role": "user", "content": args.message}], max_tokens=args.max_tokens)
    except ContextTooLong as e:
        # 送る前に止めた。Strataには何も送られていない
        print(f"エラー（送信していません）: {e}", file=sys.stderr)
        return 1
    except (StrataUnavailable, StrataError) as e:
        print(f"エラー: {e}", file=sys.stderr)
        return 1
    if not text.strip():
        # 推論モデルは、思考に上限を使い切ると本文が空になる
        print("本文が空でした。思考に出力の上限を使い切った可能性があります。--max-tokens を大きくして再試行してください。", file=sys.stderr)
        return 1
    print(text)
    return 0


# {"責務":{"cmd_preset_install":"プリセットのインストール補助へ引数を渡す"},
#  "処理":["preset_installのmainへ引数を渡す"],
#  "引数":{"args":"解析済みの引数"},"戻り値":{"code":"終了コード"}}
def cmd_preset_install(args):
    rest = [args.preset, "--dest", args.dest] + (["--download"] if args.download else [])
    return preset_install.main(rest)


# {"責務":{"main":"サブコマンドを振り分ける"},
#  "処理":["引数を解析する","サブコマンドに応じた処理を呼ぶ"],
#  "引数":{"argv":"コマンドライン引数"},"戻り値":{"code":"終了コード"}}
# {"責務":{"cmd_capabilities":"導入機の能力の一覧を JSON で標準出力に書く（接続は行わない）"},
#  "処理":["能力の一覧を取る","JSON として書く"],
#  "引数":{"args":"（未使用）"},"戻り値":{"code":"0（成功）"}}
def cmd_capabilities(args):
    print(json.dumps(capabilities(), ensure_ascii=False, indent=2))
    return 0


# {"責務":{"cmd_register_model":"Strata のモデルを登録簿に加え、登録後の一覧を表示する"},
#  "処理":["Strata に接続する","登録簿に加える","一覧を表示する"],
#  "引数":{"args":"model_id・registry・url・timeout"},"戻り値":{"code":"0（成功）・1（失敗）"}}
def cmd_register_model(args):
    client = make_client(args.url, args.timeout)
    try:
        res = registry.register_model(client, args.model_id, args.registry)
    except (StrataUnavailable, StrataError, ValueError) as e:
        print(f"登録できませんでした: {e}", file=sys.stderr)
        return 1
    print("登録済みのモデル: " + ", ".join(res["models"]))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Strata導入機")
    sub = parser.add_subparsers(dest="command", required=True)

    p_status = sub.add_parser("status", help="Strataの起動確認とモデル一覧")
    p_status.add_argument("--url", default=DEFAULT_BASE_URL)
    p_status.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT)
    p_status.set_defaults(func=cmd_status)

    p_chat = sub.add_parser("chat", help="Strataに質問して生成結果を表示")
    p_chat.add_argument("message")
    p_chat.add_argument("--url", default=DEFAULT_BASE_URL)
    p_chat.add_argument("--max-tokens", type=int, default=None)
    p_chat.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT)
    p_chat.set_defaults(func=cmd_chat)

    p_pi = sub.add_parser("preset-install", help="プリセットの基底モデルを取得（既定は計画の表示のみ）")
    p_pi.add_argument("preset")
    p_pi.add_argument("--dest", required=True)
    p_pi.add_argument("--download", action="store_true")
    p_pi.set_defaults(func=cmd_preset_install)

    p_reg = sub.add_parser("register-model", help="Strata が公開しているモデルを登録簿に加える")
    p_reg.add_argument("model_id")
    p_reg.add_argument("--registry", required=True)
    p_reg.add_argument("--url", default=DEFAULT_BASE_URL)
    p_reg.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT)
    p_reg.set_defaults(func=cmd_register_model)

    p_cap = sub.add_parser("capabilities", help="導入機が提供する能力の一覧を JSON で表示")
    p_cap.set_defaults(func=cmd_capabilities)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
