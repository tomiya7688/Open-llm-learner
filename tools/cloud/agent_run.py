#!/usr/bin/env python3
# エージェントの周辺スクリプト（U285）。利用者の設定ファイル（JSON）から道具と目標を読み、実行し、行動の記録と結果を表示する。
# {"責務":{"module":"設定ファイルを agent_config.run_config に渡して実行し、結果を人が読める形で表示する"},
#  "処理":["設定ファイルのパスを受け取る","run_config を呼び、log を指定されていれば記録を書く","答えと状態、行動の数を表示する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"--log を指定した時だけ記録を書く"}}
import argparse
import os
import sys

MODULE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "core", "cmd", "mods", "train")
sys.path.insert(0, os.path.abspath(MODULE_DIR))


def main(argv):
    # {"責務":{"main":"引数を読み、設定ファイルからエージェントを実行して結果を表示する"},"引数":{"argv":"コマンドライン引数の列"},"戻り値":{"code":"終了コード（0 は完了、1 は実行の失敗、2 は入力の誤り）"}}
    parser = argparse.ArgumentParser(description="設定ファイルからエージェントを実行する")
    parser.add_argument("config", help="設定ファイル（JSON）")
    parser.add_argument("--log", help="行動の記録（JSONL）の出力先", default=None)
    args = parser.parse_args(argv[1:])
    import agent_config
    try:
        result = agent_config.run_config(args.config, args.log)
    except (ValueError, OSError) as exc:
        print(f"エラー: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # 実行中の失敗は利用者へ種類だけ返す
        print(f"実行に失敗しました（{type(exc).__name__}）", file=sys.stderr)
        return 1
    print(f"状態: {result['status']}")
    print(f"行動の数: {len(result['steps'])}")
    if result["answer"] is not None:
        print(f"答え: {result['answer']}")
    if args.log:
        print(f"記録: {args.log}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
