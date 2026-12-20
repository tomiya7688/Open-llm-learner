# エージェントの実行器（Model + Tools + Flow）。モデルの行動（ACTION / FINAL）を読み、許可された道具を呼び、観察を追記して繰り返す。
# {"責務":{"agent":"言語モデルに道具を選ばせ、観察を見て次の行動を決める手順を、上限付きで実行する"},
#  "処理":["目標と上限を検査する","モデルに transcript を渡して出力を得る","ACTION なら許可された道具を呼び観察を追記する","FINAL なら答えを返して終わる","上限に達したら max_steps で終わる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし（呼び出し側の成果物を読むだけ）"}}
import inspect
import threading
import time
import json
import os
import re

import judgment
import ngram
import package
import tool_args_check
import tool_select
import txt2img

BudgetExceeded = ngram.GenerateTimeout  # 生成の途中で予算を超えた時の例外（U640）
ACTION_PREFIX = "ACTION: "
FINAL_PREFIX = "FINAL: "
MAX_GOAL = 500
MAX_STEPS_LIMIT = 8
DEFAULT_MAX_STEPS = 4
MAX_NEW_LIMIT = 256
OBSERVATION_LIMIT = 500
RUN_ID_LIMIT = 64  # 中断の名前（run_id）の字数の上限（W41）
RUN_LOCK = threading.Lock()  # 中断の登録簿を守る錠（W41）
RUN_INTERRUPTS = {}  # 実行中の agent_run の run_id → 中断の旗（threading.Event）（W41）


# {"責務":{"tool_build_request":"txt2img_request の道具。画像生成 Runtime への要求を返す"},
#  "引数":{"args":"prompt などの引数の辞書"},"戻り値":"要求の JSON 文字列","エラー":"引数が不正なら ValueError"}
def tool_build_request(args):
    return json.dumps(txt2img.build_request(args), ensure_ascii=False, sort_keys=True)


# {"責務":{"tool_judgment_check":"judgment_check の道具。Task と Runtime の組が矛盾しないかを確かめる"},
#  "引数":{"args":"input・output・runtime の辞書"},"戻り値":"ok の文字列","エラー":"矛盾や不足は ValueError"}
def tool_judgment_check(args):
    task = {"input": args.get("input"), "output": args.get("output")}
    runtime = args.get("runtime")
    if not isinstance(runtime, str) or not runtime:
        raise ValueError("runtime は空でない文字列にしてください")
    judgment.check_task(task, runtime)
    return "ok"


# {"責務":{"make_eval_tool":"要求の model_dirs と datasets だけを評価表（evaltable）で比べる道具を作る（n-gram の成果物だけを対象にする）"},
#  "引数":{"model_dirs":"評価を許す成果物のフォルダの一覧","datasets":"評価に使ってよいデータファイルの一覧"},
#  "戻り値":"道具の関数（args の dataset を受け、評価表の JSON 文字列を返す）",
#  "エラー":"一覧の形の誤り・許可の外のデータは ValueError",
#  "副作用":"なし（読み取りだけ）"}
def make_eval_tool(model_dirs, datasets):
    if not isinstance(model_dirs, list) or not model_dirs or not all(isinstance(m, str) and m for m in model_dirs):
        raise ValueError("model_dirs は空でない文字列の配列にしてください")
    make_dataset_tool(datasets)  # 一覧の形を検査する（誤りは ValueError）
    allowed_data = set(datasets)
    allowed_models = list(model_dirs)

    def no_neural(_req):
        # agent からは神経の成果物を評価しない（trainer を読み込まないための制限）
        raise ValueError("この道具では神経の成果物は評価できません（n-gram だけ）")

    def tool(args):
        dataset = args.get("dataset")
        if dataset not in allowed_data:
            raise ValueError("この道具で評価できるのは要求の datasets に書いたファイルだけです")
        import evaltable
        out = evaltable.evaluate_all({"dataset": dataset, "model_dirs": allowed_models},
                                     ngram.ngram_evaluate, no_neural, None)
        return json.dumps(out, ensure_ascii=False)
    return tool


# {"責務":{"make_rule_tools":"要求の model_dirs に書いた成果物だけを、学習しない検索（rule_run・bm25_search）の道具として使えるようにする"},
#  "処理":["model_dirs が空でない文字列の配列かを確かめる","許可されたフォルダだけを受け付ける道具を作る","rule_run と bm25_search の二つを返す"],
#  "引数":{"model_dirs":"道具で使ってよい成果物のフォルダの一覧"},
#  "戻り値":"道具の名前から関数への辞書",
#  "エラー":"model_dirs の形が違う場合は ValueError"}
def make_rule_tools(model_dirs):
    if not isinstance(model_dirs, list) or not model_dirs or not all(isinstance(m, str) and m for m in model_dirs):
        raise ValueError("model_dirs は空でない文字列の配列にしてください")
    allowed = set(model_dirs)

    def check_dir(args):
        # 要求の model_dirs に無いフォルダは読ませない
        folder = args.get("model_dir")
        if folder not in allowed:
            raise ValueError("この道具で使えるのは要求の model_dirs に書いた成果物だけです")
        return folder

    def rule(args):
        import rule_recipe
        res = rule_recipe.rule_run(dict(args, model_dir=check_dir(args)))
        return json.dumps(res, ensure_ascii=False)

    def bm25(args):
        import bm25
        res = bm25.bm25_search({"model_dir": check_dir(args), "query": args.get("query"),
                                "top_k": args.get("top_k", 3)})
        return json.dumps(res, ensure_ascii=False)

    return {"rule_run": rule, "bm25_search": bm25}


# {"責務":{"make_dataset_tool":"要求で許された データファイルだけを dataset_check で検査する道具を作る（許可の外のパスは拒否）"},
#  "引数":{"datasets":"検査を許すファイルのパスの一覧（文字列の配列）"},
#  "戻り値":"道具の関数（args の path と kind を受け、検査結果の文字列を返す）",
#  "エラー":"datasets が配列でない・空でない文字列でない場合は ValueError",
#  "副作用":"なし（検査の関数は読み取りだけ）"}
def make_dataset_tool(datasets):
    if not isinstance(datasets, list) or not all(isinstance(p, str) and p for p in datasets):
        raise ValueError("datasets は空でない文字列の配列にしてください")
    allowed_paths = set(datasets)

    def tool(args):
        path = args.get("path")
        if path not in allowed_paths:
            raise ValueError("この道具で読めるのは要求の datasets に書いたファイルだけです")
        kind = args.get("kind", "text")
        import datacheck
        out = datacheck.dataset_check({"kind": kind, "path": path})
        return json.dumps(out, ensure_ascii=False)
    return tool


# {"責務":{"make_package_tools":"パッケージの会話（package_text）と画像生成（package_image）の道具を作る。画像は image_out_dir の中にだけ書く"},
#  "処理":["image_out_dir が有れば、フォルダの存在を確かめる","package_text は会話の返答の文字列を返す","package_image は image_out_dir に連番の PGM を書き、指示文と保存先を JSON で返す"],
#  "引数":{"package_dir":"パッケージのフォルダ","image_out_dir":"画像を書くフォルダ（省略可。省略すると package_image は作らない）"},
#  "戻り値":{"tools":"道具の名前 → 実行関数の辞書"},"副作用":{"ファイル":"package_image の呼び出し時だけ image_out_dir に PGM を書く"},
#  "エラー":"パッケージやフォルダが不正な時は ValueError"}
def make_package_tools(package_dir, image_out_dir=None):
    package._load(package_dir)  # 誤りは作成の時点で分かるように、一度読む
    counter = {"n": 0}

    def package_text(args):
        text = need_text(args.get("text"), "text", MAX_GOAL)
        return package.package_run({"package_dir": package_dir, "kind": "text", "text": text,
                                    "max_new_tokens": 64})["text"]

    tools = {"package_text": package_text}
    if image_out_dir is not None:
        if not isinstance(image_out_dir, str) or not os.path.isdir(image_out_dir):
            raise ValueError("image_out_dir は既存のフォルダにしてください")

        def package_image(args):
            text = need_text(args.get("text"), "text", MAX_GOAL)
            counter["n"] += 1  # ファイル名は道具が決める（agent に保存先を決めさせない）
            out_path = os.path.join(image_out_dir, f"image_{counter['n']}.pgm")
            res = package.package_run({"package_dir": package_dir, "kind": "image_generate", "text": text,
                                       "out_path": out_path, "max_new_tokens": 64})
            return json.dumps({"prompt": res["prompt"], "out_path": res["out_path"],
                               "height": res["height"], "width": res["width"]}, ensure_ascii=False)

        tools["package_image"] = package_image
    return tools


# 許可された道具の一覧（名前 → 実行関数）。ここに無い名前は道具として呼ばない。
TOOLS = {
    "txt2img_request": tool_build_request,
    "judgment_check": tool_judgment_check,
}

DECLARED_TYPES = {"string": str, "integer": int, "number": (int, float), "boolean": bool}
NAME_PATTERN = re.compile(r"^[a-z0-9_]+$")


# {"責務":{"load_tool_declarations":"道具の宣言の JSON ファイルを読み、宣言の一覧を返す（検査は merge_declared_tools で行う）"},
#  "処理":["UTF-8 の JSON を読む","トップレベルが tools の配列を持つ辞書か確かめる","配列を返す"],
#  "引数":{"path":"宣言ファイルのパス"},"戻り値":{"declarations":"宣言（辞書）のリスト"},
#  "副作用":"なし（読み取りだけ）","エラー":"読めない・JSON でない・形が違う時は ValueError"}
def load_tool_declarations(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        raise ValueError(f"道具の宣言を読めません: {e}")
    if not isinstance(data, dict) or not isinstance(data.get("tools"), list):
        raise ValueError("宣言は {\"tools\": [...]} の形にしてください")
    return data["tools"]


# {"責務":{"_ops_table":"trainer.py の OPS（既存の op の名前 → 関数）を返す"},
#  "処理":["循環 import を避けるため、呼び出し時に trainer を読む","OPS の辞書を返す"],
#  "戻り値":{"ops":"op 名から関数への辞書（変更しない前提で読む）"},
#  "補足":["trainer.py は agent を import するため、agent の先頭では import しない"]}
def _ops_table():
    # 循環 import を避けるため、宣言を検査する時に読む
    import trainer
    return trainer.OPS


# {"責務":{"_resolve_handler":"宣言の handler の名前から、呼び出す既存の関数を探す"},
#  "処理":["TOOLS の名前なら TOOLS の関数を返す","無ければ OPS の名前の関数を返す"],
#  "引数":{"handler":"宣言の handler の名前","tools":"合流前の TOOLS の辞書"},
#  "戻り値":{"fn":"呼び出す関数（名前が TOOLS にも OPS にも無ければ ValueError）"},
#  "補足":["同名は TOOLS が優先する（既存の挙動を変えないため）"]}
def _resolve_handler(handler, tools):
    if handler in tools:
        return tools[handler]
    ops = _ops_table()
    if handler in ops:
        return ops[handler]
    raise ValueError(f"対応する処理 {handler!r} が TOOLS にも OPS にもありません")


# {"責務":{"_check_declaration":"宣言 1 件の形を検査し、入力の項目の一覧を返す"},
#  "引数":{"decl":"宣言の辞書","tools":"合流前の TOOLS の辞書（OPS の名前も指せる）"},"戻り値":{"inputs":"検査済みの入力の項目のリスト"},
#  "エラー":"名前・説明・処理名（TOOLS にも OPS にも無い）・入力の型や既定値の誤りは ValueError"}
def _check_declaration(decl, tools):
    if not isinstance(decl, dict):
        raise ValueError("宣言は辞書にしてください")
    name = decl.get("name")
    if not isinstance(name, str) or not NAME_PATTERN.match(name):
        raise ValueError("name は英小文字・数字・アンダースコアだけにしてください")
    if not isinstance(decl.get("description"), str):
        raise ValueError(f"{name}: description は文字列にしてください")
    handler = decl.get("handler")
    # 文字列でなければ辞書を引かない（型違いで例外にしない）
    if not isinstance(handler, str):
        raise ValueError(f"{name}: 対応する処理 {handler!r} が TOOLS にも OPS にもありません")
    try:
        _resolve_handler(handler, tools)
    except ValueError:
        raise ValueError(f"{name}: 対応する処理 {handler!r} が TOOLS にも OPS にもありません")
    inputs = decl.get("inputs", [])
    if not isinstance(inputs, list):
        raise ValueError(f"{name}: inputs は配列にしてください")
    seen = set()
    for item in inputs:
        if not isinstance(item, dict) or not isinstance(item.get("name"), str) or not item["name"]:
            raise ValueError(f"{name}: 入力の項目には name が要ります")
        if item["name"] in seen:
            raise ValueError(f"{name}: 入力 {item['name']} が重複しています")
        seen.add(item["name"])
        if item.get("type") not in DECLARED_TYPES:
            raise ValueError(f"{name}: 入力の型は string・integer・number・boolean のいずれかにしてください")
        if "default" in item and not _type_ok(item["default"], item["type"]):
            raise ValueError(f"{name}: 入力 {item['name']} の既定値が型と合いません")
    return inputs


# {"責務":{"_type_ok":"値が宣言した型に合うかを返す（bool は integer・number に含めない）"},
#  "引数":{"value":"値","type_name":"宣言の型名"},"戻り値":{"ok":"合えば True"}}
def _type_ok(value, type_name):
    if type_name != "boolean" and isinstance(value, bool):
        return False
    return isinstance(value, DECLARED_TYPES[type_name])


# {"責務":{"_make_declared_tool":"宣言から、既定値の補完と型の検査をして既存の処理を呼ぶ関数を作る"},
#  "引数":{"name":"道具名","inputs":"検査済みの入力の項目","fn":"対応する既存の処理"},"戻り値":{"tool":"args を受ける関数"},
#  "エラー":"必須の項目が無い・型が違う時は ValueError（呼び出し時）"}
def _make_declared_tool(name, inputs, fn):
    def tool(args):
        merged = dict(args)
        for item in inputs:
            key = item["name"]
            if key not in merged:
                if "default" not in item:
                    raise ValueError(f"{name}: {key} は必須です")
                merged[key] = item["default"]
            elif not _type_ok(merged[key], item["type"]):
                raise ValueError(f"{name}: {key} は {item['type']} にしてください")
        return fn(merged)

    return tool


# {"責務":{"merge_declared_tools":"宣言を検査し、既存の道具の辞書へ合流させた新しい辞書を返す"},
#  "処理":["宣言ごとに形を検査する","既存の名前・先に出た宣言と同名なら拒否する","宣言の道具を作って加える"],
#  "引数":{"tools":"既存の道具の辞書（変更しない）","declarations":"宣言のリスト"},"戻り値":{"merged":"合流後の新しい辞書"},
#  "副作用":"なし（tools は書き換えない）","エラー":"検査に通らない宣言・同名は ValueError（一件でも誤れば全体を拒否）",
#  "補足":["handler は合流前の tools の名前か、trainer.OPS の名前を指せる（_resolve_handler で探す）","TOOLS へ反映するには TOOLS.update(結果) か register_tool_declarations を使う"]}
def merge_declared_tools(tools, declarations):
    if not isinstance(declarations, list):
        raise ValueError("宣言は配列にしてください")
    merged = dict(tools)
    for decl in declarations:
        inputs = _check_declaration(decl, tools)
        if decl["name"] in merged:
            raise ValueError(f"道具 {decl['name']} は既にあります")
        merged[decl["name"]] = _make_declared_tool(decl["name"], inputs, _resolve_handler(decl["handler"], tools))
    return merged


# {"責務":{"register_tool_declarations":"宣言ファイルを読み、検査に通れば TOOLS へ合流させる"},
#  "引数":{"path":"宣言ファイルのパス"},"戻り値":{"names":"追加した道具名のリスト"},
#  "副作用":{"TOOLS":"全件が通った時だけ追加する"},"エラー":"読み込み・検査の誤りは ValueError（TOOLS は変わらない）"}
def register_tool_declarations(path):
    merged = merge_declared_tools(TOOLS, load_tool_declarations(path))
    added = [k for k in merged if k not in TOOLS]
    TOOLS.update(merged)
    return added


# {"責務":{"need_text":"目標や引数の文字列を検査して返す"},"引数":{"value":"入力","name":"項目名","limit":"最大字数"},"戻り値":"文字列","エラー":"空・長すぎる時は ValueError"}
def need_text(value, name, limit):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} は空でない文字列にしてください")
    if len(value) > limit:
        raise ValueError(f"{name} は {limit} 字以内にしてください")
    return value


# {"責務":{"parse_line":"モデルの出力から、最初の ACTION 行か FINAL 行を取り出す"},
#  "引数":{"text":"モデルの出力"},"戻り値":{"kind":"action・final・none のいずれか","body":"行の中身（none の時は空）"},"エラー":"なし"}
def parse_line(text):
    for line in text.splitlines():
        s = line.strip()
        if s.startswith(ACTION_PREFIX):
            return {"kind": "action", "body": s[len(ACTION_PREFIX):]}
        if s.startswith(FINAL_PREFIX):
            return {"kind": "final", "body": s[len(FINAL_PREFIX):]}
    return {"kind": "none", "body": ""}


# {"責務":{"call_tool":"ACTION の本文を読み、許可された道具を呼んで観察の文字列を返す。定義（schema）がある道具は呼ぶ前に引数を検査し、不正なら道具を呼ばずに拒否する。失敗は ERROR の観察にする"},
#  "引数":{"body":"ACTION の後ろの JSON 文字列","tools":"道具の名前 → 実行関数の辞書（省略時は TOOLS）","schemas":"道具の名前 → 定義 {\"required\":{...},\"optional\":{...}} の辞書（省略時は検査しない）"},
#  "戻り値":{"observation":"観察の文字列（500 字まで）","ok":"成功したか"},"エラー":"なし（失敗は観察として返す）",
#  "副作用":"なし（道具の実行は、検査に通った時だけ行う）",
#  "補足":"schemas に無い道具は定義が無いので検査せず、従来どおり呼ぶ"}
def call_tool(body, tools=None, schemas=None):
    tools = TOOLS if tools is None else tools
    try:
        action = json.loads(body)
    except json.JSONDecodeError:
        return {"observation": "ERROR: ACTION は JSON のオブジェクトで書いてください", "ok": False}
    if not isinstance(action, dict) or not isinstance(action.get("tool"), str):
        return {"observation": "ERROR: ACTION に tool（文字列）が必要です", "ok": False}
    name = action["tool"]
    args = action.get("args", {})
    if not isinstance(args, dict):
        return {"observation": "ERROR: args は辞書で書いてください", "ok": False}
    fn = tools.get(name)
    if fn is None:
        return {"observation": f"ERROR: 許可されていない道具です: {name}", "ok": False}
    # 定義がある道具だけ、呼ぶ前に引数を検査する。定義が不正なら道具は呼ばず ERROR にする。
    schema = None if schemas is None else schemas.get(name)
    if schema is not None:
        try:
            checked = tool_args_check.check_tool_args(args, schema)
        except ValueError as e:
            return {"observation": f"ERROR: ツール定義が不正です: {e}", "ok": False}
        if not checked["ok"]:
            return {"observation": "ERROR: " + " ".join(checked["errors"])[:OBSERVATION_LIMIT], "ok": False}
    try:
        out = str(fn(args))
    except ValueError as e:
        return {"observation": f"ERROR: {e}", "ok": False}
    except Exception as e:  # 道具の内部の失敗（ファイルの読込みなど）も観察にし、実行全体は止めない
        return {"observation": f"ERROR: 道具の実行に失敗しました（{type(e).__name__}）", "ok": False}
    return {"observation": out[:OBSERVATION_LIMIT], "ok": True}


# {"責務":{"call_generate":"生成関数を呼ぶ。期限があり、関数が deadline を受け取れる時だけ渡す（U640）"},
#  "引数":{"prompt":"入力の文字列","generate":"生成関数","deadline":"time.monotonic の期限（None は無し）"},
#  "戻り値":"生成関数の出力","エラー":"期限を超えると BudgetExceeded","補足":"deadline を受け取らない従来の関数は、そのまま呼ぶ"}
def call_generate(prompt, generate, deadline):
    if deadline is not None:
        try:
            params = inspect.signature(generate).parameters
        except (TypeError, ValueError):
            params = {}
        if "deadline" in params:
            return generate(prompt, deadline=deadline)
    return generate(prompt)


# {"責務":{"need_run_id":"run_id が空でない文字列で、字数の上限内かを確かめる（W41）"},"引数":{"run_id":"要求の run_id"},"戻り値":"なし","エラー":"不正なら ValueError"}
def need_run_id(run_id):
    if not isinstance(run_id, str) or not (1 <= len(run_id) <= RUN_ID_LIMIT):
        raise ValueError(f"run_id は 1 から {RUN_ID_LIMIT} 字の文字列にしてください")


# {"責務":{"register_run":"実行の中断の旗を登録簿に足す（W41）"},"引数":{"run_id":"実行の名前（need_run_id を通ったもの）"},"戻り値":"中断の旗（立つと中断される）","エラー":"同じ run_id が実行中なら ValueError","副作用":"登録簿に旗を足す"}
def register_run(run_id):
    with RUN_LOCK:
        if run_id in RUN_INTERRUPTS:
            raise ValueError("同じ run_id の実行が動いています")
        flag = threading.Event()
        RUN_INTERRUPTS[run_id] = flag
        return flag


# {"責務":{"unregister_run":"終わった実行の旗を登録簿から外す（W41）"},"引数":{"run_id":"実行の名前"},"戻り値":"なし","エラー":"なし","副作用":"登録簿から外す（無ければ何もしない）"}
def unregister_run(run_id):
    with RUN_LOCK:
        RUN_INTERRUPTS.pop(run_id, None)


# {"責務":{"interrupt_run":"動いている実行に中断の旗を立てる（W41）"},"引数":{"run_id":"中断する実行の名前"},"戻り値":"旗を立てたら True、動いていなければ False","エラー":"なし","副作用":"旗を立てる"}
def interrupt_run(run_id):
    with RUN_LOCK:
        flag = RUN_INTERRUPTS.get(run_id)
    if flag is None:
        return False
    flag.set()
    return True


# {"責務":{"agent_interrupt_op":"動いている agent_run を次の段の前で止めるよう要求する（op: agent_interrupt。W41）"},"処理":["run_id の形を確かめる","登録簿に同じ名前の実行があれば中断の旗を立てる"],"引数":{"req":"{run_id: 中断する実行の名前}"},"戻り値":{"accepted":"旗を立てられたか（動いていない時は false）"},"エラー":"run_id が不正なら ValueError（INVALID_INPUT）","副作用":"中断の旗を立てる"}
def agent_interrupt_op(req):
    run_id = req.get("run_id") if isinstance(req, dict) else None
    need_run_id(run_id)
    return {"accepted": interrupt_run(run_id)}


# {"責務":{"run_flow":"目標を入れ、モデルの行動と道具の観察を上限まで繰り返す（Flow）。中断の確認で次の段の前に止まれる（W41）"},
#  "処理":["モデルに目標と transcript を渡す","行動が無ければ注意の観察を追記する","ACTION は道具を呼んで観察を追記する","FINAL で答えを返す","上限に達したら max_steps で返す","各段の前と道具の実行の前に中断を確かめ、中断なら status を interrupted で返す"],
#  "引数":{"goal":"目標","generate":"文字列を受け取り文字列を返す関数（Model）","max_steps":"1〜8 の整数","tools":"道具の許可","max_seconds":"時間の上限（省略可）","interrupted":"中断されたら真を返す関数（省略可）"},
#  "戻り値":{"status":"final・max_steps・budget・interrupted のいずれか","answer":"答えか null","steps":"各ステップの記録の一覧"},
#  "エラー":"目標・上限が不正なら ValueError"}
def run_flow(goal, generate, max_steps=DEFAULT_MAX_STEPS, tools=None, max_seconds=None, interrupted=None):
    # {"責務":{"run_flow":"目標を行動の列で解く。手数の上限と、任意の時間の上限（予算）を守る。中断の確認で次の段の前に止まれる（W41）"},"引数":{"goal":"目標","generate":"次の行を作る関数","max_steps":"手数の上限","tools":"道具の許可","max_seconds":"時間の上限（省略可）","interrupted":"中断の確認の関数（省略可）"},"戻り値":{"result":"状態（final・max_steps・budget・interrupted）と答え・行動の列"}}
    started = time.monotonic()
    goal = need_text(goal, "goal", MAX_GOAL)
    if not isinstance(max_steps, int) or isinstance(max_steps, bool) or not (1 <= max_steps <= MAX_STEPS_LIMIT):
        raise ValueError(f"max_steps は 1 から {MAX_STEPS_LIMIT} の整数にしてください")
    transcript = [f"GOAL: {goal}"]
    steps = []

    # {"責務":{"stop_requested":"中断の確認の関数があり、中断されているかを返す（W41）"},"引数":{},"戻り値":"中断されていれば真","エラー":"なし","副作用":"なし"}
    def stop_requested():
        return interrupted is not None and interrupted()

    for _ in range(max_steps):
        if stop_requested():  # 次の段の前に中断を確かめる（W41）
            steps.append({"kind": "interrupted", "action": None, "observation": "中断"})
            return {"status": "interrupted", "answer": None, "steps": steps}
        if max_seconds is not None and time.monotonic() - started > max_seconds:  # 時間の予算（U292）
            return {"status": "budget", "answer": None, "steps": steps}
        try:
            out = call_generate("\n".join(transcript) + "\n", generate, started + max_seconds if max_seconds is not None else None)
        except BudgetExceeded:  # 一回の生成の途中で予算を超えた（U640）
            return {"status": "budget", "answer": None, "steps": steps}
        line = parse_line(out)
        if line["kind"] == "final":
            steps.append({"kind": "final", "action": None, "observation": None})
            return {"status": "final", "answer": line["body"].strip(), "steps": steps}
        if line["kind"] == "none":
            obs = "NOTE: 行動が無いので、ACTION か FINAL で答えてください"
            steps.append({"kind": "none", "action": None, "observation": obs})
            transcript.append(obs)
            continue
        if stop_requested():  # 生成の間に中断されたら、道具は実行しない（W41）
            steps.append({"kind": "interrupted", "action": None, "observation": "中断"})
            return {"status": "interrupted", "answer": None, "steps": steps}
        result = call_tool(line["body"], tools)
        steps.append({"kind": "action", "action": line["body"], "observation": result["observation"]})
        transcript.append(f"{ACTION_PREFIX}{line['body']}")
        transcript.append(f"OBSERVATION: {result['observation']}")
    return {"status": "max_steps", "answer": None, "steps": steps}


# {"責務":{"plan_tool_hint":"計画の入口。道具の一覧があり、質問に合う道具が選ばれた時だけ、その道具名を返す（U665）"},
#  "引数":{"goal":"目標（質問文）","catalog":"{name, description} の一覧。None なら選ばない"},"戻り値":"道具名。一覧が無い・空・下限未満なら None",
#  "エラー":"一覧の形が不正なら ValueError（tool_select.select_tool と同じ）","副作用":"なし"}
def plan_tool_hint(goal, catalog):
    if catalog is None:
        return None
    picked = tool_select.select_tool(goal, catalog)
    return None if picked is None else picked["name"]


# {"責務":{"agent_run":"N-gram の成果物を Model にして、目標を Flow で実行する（op: agent_run）"},
#  "引数":{"req":"goal・model_dir・max_steps・max_new_tokens・seed・tools_declaration（道具の宣言ファイルのパス、省略可。U466）・tool_catalog（{name, description} の一覧、省略可。U665）"},"戻り値":{"result":"run_flow の結果"},
#  "エラー":"不正な入力は ValueError（INVALID_INPUT）。宣言の誤り（未知の handler・同名など）も ValueError","副作用":{"ファイル":"tools_declaration の宣言ファイルを読むだけ"}}
def agent_run(req):
    goal = req.get("goal")
    max_steps = req.get("max_steps", DEFAULT_MAX_STEPS)
    max_new = req.get("max_new_tokens", 64)
    seed = req.get("seed", 0)
    if not isinstance(max_new, int) or isinstance(max_new, bool) or not (1 <= max_new <= MAX_NEW_LIMIT):
        raise ValueError(f"max_new_tokens は 1 から {MAX_NEW_LIMIT} の整数にしてください")
    model_dir = req.get("model_dir")
    if not isinstance(model_dir, str) or not model_dir:
        raise ValueError("model_dir は空でない文字列にしてください")

    # {"責務":{"generate":"N-gram で次の行を作る。deadline があれば字の間で予算を確かめる（U640）"},"引数":{"prompt":"入力","deadline":"期限（省略可）"},"戻り値":"生成した文字列","エラー":"期限超過は BudgetExceeded"}
    def generate(prompt, deadline=None):
        # 同じ成果物と seed で、同じ入力には同じ出力を返す（再現性）
        res = ngram.ngram_generate({"model_dir": model_dir, "prompt": prompt,
                                    "max_new_tokens": max_new, "seed": seed, "deadline": deadline})
        return res["text"]

    # 道具の許可リストは固定の二つに、この実行の N-gram 生成を足したもの
    # 宣言の道具（tools_declaration の指定が有った時だけ）は、既存の TOOLS へ合流させた辞書を許可の基にする（U466）
    if "tools_declaration" in req:
        decl_path = req["tools_declaration"]
        if not isinstance(decl_path, str) or not decl_path:
            raise ValueError("tools_declaration は空でない文字列（宣言ファイルのパス）にしてください")
        allowed = merge_declared_tools(TOOLS, load_tool_declarations(decl_path))
    else:
        allowed = dict(TOOLS)
    allowed["ngram_generate"] = lambda args: ngram.ngram_generate({
        "model_dir": model_dir, "prompt": args.get("prompt"),
        "max_new_tokens": max_new, "seed": seed})["text"]
    # dataset_check は、要求の datasets に書かれたファイルだけを読める（それ以外は拒否）
    allowed["dataset_check"] = make_dataset_tool(req.get("datasets", []))
    # eval_table は、要求の model_dirs と datasets の中のものだけを評価する（神経の成果物は agent からは評価しない）
    # パッケージの道具は、package_dir が指定された時だけ加える（画像は image_out_dir の中にだけ書く）
    if "package_dir" in req:
        allowed.update(make_package_tools(req["package_dir"], req.get("image_out_dir")))
    if "model_dirs" in req:  # 指定された時だけ道具に加える（指定が無い要求は従来どおり）
        allowed["eval_table"] = make_eval_tool(req["model_dirs"], req.get("datasets", []))
        # 学習しない検索（rule_run・bm25_search）も、同じ model_dirs の中の成果物だけに使える
        allowed.update(make_rule_tools(req["model_dirs"]))
    # tools が指定された時は、その名前の道具だけに絞る（知らない名前は拒否する）
    if "tools" in req:
        wanted = req["tools"]
        if not isinstance(wanted, list) or not all(isinstance(n, str) for n in wanted):
            raise ValueError("tools は道具の名前の配列にしてください")
        unknown = [n for n in wanted if n not in allowed]
        if unknown:
            raise ValueError(f"この要求では使えない道具です: {', '.join(unknown)}")
        allowed = {n: allowed[n] for n in wanted}
    max_seconds = req.get("max_seconds")
    if max_seconds is not None and (isinstance(max_seconds, bool) or not isinstance(max_seconds, (int, float))
                                    or not 0 < max_seconds <= 600):
        raise ValueError("max_seconds は 0 より大きく 600 以下の数にしてください")
    # run_id が有れば中断の旗を登録する（agent_interrupt から立てられる。W41）。終わったら必ず外す
    run_id = req.get("run_id")
    flag = None
    if run_id is not None:
        need_run_id(run_id)
        flag = register_run(run_id)
    try:
        result = run_flow(goal, generate, max_steps, tools=allowed, max_seconds=max_seconds,
                          interrupted=flag.is_set if flag is not None else None)
    finally:
        if run_id is not None:
            unregister_run(run_id)
    # 道具の一覧（tool_catalog）があり、質問に合う道具が選ばれた時だけ、計画の情報として道具名を添える（U665）
    hint = plan_tool_hint(goal, req.get("tool_catalog"))
    if hint is not None:
        result["selected_tool"] = hint
    return result



# 画面（gui/agent）に出す、agent_run の中で固定で許可される道具の名前（package_* は package_dir が要るため画面からは出さない）
SCREEN_FIXED_TOOLS = ("ngram_generate", "dataset_check", "eval_table", "rule_run", "bm25_search")


# {"責務":{"agent_tools_op":"エージェントの画面に出す道具の名前の一覧を返す（op: agent_tools）。TOOLS の名前と固定の道具の名前を、宣言の順に並べる"},
#  "処理":["TOOLS の名前を順に取る","SCREEN_FIXED_TOOLS の名前を後ろに足す（同名は一度だけ）"],
#  "引数":{"req":"空の辞書（読むだけ）"},"戻り値":{"tools":"道具の名前の文字列の配列"},"副作用":"なし"}
def agent_tools_op(req):
    names = []
    for name in list(TOOLS) + list(SCREEN_FIXED_TOOLS):
        if name not in names:
            names.append(name)
    return {"tools": names}
