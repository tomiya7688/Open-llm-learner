# エージェントの組み立てと周辺スクリプト（U264）。利用者の設定ファイル（JSON）から道具・目標・成果物を読み、実行して行動の記録を残す。
# {"責務":{"module":"設定ファイルを検査して agent_run の要求にし、実行の記録（行動の列）を JSONL に書く"},
#  "処理":["設定の鍵と型を検査し、道具の名前を許可の範囲に絞る","tools_declaration（道具の宣言ファイル）を設定ファイルの場所を基に解決する（U466）","agent_run を呼ぶ","行動の記録を 1 行 1 件の JSONL にする"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"log を指定された時だけ書く"}}
import json
import os

import agent

CONFIG_KEYS = ("goal", "model_dir", "max_steps", "max_new_tokens", "seed", "tools", "datasets", "model_dirs",
               "package_dir", "image_out_dir", "tools_declaration", "register_declarations")
MAX_TOOLS = 16
_REGISTERED = {}  # 永続登録した宣言ファイルの絶対パス -> 追加した道具名（同じ宣言の再読込を通すための記録）


def load_config(path):
    # {"責務":{"load_config":"設定ファイルを読み、鍵・型を検査して agent_run の要求を返す。tools_declaration は設定ファイルの場所を基にした絶対パスにする"},"引数":{"path":"設定ファイル（JSON）"},"戻り値":{"req":"agent_run の要求"},"エラー":{"ValueError":"JSON が辞書でない、未知の鍵がある、型が違う時"}}
    with open(path, encoding="utf-8") as f:
        cfg = json.load(f)
    if not isinstance(cfg, dict):
        raise ValueError("設定は JSON のオブジェクトにしてください")
    if cfg.get("review_preset") is not None:  # 夜間コードレビューの組（U980）。組を選んだ時だけ目標の既定を入れる
        import night_review  # 組を選んだ時だけ読む（学習側の依存を既定では読まない）
        cfg = night_review.expand_agent_config(cfg)
    unknown = set(cfg) - set(CONFIG_KEYS)
    if unknown:
        raise ValueError(f"未知の設定です: {', '.join(sorted(unknown))}")
    if not isinstance(cfg.get("goal"), str) or not cfg.get("goal"):
        raise ValueError("goal は空でない文字列にしてください")
    if not isinstance(cfg.get("model_dir"), str) or not cfg.get("model_dir"):
        raise ValueError("model_dir は空でない文字列にしてください")
    if "tools" in cfg:
        tools = cfg["tools"]
        if not isinstance(tools, list) or not 1 <= len(tools) <= MAX_TOOLS:
            raise ValueError(f"tools は 1 から {MAX_TOOLS} 個の道具の名前の配列にしてください")
    req = dict(cfg)
    if "tools_declaration" in cfg:
        decl = cfg["tools_declaration"]
        if not isinstance(decl, str) or not decl:
            raise ValueError("tools_declaration は空でない文字列（宣言ファイルのパス）にしてください")
        # 相対パスは設定ファイルの置き場所を基にする（絶対パスならそのまま）
        req["tools_declaration"] = os.path.join(os.path.dirname(os.path.abspath(path)), decl)
    if "register_declarations" in cfg:
        flag = cfg["register_declarations"]
        if not isinstance(flag, bool):
            raise ValueError("register_declarations は真偽値にしてください")
        if flag and "tools_declaration" not in cfg:
            raise ValueError("register_declarations には tools_declaration が必要です")
        del req["register_declarations"]
        if flag:
            _register_once(req.pop("tools_declaration"))  # 登録後は TOOLS に入るので、実行時の合流（同名拒否になる）は使わない
    return req


# {"責務":{"_register_once":"宣言ファイルを agent.TOOLS へ永続登録する。同じファイルの 2 回目以降は何もしない（U516）"},
#  "処理":["同じ絶対パスを登録済みなら何もしない","未登録なら agent.register_tool_declarations を呼び、追加した名前を記録する"],
#  "引数":{"path":"宣言ファイルのパス"},"戻り値":{"型":"なし"},
#  "副作用":{"agent.TOOLS":"全件が通った時だけ道具が増える（以後この処理の間は残る）"},"エラー":"宣言の誤り・同名は ValueError（TOOLS は変わらない）"}
def _register_once(path):
    key = os.path.abspath(path)
    if key in _REGISTERED and all(n in agent.TOOLS for n in _REGISTERED[key]):
        return
    _REGISTERED[key] = agent.register_tool_declarations(path)


def write_log(result, path):
    # {"責務":{"write_log":"実行の記録を 1 行 1 件の JSONL で書く（最後の行は結果の要約）"},"引数":{"result":"agent_run の結果","path":"出力先"},"戻り値":{"lines":"書いた行数"},"副作用":{"ファイル":"path を書く"}}
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    rows = [{"kind": "step", "index": i, "step_kind": step["kind"], "action": step["action"],
             "observation": step["observation"]} for i, step in enumerate(result["steps"], start=1)]
    rows.append({"kind": "summary", "status": result["status"], "answer": result["answer"],
                 "steps": len(result["steps"])})
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return len(rows)


def run_config(path, log=None):
    # {"責務":{"run_config":"設定ファイルからエージェントを実行し、必要なら行動の記録を書く"},"処理":["設定を読む","agent_run を呼ぶ","log が指定されていれば記録を書く"],"引数":{"path":"設定ファイル","log":"記録の出力先（省略可）"},"戻り値":{"result":"agent_run の結果"},"エラー":{"ValueError":"設定が不正な時"}}
    req = load_config(path)
    result = agent.agent_run(req)
    if log:
        write_log(result, log)
    return result


def agent_config_op(req):
    # {"責務":{"agent_config_op":"要求の config（設定ファイル）と log（任意）から run_config を実行する（op: agent_config_run）"},"引数":{"req":"config・log（省略可）"},"戻り値":{"result":"agent_run の結果"},"エラー":{"ValueError":"config が無い・不正な時"}}
    config = req.get("config")
    if not isinstance(config, str) or not config:
        raise ValueError("config は設定ファイルのパス（空でない文字列）にしてください")
    log = req.get("log")
    if log is not None and (not isinstance(log, str) or not log):
        raise ValueError("log は空でない文字列にしてください")
    return run_config(config, log)
