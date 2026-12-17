#!/usr/bin/env python3
# TAH の資源プランの評価（設計書 3 節 H4、5 節の評価計画）。予算ごとに、資源プランが選んだ設定と手動の固定設定（窓 16、ビット 16/16）の検証損失を CPU で比べる。外部への通信はしない。ファイルへの書き出しは --out で受けた先だけ。標準ライブラリと torch だけを使い、GPU は使わない。
# 判断: モデルの次元は頭の数 × 頭の次元とする（引数に次元が無いため）
# 判断: 重みの量は、同じ語彙と配置のモデルのパラメータ数 × 4 バイト（32 ビット浮動小数）とする
# 判断: 予算は MB を 1024 × 1024 倍してバイトにする。既定の予算は 1, 4, 16, 64 MB（CPU の小さい実験で動く範囲）
# 判断: 学習は易しい順（easy_first）で行い、資源プランの窓は学習の窓に使う。ビットは学習に影響させない（量子化の模擬は行わない）ため、ビットの差は損失に現れない
# 判断: 文書は短く（先頭 64 文字）、文脈長は資源プランの入力にだけ使う。そのため窓の差は、文書より短い窓の時だけ損失に現れる
# 判断: 予算に入らない時（plan が ok を False にした時、または予算が重みより小さく plan が ValueError を送出した時）は、学習を省いて「予算外」と書く
# 判断: 既定の文脈長は 4096、頭 4、頭の次元 16、配置は "MMMW MMMW MMMG"（設計書 4.1 の既定配置）、シードは 0 と 1

import argparse
import json
import sys

from tah_experiment import (
    DEFAULT_CORPUS,
    build_vocab,
    check_seeds,
    load_corpus,
    run_condition,
    DEFAULT_STEPS,
)
from tah_layer_pattern import parse_pattern
from tah_model import TahLM
from tah_resource_plan import plan

FIXED_WINDOW = 16
FIXED_BITS = (16, 16)
BYTES_PER_PARAM = 4
DEFAULT_BUDGETS_MB = (1, 4, 16, 64)
DEFAULT_CONTEXT = 4096
DEFAULT_HEADS = 4
DEFAULT_HEAD_DIM = 16
DEFAULT_LAYERS = "MMMW MMMW MMMG"
DEFAULT_SEEDS = (0, 1)


# {"責務":{"_check_budgets":"予算の列が空でなく、どれも正の数であるか確かめる"},
#  "引数":{"budgets_mb":"予算（MB）の列"},
#  "戻り値":"なし（不正なら例外を送出する）",
#  "エラー":["列でない、または要素が数（bool を除く）でないときは TypeError","空の列、または 0 以下の要素があるときは ValueError"],
#  "副作用":"なし"}
def _check_budgets(budgets_mb):
    if not isinstance(budgets_mb, (list, tuple)):
        raise TypeError("budgets_mb は数の列（list または tuple）で指定してください")
    for mb in budgets_mb:
        if isinstance(mb, bool) or not isinstance(mb, (int, float)):
            raise TypeError("budgets_mb の各要素は数で指定してください")
    if len(budgets_mb) == 0:
        raise ValueError("budgets_mb が空です。少なくとも 1 つの予算を指定してください")
    for mb in budgets_mb:
        if mb <= 0:
            raise ValueError("予算は 0 より大きい数で指定してください")


# {"責務":{"_weight_bytes":"同じ語彙と配置のモデルの重みの量（バイト）を求める"},
#  "処理":["モデルを作ってパラメータ数を数える","パラメータ数に 1 つあたりのバイト数を掛ける"],
#  "引数":{"vocab":"語彙の大きさ","dim":"モデルの次元","heads":"頭の数","head_dim":"頭の次元","pattern":"層の配置の文字列"},
#  "戻り値":"重みの量（整数のバイト数）",
#  "副作用":"なし（学習はしない）",
#  "エラー":"TahLM の引数が不正なときは TahLM が例外を送出する"}
def _weight_bytes(vocab, dim, heads, head_dim, pattern):
    model = TahLM(vocab, dim, heads, head_dim, pattern, FIXED_WINDOW)
    return model.num_parameters() * BYTES_PER_PARAM


# {"責務":{"_mean_loss":"易しい順で学習し、各シードの検証損失の平均を返す"},
#  "処理":["各シードで run_condition を easy_first として実行する","検証損失を集めて平均する"],
#  "引数":{"texts":"文字列の列","window":"W 層の窓の大きさ","seeds":"シードの列","steps":"学習のステップ数","dim":"モデルの次元","heads":"頭の数","head_dim":"頭の次元","pattern":"層の配置の文字列"},
#  "戻り値":"検証損失の平均（浮動小数点数）",
#  "副作用":"torch の乱数シードを設定する",
#  "エラー":"run_condition と同じ例外を送出する"}
def _mean_loss(texts, window, seeds, steps, dim, heads, head_dim, pattern):
    total = 0.0
    for seed in seeds:
        result = run_condition(texts, "easy_first", seed, steps, dim, heads, head_dim, pattern, window)
        total += result["final_val_loss"]
    return total / len(seeds)


# {"責務":{"_out_of_budget":"予算に入らない行を作る（学習はしない）"},
#  "引数":{"mb":"予算（MB）","reason":"予算外と判断した理由"},
#  "戻り値":"予算外の行の辞書",
#  "副作用":"なし"}
def _out_of_budget(mb, reason):
    return {
        "budget_mb": mb,
        "status": "予算外",
        "reason": reason,
        "window": None,
        "key_bits": None,
        "value_bits": None,
        "predicted_bytes": None,
        "planned_val_loss": None,
        "fixed_val_loss": None,
        "difference": None,
    }


# {"責務":{"run_plan_eval":"予算ごとに資源プランの設定と固定の設定の検証損失を比べ、表（行の列）を返す"},
#  "処理":["シードと予算を確かめ、配置を解析して重みの量を求める","予算ごとに plan を呼び、予算に入らない行は予算外として学習を省く","入る行は、plan の窓で学習した損失と、固定の窓 16 で学習した損失を平均する","行に差（資源プラン − 固定）を入れる"],
#  "引数":{"texts":"文字列の列（2 件以上）","budgets_mb":"予算（MB）の列","context":"最大の文脈長（資源プランの入力）","layers":"層の配置の文字列","heads":"頭の数","head_dim":"頭の次元","seeds":"シードの列","steps":"学習のステップ数"},
#  "戻り値":"行の列（予算の数と同じ件数）。各行は budget_mb・status（実行または予算外）・window・key_bits・value_bits・predicted_bytes・planned_val_loss・fixed_val_loss・difference・reason",
#  "副作用":"torch の乱数シードを設定する",
#  "エラー":["予算・シードの型や値が不正なときは TypeError または ValueError","配置が不正なときは parse_pattern が例外を送出する"],
#  "補足":["plan が ValueError を送出する（予算が重みより小さい）時も予算外として扱う"]}
def run_plan_eval(texts, budgets_mb, context, layers, heads, head_dim, seeds, steps):
    check_seeds(seeds)
    _check_budgets(budgets_mb)
    kinds = parse_pattern(layers)["layers"]

    dim = heads * head_dim
    vocab = len(build_vocab(texts))
    weight_bytes = _weight_bytes(vocab, dim, heads, head_dim, layers)

    rows = []
    for mb in budgets_mb:
        budget_bytes = int(mb * 1024 * 1024)
        try:
            choice = plan(budget_bytes, context, kinds, heads, head_dim, weight_bytes)
        except ValueError as error:
            rows.append(_out_of_budget(mb, str(error)))
            continue
        if not choice["ok"]:
            rows.append(_out_of_budget(mb, choice["reason"]))
            continue

        planned = _mean_loss(texts, choice["window"], seeds, steps, dim, heads, head_dim, layers)
        fixed = _mean_loss(texts, FIXED_WINDOW, seeds, steps, dim, heads, head_dim, layers)
        rows.append({
            "budget_mb": mb,
            "status": "実行",
            "reason": choice["reason"],
            "window": choice["window"],
            "key_bits": choice["key_bits"],
            "value_bits": choice["value_bits"],
            "predicted_bytes": choice["predicted_bytes"],
            "planned_val_loss": planned,
            "fixed_val_loss": fixed,
            "difference": planned - fixed,
        })
    return rows


# {"責務":{"_parse_budgets":"カンマ区切りの予算（MB）の文字列を数の列にする"},
#  "引数":{"text":"例 \"1,4,16\""},
#  "戻り値":"数の列（list）",
#  "エラー":"数に直せない要素や空のときは ValueError を送出する"}
def _parse_budgets(text):
    budgets = [float(part) for part in text.split(",") if part.strip() != ""]
    if not budgets:
        raise ValueError("budgets-mb は 1 つ以上の数を指定してください")
    return budgets


# {"責務":{"_parse_seeds":"カンマ区切りの文字列をシードの整数の列にする"},
#  "引数":{"text":"例 \"0,1,2\""},
#  "戻り値":"整数の列（list）",
#  "エラー":"整数に直せない要素や空のときは ValueError を送出する"}
def _parse_seeds(text):
    seeds = [int(part) for part in text.split(",") if part.strip() != ""]
    if not seeds:
        raise ValueError("seeds は 1 つ以上の整数を指定してください")
    return seeds


# {"責務":{"build_parser":"main が受け付けるコマンド引数の定義を作る"},
#  "処理":["--out（既定は標準出力）、--seeds、--steps を定義する","予算・文脈長・頭・配置・文書の入力を定義する"],
#  "引数":"なし",
#  "戻り値":"argparse.ArgumentParser",
#  "副作用":"なし"}
def build_parser():
    parser = argparse.ArgumentParser(description="TAH の資源プランと固定設定を予算ごとに比べる CPU 評価")
    parser.add_argument("--out", default=None, help="結果の JSON を書き出すファイル（省略時は標準出力）")
    parser.add_argument("--seeds", type=_parse_seeds, default=list(DEFAULT_SEEDS), help="カンマ区切りのシード（既定 0,1）")
    parser.add_argument("--steps", type=int, default=DEFAULT_STEPS, help="学習のステップ数")
    parser.add_argument("--budgets-mb", type=_parse_budgets, default=list(DEFAULT_BUDGETS_MB), help="カンマ区切りの予算（MB）")
    parser.add_argument("--context", type=int, default=DEFAULT_CONTEXT, help="最大の文脈長（資源プランの入力）")
    parser.add_argument("--layers", default=DEFAULT_LAYERS, help="層の配置（例 \"MMMW MMMG\"）")
    parser.add_argument("--heads", type=int, default=DEFAULT_HEADS, help="頭の数")
    parser.add_argument("--head-dim", type=int, default=DEFAULT_HEAD_DIM, help="頭の次元")
    parser.add_argument("--corpus", default=None, help="読み込む文書のファイル（1 行 1 文書。省略時は既定の文書）")
    return parser


# {"責務":{"main":"コマンド引数を読み、予算ごとの比較表を JSON にする"},
#  "処理":["引数を読む","文書を既定またはファイルから用意する","run_plan_eval で予算ごとの行を求める","設定と行を一つの辞書にまとめ、JSON にする","--out があればそのファイルに書き、無ければ標準出力に出す"],
#  "引数":{"argv":"コマンド引数の列（sys.argv[1:] の形）"},
#  "戻り値":"書き出した内容の辞書（設定と行）",
#  "副作用":"--out で指定されたファイルに書く。指定が無ければ標準出力に書く",
#  "エラー":"引数や文書が不正なときは argparse または各関数が例外を送出する"}
def main(argv):
    args = build_parser().parse_args(argv)
    texts = load_corpus(args.corpus) if args.corpus else list(DEFAULT_CORPUS)

    rows = run_plan_eval(
        texts, args.budgets_mb, args.context, args.layers,
        args.heads, args.head_dim, args.seeds, args.steps,
    )
    payload = {
        "設定": {
            "seeds": args.seeds, "steps": args.steps, "context": args.context,
            "layers": args.layers, "heads": args.heads, "head_dim": args.head_dim,
            "固定の窓": FIXED_WINDOW, "固定のビット": list(FIXED_BITS), "文書数": len(texts),
        },
        "表": rows,
    }

    text = json.dumps(payload, ensure_ascii=False, indent=2)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text + "\n")
    else:
        print(text)
    return payload


if __name__ == "__main__":
    main(sys.argv[1:])
