# 外部アプリ向けの書き出し（U716）。Ollama の Modelfile と LM Studio のフォルダ配置を作る。
# {"責務":{"module":"成果物を GGUF にして、ollama（Modelfile）または lm_studio（publisher/model/ の配置）の形で out_dir へ書き出す"},
#  "処理":["target・model_dir・out_dir を検査する","GGUF は model_dir の既存の .gguf を使い、無ければ既存の export_gguf（write_gguf）で作る","target ごとの exporter が配置を書く"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"out_dir に GGUF・Modelfile を書く"},
#  "補足":["Ollama・LM Studio の実機への取り込みは行わない（形を作るだけ）","GGUF にできない成果物は理由付きで ValueError にする（黙って別の形にしない）"]}
import json
import os
import shutil

TARGETS = ("ollama", "lm_studio")
PUBLISHER = "open-llm-learner"  # LM Studio の publisher 階層の名前


# {"責務":{"_model_name":"成果物のフォルダ名から、書き出し先で使う名前を作る"},
#  "引数":{"model_dir":"成果物のフォルダ"},"戻り値":"名前（英数・ハイフン・下線・ドットだけ。空なら model）","エラー":"なし"}
def _model_name(model_dir):
    base = os.path.basename(os.path.normpath(model_dir))
    name = "".join(c if c.isalnum() or c in "-_." else "-" for c in base).strip(".-")
    return name or "model"


# {"責務":{"_write_gguf"():"既存の export_gguf で成果物を GGUF にする（試験では差し替えられる）"},
#  "引数":{"model_dir":"成果物のフォルダ","out_path":"書く GGUF のパス"},"戻り値":"export_gguf の結果","エラー":"成果物が GGUF にできない時は ValueError"}
def _write_gguf(model_dir, out_path):
    import trainer  # torch を使うため、必要になるまで読み込まない
    return trainer.export_gguf({"model_dir": model_dir, "out_path": out_path})


# {"責務":{"_gguf_for"():"out_path に GGUF を用意する"},
#  "処理":["model_dir に .gguf が一つだけあればコピーする（複数は曖昧なので拒否）","無ければ export_gguf で作る","作れなければ理由付きで拒否する"],
#  "引数":{"model_dir":"成果物のフォルダ","out_path":"GGUF の置き場"},"戻り値":"out_path","副作用":{"ファイル":"out_path を書く"},
#  "エラー":"GGUF にできない時は ValueError（理由を含む）"}
def _gguf_for(model_dir, out_path):
    found = sorted(n for n in os.listdir(model_dir) if n.lower().endswith(".gguf"))
    if len(found) > 1:
        raise ValueError("model_dir に .gguf が複数あります。一つにしてください: " + ", ".join(found))
    if found:
        shutil.copyfile(os.path.join(model_dir, found[0]), out_path)
        return out_path
    try:
        _write_gguf(model_dir, out_path)
    except ImportError as exc:
        raise ValueError("GGUF を作れません（torch が使えません）: " + str(exc)) from exc
    except ValueError as exc:
        raise ValueError("GGUF にできない成果物のため、書き出しを拒否します: " + str(exc)) from exc
    return out_path


# {"責務":{"_settings"():"成果物の config.json から Modelfile の PARAMETER を決める"},
#  "引数":{"model_dir":"成果物のフォルダ"},"戻り値":"PARAMETER の行の一覧（num_ctx は config の context、temperature は生成の既定 0.8）",
#  "エラー":"config.json が壊れている時は ValueError"}
def _settings(model_dir):
    lines = ["PARAMETER temperature 0.8"]
    path = os.path.join(model_dir, "config.json")
    if os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as f:
                cfg = json.load(f)
        except ValueError as exc:
            raise ValueError("config.json が JSON として読めません") from exc
        ctx = cfg.get("context") if isinstance(cfg, dict) else None
        if isinstance(ctx, int) and not isinstance(ctx, bool) and ctx > 0:
            lines.insert(0, f"PARAMETER num_ctx {ctx}")
    return lines


# {"責務":{"export_ollama":"Ollama 用に model.gguf と Modelfile を out_dir へ書く"},
#  "処理":["GGUF を out_dir/model.gguf に用意する","FROM ./model.gguf、PARAMETER（config 由来）、TEMPLATE（続きを書くだけの {{ .Prompt }}）を持つ Modelfile を書く"],
#  "引数":{"model_dir":"成果物のフォルダ","out_dir":"書き出し先のフォルダ（無ければ作る）"},
#  "戻り値":{"target":"ollama","modelfile":"Modelfile のパス","gguf":"GGUF のパス","from":"FROM の値"},"副作用":{"ファイル":"out_dir に書く"},"エラー":"GGUF にできない時は ValueError"}
def export_ollama(model_dir, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    gguf = _gguf_for(model_dir, os.path.join(out_dir, "model.gguf"))
    lines = ["FROM ./model.gguf"] + _settings(model_dir) + ['TEMPLATE """{{ .Prompt }}"""']
    modelfile = os.path.join(out_dir, "Modelfile")
    with open(modelfile, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return {"target": "ollama", "modelfile": modelfile, "gguf": gguf, "from": "./model.gguf"}


# {"責務":{"export_lm_studio":"LM Studio の取り込みの配置 out_dir/<publisher>/<model>/<model>.gguf を書く"},
#  "引数":{"model_dir":"成果物のフォルダ","out_dir":"書き出し先のフォルダ（無ければ作る）"},
#  "戻り値":{"target":"lm_studio","gguf":"GGUF のパス","publisher":"publisher 名","model":"model 名"},"副作用":{"ファイル":"out_dir に書く"},"エラー":"GGUF にできない時は ValueError"}
def export_lm_studio(model_dir, out_dir):
    name = _model_name(model_dir)
    folder = os.path.join(out_dir, PUBLISHER, name)
    os.makedirs(folder, exist_ok=True)
    gguf = _gguf_for(model_dir, os.path.join(folder, name + ".gguf"))
    return {"target": "lm_studio", "gguf": gguf, "publisher": PUBLISHER, "model": name}


EXPORTERS = {"ollama": export_ollama, "lm_studio": export_lm_studio}


# {"責務":{"runtime_export":"op: runtime_export。外部アプリ向けの書き出し口"},
#  "処理":["target・model_dir・out_dir を検査する","target の exporter を呼ぶ"],
#  "引数":{"req":"target（ollama か lm_studio）・model_dir（成果物のフォルダ）・out_dir（書き出し先）"},
#  "戻り値":"exporter の結果の辞書","副作用":{"ファイル":"out_dir に書く"},
#  "エラー":"未知の target・文字列でない値・model_dir が無い時・GGUF にできない時は ValueError"}
def runtime_export(req):
    if not isinstance(req, dict):
        raise ValueError("要求は辞書にしてください")
    target = req.get("target")
    if target not in TARGETS:
        raise ValueError("target は " + " か ".join(TARGETS) + " にしてください")
    for key in ("model_dir", "out_dir"):
        if not isinstance(req.get(key), str) or not req[key]:
            raise ValueError(f"{key} は空でない文字列にしてください")
    if not os.path.isdir(req["model_dir"]):
        raise ValueError("model_dir（成果物のフォルダ）がありません")
    return EXPORTERS[target](req["model_dir"], req["out_dir"])
