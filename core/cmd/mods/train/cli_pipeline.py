# CLI から学習・パッケージ化・配信を一つのコマンドで順に実行する入口（W6）。既存の op を手順の実行器（pipeline）で順に呼ぶだけで、学習の処理は作らない。
# {"責務":{"module":"train-all の引数から、学習（ngram_train）・パッケージ化（package_build）・配信（runtime_export、任意）の手順を作り、既存の pipeline_run で順に実行する"},
#  "処理":["引数の形を確かめ、不正なら日本語で標準エラーへ出して終了コード 2 を返す","手順を組み立てる（配信は --export-target がある時だけ足す）","trainer.pipeline_run_op に渡し、各手順の結果を標準出力に JSON 1 行で出す","どこかの手順が失敗したら、その場所を報告して終了コード 1 を返す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"学習・パッケージ・配信の op の副作用に従う（この入口は書かない）"},
#  "補足":["serve_main の起動口から train-all の時だけ呼ばれる（配信の起動はしない）","配信の手順は GGUF が必要。n-gram の成果物では GGUF を作れず、その手順で止まって報告される"]}
import argparse
import json
import sys

PIPE_CMD = "train-all"  # 最初の引数がこれの時だけ、このコマンドとして扱う
TRAIN_OP = "ngram_train"  # 学習の op。CPU で軽く終わる n-gram を既定にする（重い学習は別に実行する）
NEURAL_TRAIN_OP = "train"  # 神経モデル（gru など）の学習の op。--arch gru の時だけ使う（W11）
ARCH_TRAIN_OPS = {"ngram": TRAIN_OP, "gru": NEURAL_TRAIN_OP}  # --arch の値と学習の op の対応（既定は ngram）
PACKAGE_OP = "package_build"
EXPORT_OP = "runtime_export"
EXPORT_TARGETS = ("ollama", "lm_studio")  # runtime_export.TARGETS と同じ


# {"責務":{"_Parser":"argparse の誤りを日本語で標準エラーへ書き、終了コード 2 にする"}}
class _Parser(argparse.ArgumentParser):
    # {"責務":{"error":"引数の誤りを日本語で出して終了する"},"引数":{"message":"argparse の説明（出さない）"},"戻り値":"なし（SystemExit(2)）"}
    def error(self, message):
        print("引数が不正です。train-all の --dataset --out-dir --package-dir と、任意の --export-target --export-dir を確かめてください", file=sys.stderr)
        raise SystemExit(2)


# {"責務":{"build_parser":"train-all の引数の定義を作る"},"引数":{},"戻り値":"argparse.ArgumentParser"}
def build_parser():
    p = _Parser(prog="serve_main.py train-all", description="学習・パッケージ化・配信を順に実行する", add_help=True)
    p.add_argument("--dataset", required=True, help="学習に使うテキストのファイル")
    p.add_argument("--out-dir", required=True, help="学習の成果物のフォルダ")
    p.add_argument("--package-dir", required=True, help="パッケージのフォルダ（package.json を書く）")
    p.add_argument("--arch", choices=tuple(ARCH_TRAIN_OPS), default="ngram", help="学習の種類（既定は n-gram。gru は神経モデル）")
    p.add_argument("--order", type=int, default=3, help="n-gram の次数（2〜8）")
    p.add_argument("--export-target", choices=EXPORT_TARGETS, help="配信の書き出し先（省略時は配信をしない）")
    p.add_argument("--export-dir", help="配信の書き出しフォルダ（--export-target と一緒に指定する）")
    return p


# {"責務":{"is_pipeline_argv":"引数の最初が train-all かを返す"},"引数":{"argv":"引数の一覧"},"戻り値":"bool"}
def is_pipeline_argv(argv):
    return bool(argv) and argv[0] == PIPE_CMD


# {"責務":{"build_spec":"学習・パッケージ化・配信（任意）の手順の辞書を作る"},
#  "処理":["--arch が gru なら神経モデルの学習（train）、それ以外は n-gram の学習（ngram_train）を手順の先頭にする","学習の手順の成果物を、パッケージの会話モデルとして渡す","配信は書き出し先が指定された時だけ手順に足す"],
#  "引数":{"args":"解析済みの引数"},"戻り値":{"steps":"手順の一覧を持つ辞書（pipeline の spec）"},
#  "副作用":{"ファイル":"なし"}}
def build_spec(args):
    if args.arch == "gru":
        train_step = {"op": NEURAL_TRAIN_OP, "args": {"dataset": args.dataset, "out_dir": args.out_dir, "arch": "gru"}}
    else:
        train_step = {"op": TRAIN_OP, "args": {"dataset": args.dataset, "out_dir": args.out_dir, "order": args.order}}
    steps = [
        train_step,
        {"op": PACKAGE_OP, "args": {"out_dir": args.package_dir, "roles": {"conversation": args.out_dir}}},
    ]
    if args.export_target:
        if not args.export_dir:
            raise ValueError("--export-target を使うには --export-dir も指定してください")
        steps.append({"op": EXPORT_OP, "args": {"target": args.export_target, "model_dir": args.out_dir, "out_dir": args.export_dir}})
    return {"steps": steps}


# {"責務":{"run":"train-all の引数を読み、学習・パッケージ化・配信を順に実行して結果を出す"},
#  "処理":["引数を解析する（誤りは終了コード 2）","build_spec で手順を作る（形の誤りは終了コード 2）","trainer.pipeline_run_op で順に実行し、結果を JSON 1 行で出す","全部成功なら 0、どこかの手順が失敗したら 1 を返す"],
#  "引数":{"argv":"train-all を除いた引数の一覧"},"戻り値":"終了コード（0・1・2）",
#  "副作用":{"出力":"標準出力へ手順ごとの報告（JSON 1 行）、標準エラーへ誤りの理由"},
#  "エラー":"引数の誤りは 2、手順の失敗は 1（例外は理由を標準エラーへ出す）"}
def run(argv):
    try:
        args = build_parser().parse_args(list(argv)[1:])
    except SystemExit as exc:
        return int(exc.code) if exc.code is not None else 2
    try:
        spec = build_spec(args)
    except ValueError as exc:
        print(f"引数が不正です: {exc}", file=sys.stderr)
        return 2
    import trainer  # torch などを使うため、このコマンドを実行する時にだけ読み込む
    try:
        res = trainer.pipeline_run_op({"spec": spec})
    except Exception as exc:  # 学習の入口の誤りも、利用者に理由を出して終了させる
        print(f"実行できません: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(res, ensure_ascii=False), flush=True)
    return 0 if res.get("ok") else 1
