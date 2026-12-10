# エージェントの組み立てと周辺スクリプト（U264）。利用者の設定ファイル（JSON）から道具・目標・成果物を読み、実行して行動の記録を残す。
# {"責務":{"module":"設定ファイルを検査して agent_run の要求にし、実行の記録（行動の列）を JSONL に書く"},
#  "処理":["設定の鍵と型を検査し、道具の名前を許可の範囲に絞る","agent_run を呼ぶ","行動の記録を 1 行 1 件の JSONL にする"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"log を指定された時だけ書く"}}
import json
import os

import agent

CONFIG_KEYS = ("goal", "model_dir", "max_steps", "max_new_tokens", "seed", "tools", "datasets", "model_dirs",
               "package_dir", "image_out_dir")
MAX_TOOLS = 16


def load_config(path):
    # {"責務":{"load_config":"設定ファイルを読み、鍵・型を検査して agent_run の要求を返す"},"引数":{"path":"設定ファイル（JSON）"},"戻り値":{"req":"agent_run の要求"},"エラー":{"ValueError":"JSON が辞書でない、未知の鍵がある、型が違う時"}}
    with open(path, encoding="utf-8") as f:
        cfg = json.load(f)
    if not isinstance(cfg, dict):
        raise ValueError("設定は JSON のオブジェクトにしてください")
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
    return dict(cfg)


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
