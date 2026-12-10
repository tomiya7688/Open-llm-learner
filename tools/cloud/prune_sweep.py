#!/usr/bin/env python3
# 枝刈りの割合ごとの計測（U294）。割合ごとに、密な保存と疎な保存の大きさと、検証の損失の差を表にする。
# {"責務":{"module":"成果物と検証データから、枝刈りの割合を変えて大きさと損失の差を測り、表にする"},
#  "処理":["割合の列を検査する","割合ごとに密と疎の派生を作り、大きさと損失の差を記録する","表を表示し、JSON で残す"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"out_dir の下に派生と結果の JSON を書く"}}
import argparse
import json
import os
import sys

MODULE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "core", "cmd", "mods", "train")
sys.path.insert(0, os.path.abspath(MODULE_DIR))

MAX_RATIOS = 8


def sweep(model_dir, dataset, out_dir, ratios):
    # {"責務":{"sweep":"割合ごとに密と疎の枝刈りを作り、大きさと損失の差を返す"},"処理":["割合を検査する","割合ごとに prune を密と疎で実行する"],"引数":{"model_dir":"成果物","dataset":"検証データ","out_dir":"派生の出力先","ratios":"割合の列"},"戻り値":{"rows":"割合ごとの記録の列"},"エラー":{"ValueError":"割合の列が不正な時"}}
    import prune
    if not isinstance(ratios, list) or not 1 <= len(ratios) <= MAX_RATIOS:
        raise ValueError(f"ratios は 1 から {MAX_RATIOS} 個の数の列にしてください")
    rows = []
    for r in ratios:
        dense = prune.prune({"model_dir": model_dir, "out_dir": os.path.join(out_dir, f"dense-{r:g}"),
                             "ratio": r, "dataset": dataset})
        sparse = prune.prune({"model_dir": model_dir, "out_dir": os.path.join(out_dir, f"sparse-{r:g}"),
                              "ratio": r, "dataset": dataset, "sparse": True})
        rows.append({"ratio": r, "zero_fraction": dense["zero_fraction"],
                     "dense_bytes": dense["weights_bytes"], "sparse_bytes": sparse["weights_bytes"],
                     "loss_delta": dense.get("loss_delta")})
    return rows


def format_rows(rows):
    # {"責務":{"format_rows":"計測の記録を表の文字列にする"},"引数":{"rows":"割合ごとの記録"},"戻り値":{"text":"表の文字列"}}
    lines = [f"{'割合':>6} {'0の割合':>8} {'密(B)':>12} {'疎(B)':>12} {'損失の差':>10}"]
    for row in rows:
        delta = "" if row["loss_delta"] is None else f"{row['loss_delta']:+.5f}"
        lines.append(f"{row['ratio']:>6g} {row['zero_fraction']:>8.3f} {row['dense_bytes']:>12} "
                     f"{row['sparse_bytes']:>12} {delta:>10}")
    return "\n".join(lines)


def main(argv):
    # {"責務":{"main":"引数を読み、計測を実行して表と JSON を出す"},"引数":{"argv":"コマンドライン引数"},"戻り値":{"code":"終了コード（0 は成功、2 は入力の誤り）"}}
    parser = argparse.ArgumentParser(description="枝刈りの割合ごとの大きさと損失の差を測る")
    parser.add_argument("model_dir")
    parser.add_argument("dataset")
    parser.add_argument("out_dir")
    parser.add_argument("--ratios", default="0.1,0.3,0.5", help="割合のカンマ区切り")
    args = parser.parse_args(argv[1:])
    try:
        ratios = [float(x) for x in args.ratios.split(",")]
        rows = sweep(args.model_dir, args.dataset, args.out_dir, ratios)
    except (ValueError, OSError) as exc:
        print(f"エラー: {exc}", file=sys.stderr)
        return 2
    os.makedirs(args.out_dir, exist_ok=True)
    with open(os.path.join(args.out_dir, "sweep.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)
    print(format_rows(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
