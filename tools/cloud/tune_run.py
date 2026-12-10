#!/usr/bin/env python3
# 学習率の探索を設定ファイル（JSON）から実行し、結果の表を読める形で出す（U263）。
# {"責務":{"module":"設定ファイルを読み、trainer の lr_search を呼んで、表と最良の学習率を表示する"},
#  "処理":["設定ファイルを読み、op を lr_search にする","trainer.py へ標準入力で渡す","結果の表と最良の学習率を表示する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"設定の out_dir の下に候補ごとの成果物を書く"}}
import json
import subprocess
import sys
from pathlib import Path

TRAINER = Path(__file__).resolve().parents[2] / "core" / "cmd" / "mods" / "train" / "trainer.py"
REQUIRED = ("dataset", "out_dir", "lrs")


def load_settings(path):
    # {"責務":{"load_settings":"設定ファイルを読み、必須の鍵を確かめる"},"引数":{"path":"設定ファイル（JSON）"},"戻り値":{"req":"lr_search の要求"},"エラー":{"ValueError":"JSON が辞書でない、または必須の鍵が無い時"}}
    with open(path, encoding="utf-8") as f:
        req = json.load(f)
    if not isinstance(req, dict):
        raise ValueError("設定は JSON のオブジェクトにしてください")
    missing = [k for k in REQUIRED if k not in req]
    if missing:
        raise ValueError(f"設定に必要な鍵がありません: {', '.join(missing)}")
    return {**req, "op": "lr_search"}


def run(req):
    # {"責務":{"run":"lr_search の要求を trainer.py に渡し、結果を返す"},"引数":{"req":"要求"},"戻り値":{"result":"trainer の結果（辞書）"},"エラー":{"RuntimeError":"trainer が失敗した時（標準エラーを含む）"}}
    proc = subprocess.run([sys.executable, str(TRAINER)], input=json.dumps(req), capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or "学習率の探索が失敗しました")
    for line in proc.stdout.splitlines():
        if line.startswith("RESULT: "):
            return json.loads(line[len("RESULT: "):])
    raise RuntimeError("結果が返りませんでした")


def format_table(result):
    # {"責務":{"format_table":"結果の表を人が読める文字列にする"},"引数":{"result":"lr_search の結果"},"戻り値":{"text":"表と最良の学習率の文字列"}}
    lines = [f"{'lr':>10} {'valid_loss':>12} {'perplexity':>12} {'steps':>7}  打ち切り"]
    for row in result["table"]:
        lines.append(f"{row['lr']:>10g} {row['valid_loss']:>12.5f} {row['perplexity']:>12.3f} "
                     f"{row.get('steps_trained', ''):>7}  {'はい' if row.get('stopped_early') else ''}")
    lines.append(f"最良の学習率: {result['best_lr']:g}  成果物: {result['best_dir']}")
    return "\n".join(lines)


def main(argv):
    # {"責務":{"main":"設定ファイルを読み、探索を実行して表を表示する"},"引数":{"argv":"設定ファイルのパス（1 つ）"},"戻り値":{"code":"終了コード（0 は成功、2 は入力の誤り）"}}
    if len(argv) != 2:
        print("使い方: tune_run.py 設定.json", file=sys.stderr)
        return 2
    try:
        req = load_settings(argv[1])
        result = run(req)
    except (ValueError, OSError, RuntimeError) as exc:
        print(f"エラー: {exc}", file=sys.stderr)
        return 2
    print(format_table(result))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
