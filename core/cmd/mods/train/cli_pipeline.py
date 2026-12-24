# CLI から学習・パッケージ化・配信を一つのコマンドで順に実行する入口（W6）。既存の op を手順の実行器（pipeline）で順に呼ぶだけで、学習の処理は作らない。
# {"責務":{"module":"train-all の引数から、学習（ngram_train）・パッケージ化（package_build）・配信（runtime_export、任意）の手順を作り、既存の pipeline_run で順に実行する"},
#  "処理":["引数の形を確かめ、不正なら日本語で標準エラーへ出して終了コード 2 を返す","手順を組み立てる（配信は --export-target がある時だけ足す）","trainer.pipeline_run_op に渡し、各手順の結果を標準出力に JSON 1 行で出す","どこかの手順が失敗したら、その場所を報告して終了コード 1 を返す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"学習・パッケージ・配信の op の副作用に従う（この入口は書かない）"},
#  "補足":["serve_main の起動口から train-all の時だけ呼ばれる（配信の起動はしない）","配信の手順は GGUF が必要。n-gram の成果物では GGUF を作れず、その手順で止まって報告される"]}
import argparse
import contextlib
import json
import re
import sys

from run_dir import resolve_run_dir  # 学習の保存先の解決（Z146）。torch を使わない純粋な関数
from graph_entry import apply_graph_to_request  # 学習の要求の graph を構造の設定へ写す入口（N203）。torch を使わない純粋な関数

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
    p.add_argument("--d-model", type=int, default=None, help="神経モデル（gru）の幅（省略時は学習の既定値）")
    p.add_argument("--n-layer", type=int, default=None, help="神経モデル（gru）の層の数（省略時は学習の既定値）")
    p.add_argument("--export-target", choices=EXPORT_TARGETS, help="配信の書き出し先（省略時は配信をしない）")
    p.add_argument("--export-dir", help="配信の書き出しフォルダ（--export-target と一緒に指定する）")
    return p


# {"責務":{"is_pipeline_argv":"引数の最初が train-all かを返す"},"引数":{"argv":"引数の一覧"},"戻り値":"bool"}
def is_pipeline_argv(argv):
    return bool(argv) and argv[0] == PIPE_CMD


# {"責務":{"build_spec":"学習・パッケージ化・配信（任意）の手順の辞書を作る"},
#  "処理":["--arch が gru なら神経モデルの学習（train）、それ以外は n-gram の学習（ngram_train）を手順の先頭にする","神経モデルの学習には、--d-model・--n-layer が指定された時だけ d_model・n_layer を入れる（省略時は学習の既定値のまま）","学習の手順の成果物を、パッケージの会話モデルとして渡す","配信は書き出し先が指定された時だけ手順に足す"],
#  "引数":{"args":"解析済みの引数"},"戻り値":{"steps":"手順の一覧を持つ辞書（pipeline の spec）"},
#  "副作用":{"ファイル":"なし"}}
def build_spec(args):
    if args.arch == "gru":
        neural_args = {"dataset": args.dataset, "out_dir": args.out_dir, "arch": "gru"}
        # 構造の設定（幅・層の数）は指定された時だけ渡す。省略時は従来どおり学習の既定値
        if getattr(args, "d_model", None) is not None:
            neural_args["d_model"] = args.d_model
        if getattr(args, "n_layer", None) is not None:
            neural_args["n_layer"] = args.n_layer
        train_step = {"op": NEURAL_TRAIN_OP, "args": neural_args}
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


# {"責務":{"parse_window":"--window の値（開始-終了、例 22-7）を run_window の辞書に直す。形は trainer.main の --window と同じ"},
#  "処理":["「0〜99 の数字-0〜99 の数字」の形でなければ ValueError にする（trainer.main と同じ正規表現と同じ理由）","開始と終了を int にして {start, end} を返す","範囲（0〜23）の検査は学習の入口（_check_gate_keys）に任せる"],
#  "引数":{"text":"--window の値の文字列"},"戻り値":{"window":"{start: int, end: int} の辞書"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{"ValueError":"形が正しくない時（利用者向けの日本語の理由）"}}
def parse_window(text):
    m = re.fullmatch(r"([0-9]{1,2})-([0-9]{1,2})", text or "")
    if m is None:
        raise ValueError("--window は 開始-終了 の時で指定してください（例: --window 22-7）")
    return {"start": int(m.group(1)), "end": int(m.group(2))}


# {"責務":{"split_window_arg":"train-all の引数から --window と値を取り出し、残りの引数と分けて返す"},
#  "処理":["--window が無ければ、引数をそのまま残りとして返し、値は None にする","--window があれば、その次の値を取り出す（値が無ければ ValueError）","取り出した分を除いた引数の一覧を作る"],
#  "引数":{"argv":"train-all を含む引数の一覧"},"戻り値":{"rest":"--window を除いた引数の一覧","value":"--window の値（無ければ None）"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{"ValueError":"--window の後に値が無い時"}}
def split_window_arg(argv):
    argv = list(argv)
    if "--window" not in argv:
        return argv, None
    i = argv.index("--window")
    if i + 1 >= len(argv):
        raise ValueError("--window は 開始-終了 の時で指定してください（例: --window 22-7）")
    value = argv[i + 1]
    rest = argv[:i] + argv[i + 2:]
    return rest, value


# {"責務":{"add_window_to_spec":"学習の段階（手順の先頭）の引数へ run_window を入れる。時間帯が無ければ手順は変えない"},
#  "処理":["window が None なら spec をそのまま返す（従来どおり）","window があれば、手順の先頭（学習）の args に run_window を入れる"],
#  "引数":{"spec":"build_spec が作った手順の辞書","window":"parse_window の結果（None なら入れない）"},
#  "戻り値":{"spec":"run_window を入れた手順の辞書"},
#  "副作用":{"ファイル":"なし"}}
def add_window_to_spec(spec, window):
    if window is None:
        return spec
    spec["steps"][0]["args"]["run_window"] = window  # 学習（ngram_train・train）の段階へ時間帯を渡す
    return spec


# {"責務":{"run_with_window":"--window 付きの train-all を、学習の段階に時間帯を渡して順に実行する。--window が無ければ run と同じ"},"処理":["--window が無ければ run(argv) をそのまま返す（従来どおり）","--window の値を parse_window で検査し、誤りは終了コード 2 にする","引数を解析し、build_spec で手順を作る（誤りは終了コード 2）","手順の学習に run_window を入れ、run_pausing_before_package で学習を先に動かす。時間帯の外で止まればパッケージ化と配信を作らず、paused・reason・skipped を結果に出す","結果を JSON 1 行で出し、全部成功なら 0、失敗なら 1 を返す"],"引数":{"argv":"train-all を含む引数の一覧"},"戻り値":"終了コード（0・1・2）","副作用":{"出力":"標準出力へ手順ごとの報告（JSON 1 行）、標準エラーへ誤りの理由"},"エラー":"--window の誤りや引数の誤りは 2、手順の失敗は 1（例外は理由を標準エラーへ出す）","補足":["serve_main の train-all の起動口は現在 run を呼ぶ。--window を実際の CLI で通すには、その呼び先をこの関数へ変える必要がある"]}
def run_with_window(argv):
    try:
        rest, window_text = split_window_arg(argv)
    except ValueError as exc:
        print(f"引数が不正です: {exc}", file=sys.stderr)
        return 2
    if window_text is None:
        return run(argv)  # --window が無い時は従来どおり
    try:
        window = parse_window(window_text)
    except ValueError as exc:
        print(f"引数が不正です: {exc}", file=sys.stderr)
        return 2
    try:
        args = build_parser().parse_args(list(rest)[1:])
    except SystemExit as exc:
        return int(exc.code) if exc.code is not None else 2
    try:
        spec = add_window_to_spec(build_spec(args), window)
    except ValueError as exc:
        print(f"引数が不正です: {exc}", file=sys.stderr)
        return 2
    try:
        res = run_pausing_before_package(spec)  # 時間帯の外で止まれば、パッケージ化と配信を作らず理由を結果に出す（Y85）
    except Exception as exc:  # 学習の入口の誤りも、利用者に理由を出して終了させる
        print(f"実行できません: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(res, ensure_ascii=False), flush=True)
    return 0 if res.get("ok") else 1


EVAL_OP = "ngram_evaluate"  # n-gram の評価の op。成果物の損失（自然対数の nll）と困惑度を返す（W19）
NEURAL_EVAL_OP = "evaluate"  # 神経モデル（gru）の評価の op。成果物の損失（loss）と困惑度（perplexity）を返す
EVAL_OPS = {"ngram": EVAL_OP, "gru": NEURAL_EVAL_OP}  # --arch の値と評価の op の対応（評価の無い --arch は含めない）
EVAL_ARCHES = tuple(EVAL_OPS)  # 評価を行う --arch の一覧（EVAL_OPS の鍵）
EVAL_FLAG = "--eval"  # 学習の後に評価を行う指定（W19）


# {"責務":{"split_eval_flag":"argv から --eval を取り除き、指定の有無と残りの引数を返す"},
#  "処理":["--eval と完全に一致する要素を除いた一覧を作る","除いた件数が変わったら eval を true にする"],
#  "引数":{"argv":"train-all を含む引数の一覧"},
#  "戻り値":{"eval":"--eval の指定があるか（bool）","rest":"--eval を除いた引数の一覧"},
#  "副作用":{"ファイル":"なし"}}
def split_eval_flag(argv):
    # 指定の有無は、除く前後の件数を比べて判断する
    rest = [a for a in argv if a != EVAL_FLAG]
    return {"eval": len(rest) != len(argv), "rest": rest}


# {"責務":{"eval_step":"学習の成果物を評価する手順を作る（評価の op が無い --arch は None を返す）"},
#  "処理":["--arch に対応する評価の op（EVAL_OPS）を選び、学習の成果物（out_dir）と評価データ（dataset）を渡す手順を作る","対応する評価の op が無い --arch は None を返す（理由は eval_skip_reason で得る）"],
#  "引数":{"args":"解析済みの引数"},
#  "戻り値":{"step":"評価の手順の辞書（評価しない時は None）"},
#  "副作用":{"ファイル":"なし"}}
def eval_step(args):
    op = EVAL_OPS.get(args.arch)  # 対応する評価の op。無い --arch は None
    if op is None:
        return None
    return {"op": op, "args": {"model_dir": args.out_dir, "dataset": args.dataset}}


# {"責務":{"eval_skip_reason":"評価を省いた理由を利用者向けの文で返す（対応する評価の op が無い --arch の時だけ使う）"},
#  "引数":{"args":"解析済みの引数"},"戻り値":"理由の文（str）"}
def eval_skip_reason(args):
    return f"--arch {args.arch} には評価の操作が無いため、評価を省きました"


# {"責務":{"eval_summary":"パイプラインの結果から、標準出力に出す評価の要点を作る"},
#  "処理":["省いた理由があれば skipped と reason を返す","評価の手順（EVAL_OPS の op）が成功していれば、損失と困惑度を取り出す","評価の手順が無い・失敗していれば skipped で返す"],
#  "引数":{"res":"trainer.pipeline_run_op の結果","reason":"評価を省いた理由（省かなければ None）"},
#  "戻り値":{"eval":"skipped と reason を持つ辞書、または op・loss・perplexity を持つ辞書"},
#  "副作用":{"ファイル":"なし"}}
def eval_summary(res, reason):
    if reason is not None:
        return {"skipped": True, "reason": reason}
    eval_ops = set(EVAL_OPS.values())
    for entry in res.get("steps", []):
        if entry.get("op") in eval_ops and entry.get("ok"):
            result = entry.get("result", {})
            # 損失は n-gram の nll（自然対数）と神経モデルの loss（自然対数）を、どちらもそのまま使う
            loss = result["nll"] if "nll" in result else result.get("loss")
            return {"op": entry.get("op"), "loss": loss, "perplexity": result.get("perplexity")}
    return {"skipped": True, "reason": "評価の手順が実行されませんでした"}


# {"責務":{"run_with_eval":"train-all の --eval 指定を読み、学習の後に評価を実行して結果を JSON に含める。指定が無ければ run_with_window をそのまま使う"},"処理":["--eval が無ければ run_with_window(argv) を返す（従来の動き）","--window と --eval を除いて引数を解析する（誤りは終了コード 2）","build_spec で手順を作り、評価の手順を学習とパッケージ化の後に挟む（評価の無い --arch は理由だけ残す）","時間帯があれば add_window_to_spec で学習の段階へ渡す","run_pausing_before_package で学習を先に動かし、時間帯の外で止まれば評価・パッケージ化・配信を作らず paused・reason・skipped を付ける。止まらなければ順に実行し、結果へ eval の要点を足して標準出力に JSON 1 行で出す","全部成功なら 0、どこかの手順が失敗したら 1 を返す"],"引数":{"argv":"train-all を含む引数の一覧"},"戻り値":"終了コード（0・1・2）","副作用":{"出力":"標準出力へ JSON 1 行、標準エラーへ誤りの理由"},"エラー":"引数・--window の誤りは 2、手順の失敗は 1（例外は理由を標準エラーへ出す）"}
def run_with_eval(argv):
    split = split_eval_flag(argv)
    if not split["eval"]:
        return run_with_window(argv)  # --eval が無い時は従来の動きをそのまま使う
    try:
        rest, window_text = split_window_arg(split["rest"])
        window = parse_window(window_text) if window_text is not None else None
    except ValueError as exc:
        print(f"引数が不正です: {exc}", file=sys.stderr)
        return 2
    try:
        args = build_parser().parse_args(list(rest)[1:])  # 先頭は train-all
    except SystemExit as exc:
        return int(exc.code) if exc.code is not None else 2
    try:
        spec = add_window_to_spec(build_spec(args), window)
    except ValueError as exc:
        print(f"引数が不正です: {exc}", file=sys.stderr)
        return 2
    step = eval_step(args)
    reason = None
    if step is None:
        reason = eval_skip_reason(args)
    else:
        spec["steps"].insert(2, step)  # 学習（0）・パッケージ化（1）の後、配信の前
    try:
        res = run_pausing_before_package(spec)  # 時間帯の外で止まれば、パッケージ化と配信を作らず理由を結果に出す（Y85）
    except Exception as exc:  # 学習の入口の誤りも、利用者に理由を出して終了させる
        print(f"実行できません: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    res["eval"] = eval_summary(res, reason)
    print(json.dumps(res, ensure_ascii=False), flush=True)
    return 0 if res.get("ok") else 1


# {"責務":{"paused_reason":"学習の手順の結果が時間帯の外などで止まった時、その理由を返す（止まっていなければ None）"},"処理":["結果が辞書でなければ None を返す","paused_by_gate か paused_by_window が真なら、結果の reason を返す（無ければ paused と返す）","どちらも無ければ None を返す"],"引数":{"result":"学習の手順の結果（pipeline の steps の先頭の result）"},"戻り値":{"reason":"止まった理由の文字列、止まっていなければ None"},"副作用":{"ファイル":"なし"}}
def paused_reason(result):
    if not isinstance(result, dict):
        return None
    if result.get("paused_by_gate") or result.get("paused_by_window"):
        return result.get("reason") or "paused"
    return None


# {"責務":{"run_pausing_before_package":"手順を学習の段階と後続（パッケージ化・配信）に分け、学習が時間帯の外などで止まったら後続を作らずに止める。止まらなければ後続も順に実行する"},"処理":["学習の段階（手順の先頭 1 件）だけを trainer.pipeline_run_op で実行する","失敗なら、その報告をそのまま返す（後続は実行しない。従来と同じ）","paused_reason で止まりを調べ、止まっていれば後続を作らず paused・reason・skipped（省いた op の名前）を付けて返す","止まっていなければ後続を pipeline_run_op で実行し、報告を連結して番号を振り直す"],"引数":{"spec":"build_spec が作った手順の辞書（先頭が学習）"},"戻り値":{"result":"ok と steps（連結した報告）。止まった時は paused・reason・skipped を追加する"},"副作用":{"ファイル":"手順の op の副作用に従う（止まった時は後続の成果物を書かない）"},"エラー":"手順の形の誤りは pipeline の ValueError（trainer.pipeline_run_op 側で INVALID_INPUT になる）","補足":["止まった時は ok を偽にする（全部成功なら真、の契約を保つ）。理由は reason に出す"]}
def run_pausing_before_package(spec):
    import trainer  # torch などを使うため、学習の op を呼ぶ時にだけ読み込む
    steps = spec["steps"]
    first = trainer.pipeline_run_op({"spec": {"steps": steps[:1]}})  # 学習の段階だけを先に動かす
    report = list(first.get("steps", []))
    if not first.get("ok"):
        return {"ok": False, "steps": report}
    reason = paused_reason(report[0].get("result"))
    if reason is not None:
        # 時間帯の外で止まった。成果物が無いので後続（パッケージ化・配信）は作らない
        return {"ok": False, "paused": True, "reason": reason,
                "skipped": [s["op"] for s in steps[1:]], "steps": report}
    rest = trainer.pipeline_run_op({"spec": {"steps": steps[1:]}}) if len(steps) > 1 else {"ok": True, "steps": []}
    report += rest.get("steps", [])
    for i, entry in enumerate(report, 1):
        entry["index"] = i  # 二回に分けて実行したので、番号を通し番号に振り直す
    return {"ok": bool(rest.get("ok")), "steps": report}


# {"責務":{"window_from_req":"train_all の要求の時間帯を検査し、学習の段階へ渡す {start, end} の辞書にする。画面の window（開始-終了の文字列）と run_window（辞書）の両方を受け、形の誤り・範囲外（0〜23 以外）・開始と終了が同じ時は理由つきで止める（Z92）"},
#  "処理":["window が文字列で空でなければ、「0〜99 の数字-0〜99 の数字」の形を確かめて {start, end} にする（誤りは理由つきの ValueError）","window が無い（None・空）なら run_window を使う。あれば start と end だけを持つ辞書か確かめる","start と end が 0〜23 の整数か確かめる（範囲外は理由つきの ValueError）","start と end が同じ時なら理由つきの ValueError にする","どちらも無ければ None を返す（時間帯なし・従来どおり）"],
#  "引数":{"req":"train_all の要求の辞書（window・run_window は省略可）"},
#  "戻り値":{"window":"{start: int, end: int} の辞書。時間帯が無ければ None"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{"ValueError":"形・範囲・同じ時の誤り（利用者向けの日本語の理由）"},
#  "補足":["画面は window（文字列）を送るため、それを受けるのが主。run_window は従来の辞書の形を受けるための互換"]}
def window_from_req(req):
    text = req.get("window")
    if text is not None and not isinstance(text, str):
        raise ValueError("時間帯は 開始-終了 の文字列で入れてください（例: 22-7）")
    if isinstance(text, str) and text.strip():
        m = re.fullmatch(r"([0-9]{1,2})-([0-9]{1,2})", text.strip())
        if m is None:
            raise ValueError("時間帯は 開始-終了 の時で入れてください（例: 22-7）。空にすると時間帯は使いません。")
        window = {"start": int(m.group(1)), "end": int(m.group(2))}
    elif req.get("run_window") is not None:
        raw = req.get("run_window")
        if not isinstance(raw, dict) or set(raw) != {"start", "end"}:
            raise ValueError("run_window は start と end（時）を持つ辞書で指定してください")
        window = {"start": raw["start"], "end": raw["end"]}
    else:
        return None  # 時間帯なし（従来どおり）
    for key in ("start", "end"):
        v = window[key]
        if not isinstance(v, int) or isinstance(v, bool) or not 0 <= v <= 23:
            raise ValueError("時間帯の時は 0〜23 の範囲で入れてください。")
    if window["start"] == window["end"]:
        raise ValueError("時間帯の開始と終了は別の時にしてください。")
    return window


# {"責務":{"_record_cap_deletions":"学習の保存で件数・容量の上限（apply_checkpoint_cap）が消した世代の名前を、引数の一覧へ集める（Z132）。trainer の関数を一時的に包み、with を抜ける時に元へ戻す"},"処理":["trainer.apply_checkpoint_cap を控えて、消した名前を返す包み関数に差し替える","包み関数は元の関数を呼び、戻った削除名を一覧へ足す","with を抜けたら（例外時も）元の関数へ戻す"],"引数":{"record":"消した名前を足す一覧（呼び出し側が持つ）"},"戻り値":{"なし":"contextmanager（with 文で使う）"},"副作用":{"ファイル":"なし（trainer の関数を with の間だけ差し替える）"},"補足":["trainer.save_periodic_checkpoint は削除名を捨てるため、ここで記録する"]}
@contextlib.contextmanager
def _record_cap_deletions(record):
    import trainer  # 学習の関数を読む時にだけ読み込む（torch などを使うため）
    original = trainer.apply_checkpoint_cap  # 元の関数を控え、後で戻す
    def recording(out_dir, cfg):
        deleted = original(out_dir, cfg)  # 元の処理（件数・容量の上限で消す）をそのまま行う
        record.extend(deleted)  # 消した名前だけを足す
        return deleted
    trainer.apply_checkpoint_cap = recording
    try:
        yield record
    finally:
        trainer.apply_checkpoint_cap = original  # 例外があっても元へ戻す


# {"責務":{"train_all_op":"学習画面から train-all（学習・パッケージ化・配信）を 1 回で実行する op。既存の引数の定義と手順の作成を使い、学習が時間帯の外で止まったら作らずに理由を返す（W25・X72）"},"処理":["req の dataset・out_dir・package_dir を必須の文字列として検査する","任意の arch・export_target・export_dir を train-all の引数に直し、既存の build_parser で解析する（誤りは ValueError）","build_spec で手順を作り、run_pausing_before_package で学習から順に実行する","時間帯の外で止まったら package_dir と export_dir は null にする（作っていない）","結果に成果物の場所（model_dir・package_dir・export_dir）を足して返す"],"引数":{"req":"{dataset, out_dir, package_dir, arch（省略時 ngram）, export_target（省略可）, export_dir（export_target と一緒）, window（省略可・開始-終了の文字列。画面が送る）, run_window（省略可・{start, end} の時）}"},"戻り値":{"ok":"全部成功なら真（止まった時は偽）","steps":"手順ごとの {op, ok, result または error}","artifacts":"{model_dir, package_dir, export_dir（作らない時は null）}","checkpoint_cap_deleted":"学習の保存で件数・容量の上限が消した世代の名前の一覧（上限が無い・消さなかった時は空）（Z132）","paused":"時間帯の外で止まった時だけ真","reason":"止まった理由（outside_window など）。止まった時だけ","skipped":"止まったため作らなかった op の名前の一覧。止まった時だけ"},"副作用":{"ファイル":"学習の成果物・パッケージ・配信の書き出し先に書く（止まった時はパッケージと配信を書かない）"},"エラー":"引数の誤りは ValueError（INVALID_INPUT として返る）。手順の失敗は steps の報告に入れて ok を偽にする"}
def train_all_op(req):
    if not isinstance(req, dict):
        raise ValueError("train_all の要求は辞書で渡してください")
    req = apply_graph_to_request(req)  # 学習画面の graph を通常の学習と同じく構造の設定へ写す（N203）。graph が無ければ従来どおり
    names = ("dataset", "out_dir", "package_dir")
    for key in names:
        if not isinstance(req.get(key), str) or not req.get(key).strip():
            raise ValueError(f"{key} を入力してください（空にはできません）")
    out_dir = req["out_dir"].strip()
    if req.get("run_dir") is not None:  # 保存先（永続フォルダ）が指定された時だけ解決する（Z146）。無ければ従来どおり out_dir を使う
        out_dir = resolve_run_dir(req.get("run_dir"), out_dir)  # 空の指定は既定（out_dir）、無ければ作る。ファイルなら ValueError
    argv = [PIPE_CMD, "--dataset", req["dataset"].strip(), "--out-dir", out_dir, "--package-dir", req["package_dir"].strip()]
    arch = req.get("arch") or "ngram"
    argv += ["--arch", str(arch)]
    # 構造の設定（d_model・n_layer）は arch と同じく、要求にあった時だけ argv へ直して解析する（graph 由来の値も含む）
    for key, flag in (("d_model", "--d-model"), ("n_layer", "--n-layer")):
        if req.get(key) is not None:
            argv += [flag, str(req[key])]
    export_target = req.get("export_target") or None
    export_dir = (req.get("export_dir") or "").strip() or None
    if export_target:
        argv += ["--export-target", str(export_target)]
    if export_dir:
        argv += ["--export-dir", export_dir]
    try:
        args = build_parser().parse_args(argv[1:])  # 形の誤り（arch・export_target の値など）は ValueError にする
    except SystemExit:
        raise ValueError("train-all の引数が正しくありません（arch・export_target の値を確かめてください）")
    spec = build_spec(args)  # 配信の書き出し先が無い等の誤りは ValueError のまま返す
    window = window_from_req(req)  # 時間帯（省略可）。誤りは理由つきで止め、あれば学習の段階へ渡す
    spec = add_window_to_spec(spec, window)  # 時間帯が無ければ手順は変えない（従来どおり）
    cap_deleted = []  # 学習の保存で上限が消した世代の名前（Z132）
    with _record_cap_deletions(cap_deleted):
        res = run_pausing_before_package(spec)  # 学習が時間帯の外で止まったら、パッケージ化と配信を作らない（X72）
    res["checkpoint_cap_deleted"] = list(dict.fromkeys(cap_deleted))  # 重複を除き、消した順に返す（Z132）
    paused = bool(res.get("paused"))
    res["artifacts"] = {
        "model_dir": args.out_dir,
        "package_dir": None if paused else args.package_dir,
        "export_dir": None if paused or not args.export_target else args.export_dir,
    }
    return res
