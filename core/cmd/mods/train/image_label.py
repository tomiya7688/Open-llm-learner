# 画像からラベルを決める判断（画像分類）。画像を 4×4 の格子に平均して特徴にし、線形分類器で一つのラベルを返す。
# {"責務":{"image_label":"画像と判断ラベルの組から学習し、画像を一つ受けてラベルを予測する（判断 Task の画像入力）"},
#  "処理":["画像を 4×4 の格子に平均する（大きさによらず特徴の長さは一定）","線形分類器で softmax を学習する","保存と読込みは config.json と model.pt（形式 open-llm-learner.image-label 版 1）"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"学習と保存は out_dir に書く"}}
import json
import math
import os

import torch
import torch.nn.functional as F

import atomic_io
import img2txt

FORMAT = "open-llm-learner.image-label"
FORMAT_VERSION = "1"
GRID = 4  # 格子の一辺（4×4 に平均する）


# {"責務":{"features":"画素（濃淡 H×W か色 H×W×3）を 4×4 の格子に平均し、一列の特徴にする"},
#  "引数":{"pixels":"画像の配列","channels":"1 か 3"},"戻り値":{"x":"(GRID*GRID*channels,) の浮動小数点"},
#  "エラー":"画像の形が違う時は ValueError（img2txt の検査に従う）"}
def features(pixels, channels, vit_dir=None):
    if vit_dir is not None:
        # ViT の特徴（トークンの平均）。ViT は凍結し、学習と予測で同じ特徴を使う（U188）
        import vit_encoder
        feats = vit_encoder.vit_features({"model_dir": vit_dir, "pixels": pixels})["features"]
        return torch.tensor(feats, dtype=torch.float32).mean(dim=0)
    t = torch.tensor(pixels, dtype=torch.float32) / 255.0
    if channels == 1:
        if t.dim() != 2:
            raise ValueError("濃淡の画像は H×W の二次元配列にしてください")
        t = t.unsqueeze(-1)
    elif channels == 3:
        if t.dim() != 3 or t.shape[-1] != 3:
            raise ValueError("色の画像は H×W×3（RGB）の配列にしてください")
    else:
        raise ValueError("channels は 1（濃淡）か 3（色）にしてください")
    if t.shape[0] < 1 or t.shape[1] < 1:
        raise ValueError("画像が空です")
    chw = t.permute(2, 0, 1).unsqueeze(0)  # (1, C, H, W)
    pooled = F.adaptive_avg_pool2d(chw, (GRID, GRID))  # (1, C, 4, 4)
    return pooled.reshape(-1)


# {"責務":{"train":"画像とラベルの組から線形分類器を学習する"},
#  "引数":{"rows":"[(pixels, label)] の並び","labels":"ラベルの一覧","channels":"1 か 3","steps":"学習の回数","lr":"学習率","seed":"乱数の種"},
#  "戻り値":{"weight":"重み（labels × 特徴）","bias":"バイアス","final_loss":"最後の損失"}}
def train(rows, labels, channels, steps, lr, seed, vit_dir=None):
    torch.manual_seed(seed)
    index = {lab: i for i, lab in enumerate(labels)}
    x = torch.stack([features(p, channels, vit_dir) for p, _ in rows])
    y = torch.tensor([index[lab] for _, lab in rows], dtype=torch.long)
    layer = torch.nn.Linear(x.shape[1], len(labels))
    opt = torch.optim.Adam(layer.parameters(), lr=lr)
    final = float("nan")
    for _ in range(steps):
        opt.zero_grad()
        loss = F.cross_entropy(layer(x), y)
        loss.backward()
        opt.step()
        final = float(loss.detach())
    return {"weight": layer.weight.detach(), "bias": layer.bias.detach(), "final_loss": final}


# {"責務":{"image_label_train":"画像と判断ラベルの組で学習し、成果物を out_dir に書く（op: image_label_train）"},
#  "引数":{"req":"dataset（JSON の配列で {pixels, label} の並び）・out_dir・steps（1〜5000、既定 200）・lr（既定 0.05）・seed"},
#  "戻り値":{"out_dir":"保存先","examples":"組の数","labels":"ラベルの数","final_loss":"最後の損失"},
#  "エラー":"不正な入力は ValueError"}
def image_label_train(req):
    with open(req["dataset"], encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list) or len(data) < 2:
        raise ValueError("dataset は 2 件以上の {pixels, label} の配列にしてください")
    steps = int(req.get("steps", 200))
    lr = float(req.get("lr", 0.05))
    if not (1 <= steps <= 5000) or not (lr > 0 and math.isfinite(lr)):
        raise ValueError("steps は 1〜5000、lr は正の有限な数にしてください")
    if not isinstance(data[0], dict):
        raise ValueError("各行は {pixels, label} の辞書にしてください")
    channels = img2txt.image_channels(data[0].get("pixels"))
    rows = []
    for r in data:
        if not isinstance(r, dict) or not isinstance(r.get("label"), str) or not r["label"]:
            raise ValueError("各行には空でない label が必要です")
        if img2txt.image_channels(r.get("pixels")) != channels:
            raise ValueError("濃淡の画像と色の画像を一つの学習に混ぜないでください")
        rows.append((r["pixels"], r["label"]))
    labels = sorted({lab for _, lab in rows})
    if len(labels) < 2:
        raise ValueError("判断のラベルは 2 種類以上にしてください")
    encoder, vit_dir = img2txt._encoder_option(req)
    res = train(rows, labels, channels, steps, lr, img2txt._int_field(req, "seed", 0), vit_dir)
    out = req["out_dir"]
    os.makedirs(out, exist_ok=True)
    cfg = {"format": FORMAT, "format_version": FORMAT_VERSION, "labels": labels,
           "channels": channels, "grid": GRID, "arch": "image-label", "encoder": encoder}
    if vit_dir:
        cfg["vit_dir"] = vit_dir
    # model.pt と config.json は一組で置き換える（途中で止まっても新旧が混ざらない。U430）
    atomic_io.atomic_save_model_pair(out, {"weight": res["weight"], "bias": res["bias"]}, cfg,
                                     json_kwargs={"ensure_ascii": False, "indent": 2, "sort_keys": True})
    return {"out_dir": out, "examples": len(rows), "labels": len(labels), "final_loss": res["final_loss"]}


# {"責務":{"_load":"image-label の成果物を読み、ラベル・重み・バイアス・チャネル数を返す"},
#  "引数":{"model_dir":"成果物のフォルダ"},"戻り値":{"labels":"ラベル","weight":"重み","bias":"バイアス","channels":"1 か 3"},
#  "エラー":"形式・版が違う時は ValueError"}
def _load(model_dir):
    try:
        with open(os.path.join(model_dir, "config.json"), encoding="utf-8") as f:
            cfg = json.load(f)
        state = torch.load(os.path.join(model_dir, "model.pt"), map_location="cpu", weights_only=True)
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"image-label の成果物を読めません: {exc}") from exc
    if cfg.get("format") != FORMAT or cfg.get("format_version") != FORMAT_VERSION:
        raise ValueError("image-label の成果物の形式・版が違います")
    # 古い成果物は encoder が無いので線形の埋め込みとして読む
    vit_dir = cfg.get("vit_dir") if cfg.get("encoder", "linear") == "vit" else None
    return cfg["labels"], state["weight"], state["bias"], int(cfg["channels"]), vit_dir


# {"責務":{"image_label_predict":"画像一つからラベルと確率を返す（op: image_label_predict）"},
#  "引数":{"req":"model_dir・pixels"},"戻り値":{"label":"ラベル","probability":"確率"},
#  "エラー":"成果物・画像の誤りは ValueError"}
def image_label_predict(req):
    labels, weight, bias, channels, vit_dir = _load(req.get("model_dir"))
    return _predict(labels, weight, bias, channels, req.get("pixels"), vit_dir)


# {"責務":{"_predict":"読込み済みの重みで画像一つのラベルと確率を求める"},
#  "引数":{"labels":"ラベル","weight":"重み","bias":"バイアス","channels":"チャネル数","pixels":"画像"},
#  "戻り値":{"label":"ラベル","probability":"確率"},"エラー":"画像の誤りは ValueError"}
def _predict(labels, weight, bias, channels, pixels, vit_dir=None):
    x = features(pixels, channels, vit_dir)
    with torch.no_grad():
        probs = F.softmax(F.linear(x, weight, bias), dim=0)
    best = int(torch.argmax(probs))
    return {"label": labels[best], "probability": float(probs[best])}


# {"責務":{"image_label_evaluate":"画像とラベルの組で正解率を返す（op: image_label_evaluate）"},
#  "引数":{"req":"model_dir と dataset（{pixels, label} の JSON 配列）"},"戻り値":{"accuracy":"正解率","rows":"行数"},
#  "エラー":"成果物・データの誤りは ValueError"}
def image_label_evaluate(req):
    with open(req.get("dataset"), encoding="utf-8") as f:
        rows = json.load(f)
    if not isinstance(rows, list) or not rows:
        raise ValueError("dataset は {pixels, label} の配列にしてください")
    labels, weight, bias, channels, vit_dir = _load(req.get("model_dir"))
    correct = sum(1 for r in rows if _predict(labels, weight, bias, channels, r["pixels"], vit_dir)["label"] == r["label"])
    return {"accuracy": correct / len(rows), "rows": len(rows)}


# {"責務":{"image_label_report":"画像とラベルの組で、判断の詳細（正解率・ラベル別の指標・混同行列）を返す（op: image_label_report）"},
#  "処理":["成果物を読み、各画像を予測する","judgment.report_from で指標を組む"],
#  "引数":{"req":"model_dir と dataset（{pixels, label} の JSON 配列）"},
#  "戻り値":{"accuracy":"正解率","rows":"行数","labels":"ラベルごとの指標","confusion":"混同行列"},
#  "エラー":"成果物・データの誤りは ValueError"}
def image_label_report(req):
    import judgment
    with open(req.get("dataset"), encoding="utf-8") as f:
        rows = json.load(f)
    if not isinstance(rows, list) or not rows:
        raise ValueError("dataset は {pixels, label} の配列にしてください")
    labels, weight, bias, channels, vit_dir = _load(req.get("model_dir"))
    pairs = [(r["label"], _predict(labels, weight, bias, channels, r["pixels"], vit_dir)["label"]) for r in rows]
    return judgment.report_from(pairs)
