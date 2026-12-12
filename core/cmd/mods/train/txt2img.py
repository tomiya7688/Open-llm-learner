# 文字から画像を作る（txt2img）。文字の列の後に区切りを置き、画像を量子化した画素の列を順に予測する（自己回帰）。
# {"責務":{"module":"文から小さな灰色画像を作る言語モデル。学習・生成・評価と成果物の保存を持つ"},
#  "処理":["文のバイト・区切り・画素（量子化した濃淡）を一列にし、次の値を予測する Transformer で学習する","生成は、文と区切りの後の画素を一つずつ選ぶ"]}
import judgment
import json
import math
import os
import random

import torch
import torch.nn.functional as F

FORMAT = "open-llm-learner.txt2img"  # 成果物の形式名（config.json の format）
FORMAT_VERSION = "1"
SEP = 256  # 文と画像の区切り
LEVELS = 8  # 画素の段階数（0〜255 を 8 段階に量子化する）
PIX0 = 257  # 画素の最初の番号（PIX0 + 段階）
VOCAB = PIX0 + LEVELS
MAX_TEXT = 64  # 文のバイト数の上限
MAX_PIXELS = 64  # 画素の数（縦 × 横）の既定の上限
MAX_PIXELS_LIMIT = 256  # 学習で指定できる画素の上限（U225）
MAX_SEQ = 2048  # 学習の系列（文・区切り・画素のトークン）の長さの上限（計算量の上限）


def _quantize(v):
    # {"責務":{"_quantize":"0〜255 の濃淡を段階（0〜LEVELS-1）に写す"},"引数":{"v":"濃淡（0〜255 の整数）"},"戻り値":"段階（int）"}
    return min(LEVELS - 1, v * LEVELS // 256)


def _dequantize(q):
    # {"責務":{"_dequantize":"段階を、その段階の中央の濃淡（0〜255）に戻す"},"引数":{"q":"段階"},"戻り値":"濃淡（int）"}
    return int((q + 0.5) * 256 / LEVELS)


def _check_pixels(pixels, limit=MAX_PIXELS):
    # {"責務":{"_check_pixels":"画素の形を確かめ、縦・横・チャネル数を返す（濃淡は 2 次元、色は各画素 3 要素の 3 次元）"},"引数":{"pixels":"画素の 2 次元配列"},
    #  "戻り値":{"h":"縦","w":"横","channels":"1（濃淡）か 3（RGB）"},"エラー":"形や値が違えば ValueError"}
    if not isinstance(pixels, list) or not pixels or not all(isinstance(r, list) for r in pixels):
        raise ValueError("pixels は空でない 2 次元配列にしてください")
    h, w = len(pixels), len(pixels[0])
    if w == 0 or any(len(r) != w for r in pixels):
        raise ValueError("pixels の行の長さが揃っていません")
    if h * w > limit:
        raise ValueError(f"画素は {limit} 個までです")
    channels = 3 if isinstance(pixels[0][0], list) else 1
    for r in pixels:
        for v in r:
            if channels == 3:
                if not isinstance(v, list) or len(v) != 3:
                    raise ValueError("色の画像は、各画素を 3 要素（RGB）にしてください")
                values = v
            else:
                values = [v]
            for x in values:
                if not isinstance(x, int) or isinstance(x, bool) or not (0 <= x <= 255):
                    raise ValueError("画素は 0〜255 の整数にしてください")
    return h, w, channels


def _read_pgm(path):
    # {"責務":{"_read_pgm":"ASCII の PGM（P2・maxval 255）を読み、画素の二次元配列を返す"},"引数":{"path":"PGM のファイル"},
    #  "戻り値":"画素の二次元配列（0〜255 の整数）","エラー":"形式が違えば ValueError"}
    # コメント（#から行末まで）は、UTF-8 の文字を含んでいても読み飛ばす。数値の部分は ASCII
    with open(path, "rb") as f:
        raw = f.read()
    lines = [line.split(b"#", 1)[0] for line in raw.split(b"\n")]
    try:
        tokens = b" ".join(lines).decode("ascii").split()
    except UnicodeDecodeError:
        raise ValueError(f"PGM の数値の部分は ASCII にしてください: {os.path.basename(path)}")
    if len(tokens) < 4 or tokens[0] != "P2":
        raise ValueError(f"PGM（P2）の形式ではありません: {os.path.basename(path)}")
    try:
        w, h, maxval = int(tokens[1]), int(tokens[2]), int(tokens[3])
        values = [int(t) for t in tokens[4:]]
    except ValueError:
        raise ValueError(f"PGM の数値が不正です: {os.path.basename(path)}")
    if maxval != 255 or w < 1 or h < 1 or len(values) != w * h:
        raise ValueError(f"PGM の大きさ・maxval（255）が不正です: {os.path.basename(path)}")
    return [values[r * w:(r + 1) * w] for r in range(h)]


def _folder_rows(folder):
    # {"責務":{"_folder_rows":"フォルダの 名前.txt（説明文）と 名前.pgm（画像）の組を、名前の昇順に {text, pixels} の行にする"},
    #  "引数":{"folder":"データのフォルダ"},"戻り値":"{text, pixels} の一覧",
    #  "エラー":"txt に対応する pgm が無い・pgm が不正・組が一つも無い時は ValueError"}
    names = sorted(f[:-4] for f in os.listdir(folder) if f.endswith(".txt"))
    if not names:
        raise ValueError("フォルダに 名前.txt（説明文）と 名前.pgm（画像）の組がありません")
    rows = []
    for name in names:
        pgm = os.path.join(folder, name + ".pgm")
        if not os.path.isfile(pgm):
            raise ValueError(f"{name}.txt に対応する {name}.pgm がありません")
        with open(os.path.join(folder, name + ".txt"), encoding="utf-8") as f:
            text = f.read().strip()
        rows.append({"text": text, "pixels": _read_pgm(pgm)})
    return rows


def _rows(path, limit=MAX_PIXELS):
    # {"責務":{"_rows":"JSON の配列（{text, pixels} の並び）またはフォルダ（名前.txt と名前.pgm の組）を読み、検査して返す"},
    #  "引数":{"path":"データのパス（JSON のファイル、またはフォルダ）"},
    #  "戻り値":"検査済みの行の配列（空なら ValueError）","エラー":"形式が違えば ValueError"}
    if isinstance(path, str) and os.path.isdir(path):
        rows = _folder_rows(path)
    else:
        if not isinstance(path, str) or not os.path.isfile(path):
            raise ValueError("dataset は存在するファイルかフォルダのパスにしてください")
        with open(path, encoding="utf-8") as f:
            rows = json.load(f)
    if not isinstance(rows, list) or not rows:
        raise ValueError("dataset は {text, pixels} の配列にしてください")
    shape = None
    channels = None
    for r in rows:
        if not isinstance(r, dict) or not isinstance(r.get("text"), str) or not r["text"]:
            raise ValueError("各行には空でない text が必要です")
        if len(r["text"].encode("utf-8")) > MAX_TEXT:
            raise ValueError(f"text は {MAX_TEXT} バイトまでです")
        h, w, ch = _check_pixels(r.get("pixels"), limit)
        if shape is None:
            shape, channels = (h, w), ch
        elif shape != (h, w):
            raise ValueError("画像の大きさ（縦 × 横）は、すべての行で同じにしてください")
        elif channels != ch:
            raise ValueError("濃淡の画像と色の画像を一つの学習に混ぜないでください")
    return rows, (shape[0], shape[1], channels)


def _sequence(text, pixels, channels=1):
    # {"責務":{"_sequence":"文のバイト・区切り・量子化した画素を一列にする（色は画素ごとに R・G・B の 3 トークン）"},"引数":{"text":"文","pixels":"画素の 2 次元配列（色は各画素が 3 要素）","channels":"1 か 3"},
    #  "戻り値":{"ids":"番号の列","start":"画素の最初の位置"}}
    ids = list(text.encode("utf-8")) + [SEP]
    start = len(ids)
    for r in pixels:
        for v in r:
            for x in (v if channels == 3 else [v]):
                ids.append(PIX0 + _quantize(x))
    return ids, start


def _model(d_model, n_layer, n_head, context):
    # {"責務":{"_model":"設定から言語モデル（Transformer）を作る"},"引数":{"d_model":"次元","n_layer":"層数","n_head":"頭数","context":"文脈の長さ"},
    #  "戻り値":"モデル"}
    import trainer
    return trainer.TransformerLM(d_model, n_layer, n_head, context, VOCAB)


def txt2img_train(req):
    # {"責務":{"txt2img_train":"{text, pixels} の行で、文から画像を作る言語モデルを学習し、成果物を保存する（op: txt2img_train）"},
    #  "処理":["行を検査し、各行を一列にする","行を順に、画素の位置だけを損失の対象にして学習する","config.json と model.pt を保存する"],
    #  "引数":{"req":"dataset（{text, pixels} の配列の JSON）・out_dir・d_model（8〜64）・n_layer（1〜4）・n_head（d_model で割り切れる）・steps（1〜2000）・lr（正の有限数）・seed"},
    #  "戻り値":{"out_dir":"成果物のフォルダ","final_loss":"最後の損失（画素の予測の平均）","size":"画像の（縦, 横）"},
    #  "副作用":{"ファイル":"out_dir に config.json と model.pt を書く"},"エラー":"入力の誤りは ValueError"}
    limit = req.get("max_pixels", MAX_PIXELS)
    if not isinstance(limit, int) or isinstance(limit, bool) or not (1 <= limit <= MAX_PIXELS_LIMIT):
        raise ValueError(f"max_pixels は 1 から {MAX_PIXELS_LIMIT} の整数にしてください")
    rows, (h, w, channels) = _rows(req.get("dataset"), limit)
    out_dir = req.get("out_dir")
    if not isinstance(out_dir, str) or not out_dir:
        raise ValueError("out_dir を指定してください")
    d_model = int(req.get("d_model", 32))
    n_layer = int(req.get("n_layer", 2))
    n_head = int(req.get("n_head", 2))
    steps = int(req.get("steps", 200))
    lr = float(req.get("lr", 3e-3))
    if not (8 <= d_model <= 64) or d_model % n_head != 0 or not (1 <= n_layer <= 4) or not (1 <= n_head <= 8):
        raise ValueError("d_model は 8〜64（n_head で割り切れる）、n_layer は 1〜4、n_head は 1〜8 にしてください")
    if not (1 <= steps <= 2000) or not (lr > 0 and math.isfinite(lr)):
        raise ValueError("steps は 1〜2000、lr は正の有限な数にしてください")
    seqs = [_sequence(r["text"], r["pixels"], channels) for r in rows]
    context = max(len(ids) for ids, _ in seqs) - 1
    if context + 1 > MAX_SEQ:
        raise ValueError(f"学習の系列は {MAX_SEQ} トークンまでです（画素を減らすか、文を短くしてください）")
    torch.manual_seed(int(req.get("seed", 0)))
    model = _model(d_model, n_layer, n_head, context)
    opt = torch.optim.AdamW(model.parameters(), lr=lr)
    rng = random.Random(int(req.get("seed", 0)))
    final = float("nan")
    model.train()
    for step in range(steps):
        ids, start = seqs[rng.randrange(len(seqs))]
        x = torch.tensor([ids[:-1]], dtype=torch.long)
        y = torch.tensor([ids[1:]], dtype=torch.long)
        logits = model(x)[0, start - 1:]
        loss = F.cross_entropy(logits, y[0, start - 1:])
        opt.zero_grad()
        loss.backward()
        opt.step()
        final = float(loss.item())
    os.makedirs(out_dir, exist_ok=True)
    cfg = {"format": FORMAT, "format_version": FORMAT_VERSION, "d_model": d_model, "n_layer": n_layer,
           "n_head": n_head, "context": context, "levels": LEVELS, "height": h, "width": w, "vocab": VOCAB,
           "channels": channels, "max_pixels": limit}
    with open(os.path.join(out_dir, "config.json"), "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False)
    torch.save(model.state_dict(), os.path.join(out_dir, "model.pt"))
    return {"out_dir": out_dir, "final_loss": final, "size": [h, w], "channels": channels}


def _load(model_dir):
    # {"責務":{"_load":"成果物を読み、設定とモデルを返す"},"引数":{"model_dir":"成果物のフォルダ"},
    #  "戻り値":{"model":"モデル","cfg":"設定"},"エラー":"形式・構造が違えば ValueError"}
    import trainer
    cfg_path = os.path.join(model_dir, "config.json")
    weights = os.path.join(model_dir, "model.pt")
    if not os.path.isfile(cfg_path) or not os.path.isfile(weights):
        raise ValueError("成果物のフォルダに config.json と model.pt がありません")
    with open(cfg_path, encoding="utf-8") as f:
        cfg = json.load(f)
    if cfg.get("format") != FORMAT or cfg.get("format_version") != FORMAT_VERSION:
        raise ValueError("config.json の形式が、txt2img の成果物と違います")
    model = _model(cfg["d_model"], cfg["n_layer"], cfg["n_head"], cfg["context"])
    try:
        model.load_state_dict(trainer.remap_legacy_state(torch.load(weights, map_location="cpu", weights_only=True)))
    except RuntimeError as exc:
        raise ValueError("model.pt の重みと config.json の構造が合いません") from exc
    return model.eval(), cfg


def txt2img_generate(req):
    # {"責務":{"txt2img_generate":"文から画像を作る。文と区切りの後の画素を、確率に比例して一つずつ選ぶ（op: txt2img_generate）"},
    #  "処理":["文を一列にし、区切りまでを文脈にする","画素の位置ごとに、画素の番号だけから次を選ぶ（temperature 0 なら最大）","段階を濃淡に戻して縦 × 横の配列にする"],
    #  "引数":{"req":"model_dir・prompt（文字列）・temperature（0 以上、既定 1.0）・seed（整数、既定 0）"},
    #  "戻り値":{"pixels":"縦 × 横の濃淡（0〜255）の配列","height":"縦","width":"横"},"副作用":{"ファイル":"成果物を読む"},
    #  "エラー":"入力や成果物の誤りは ValueError"}
    model, cfg = _load(req.get("model_dir"))
    prompt = req.get("prompt")
    if not isinstance(prompt, str) or not prompt or len(prompt.encode("utf-8")) > MAX_TEXT:
        raise ValueError(f"prompt は 1〜{MAX_TEXT} バイトの文字列にしてください")
    temperature = float(req.get("temperature", 1.0))
    if not (temperature >= 0 and math.isfinite(temperature)):
        raise ValueError("temperature は 0 以上の有限な数にしてください")
    return _sample(model, cfg, prompt, temperature, int(req.get("seed", 0)))


# {"責務":{"_sample":"読み込み済みのモデルで、成果物の大きさ（縦 × 横）の画像を一枚作る"},
#  "処理":["文と区切りを文脈にする","画素の位置ごとに次の段階を選ぶ（temperature 0 なら最大）","段階を濃淡に戻して配列にする"],
#  "引数":{"model":"モデル","cfg":"成果物の設定","prompt":"文","temperature":"0 以上の有限な数","seed":"乱数の種"},
#  "戻り値":{"pixels":"縦 × 横の配列","height":"縦","width":"横","channels":"1 か 3"}}
def _sample(model, cfg, prompt, temperature, seed):
    gen = torch.Generator().manual_seed(seed)
    ids = list(prompt.encode("utf-8")) + [SEP]
    ctx = cfg["context"]
    h, w = cfg["height"], cfg["width"]
    channels = cfg.get("channels", 1)
    levels = []
    with torch.no_grad():
        for _ in range(h * w * channels):
            x = torch.tensor([ids[-ctx:]], dtype=torch.long)
            logits = model(x)[0, -1, PIX0:PIX0 + LEVELS]
            if temperature == 0:
                q = int(torch.argmax(logits).item())
            else:
                probs = F.softmax(logits / temperature, dim=-1)
                q = int(torch.multinomial(probs, 1, generator=gen).item())
            levels.append(q)
            ids.append(PIX0 + q)
    if channels == 1:
        grid = [[_dequantize(levels[r * w + c]) for c in range(w)] for r in range(h)]
    else:
        grid = [[[_dequantize(levels[(r * w + c) * 3 + k]) for k in range(3)] for c in range(w)] for r in range(h)]
    return {"pixels": grid, "height": h, "width": w, "channels": channels}


def txt2img_evaluate(req):
    # {"責務":{"txt2img_evaluate":"データの画素の予測について、平均の負の対数尤度と困惑度を返す（op: txt2img_evaluate）"},
    #  "処理":["行を一列にし、画素の位置だけを評価する","画素の数で割った平均の負の対数尤度を求め、その指数を困惑度にする"],
    #  "引数":{"req":"model_dir と dataset（txt2img_train と同じ形式）"},
    #  "戻り値":{"nll_per_pixel":"画素あたりの平均の負の対数尤度","perplexity":"困惑度","pixels":"評価した画素の数","rows":"行数"},
    #  "エラー":"入力や成果物の誤りは ValueError"}
    model, cfg = _load(req.get("model_dir"))
    rows, (h, w, channels) = _rows(req.get("dataset"))
    if (h, w) != (cfg["height"], cfg["width"]) or channels != cfg.get("channels", 1):
        raise ValueError("データの画像の大きさが、成果物と違います")
    total, count = 0.0, 0
    with torch.no_grad():
        for r in rows:
            ids, start = _sequence(r["text"], r["pixels"], channels)
            x = torch.tensor([ids[:-1]], dtype=torch.long)
            y = torch.tensor([ids[1:]], dtype=torch.long)
            logits = model(x)[0, start - 1:]
            total += float(F.cross_entropy(logits, y[0, start - 1:], reduction="sum"))
            count += len(ids) - start
    nll = total / count
    return {"nll_per_pixel": nll, "perplexity": math.exp(nll), "pixels": count, "rows": len(rows)}


# ---- 画像生成 Runtime への要求（段階 4）----
MAX_PROMPT = 1000
SIZE_MIN, SIZE_MAX = 64, 1024


# {"責務":{"build_request":"画像生成 Runtime へ渡す要求の辞書を、検査しながら作る"},
#  "処理":["prompt・width・height・seed を検査する","Task（text→image）と Runtime（image-gen）の矛盾を確かめる","要求の辞書を返す"],
#  "引数":{"req":"prompt（1〜1000 字）・width・height（64〜1024 の 8 の倍数、既定 512）・seed（0 以上、既定 0）"},
#  "戻り値":{"request":"画像生成 Runtime へ渡す要求の辞書"},
#  "エラー":"指示が空・長すぎる、大きさが範囲外、seed が負の時は ValueError"}
def build_request(req):
    prompt = req.get("prompt")
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("prompt は空でない文字列にしてください")
    if len(prompt) > MAX_PROMPT:
        raise ValueError(f"prompt は {MAX_PROMPT} 字以内にしてください")
    width, height = req.get("width", 512), req.get("height", 512)
    for name, v in (("width", width), ("height", height)):
        if not isinstance(v, int) or isinstance(v, bool) or not (SIZE_MIN <= v <= SIZE_MAX) or v % 8:
            raise ValueError(f"{name} は {SIZE_MIN}〜{SIZE_MAX} の 8 の倍数の整数にしてください")
    seed = req.get("seed", 0)
    if not isinstance(seed, int) or isinstance(seed, bool) or seed < 0:
        raise ValueError("seed は 0 以上の整数にしてください")
    judgment.check_task({"input": "text", "output": "image"}, "image-gen")
    return {"runtime": "image-gen", "request": {"prompt": prompt, "width": width, "height": height, "seed": seed}}


# {"責務":{"txt2img_save":"文から画像を作り、PGM（P2・灰色）の画像ファイルとして保存する（op: txt2img_save）"},
#  "処理":["txt2img_generate の画素を得る","out_path の親フォルダを確かめる","P2 形式の文字列を組み立てて書く"],
#  "引数":{"req":"model_dir・prompt・temperature・seed（txt2img_generate と同じ）・out_path（保存先の .pgm）"},
#  "戻り値":{"out_path":"保存先","height":"縦","width":"横","format":"pgm（濃淡）か ppm（色）"},
#  "副作用":{"ファイル":"out_path に PGM を書く"},"エラー":"保存先が無い・書けない時は ValueError"}
def txt2img_save(req):
    out_path = req.get("out_path")
    if not isinstance(out_path, str) or not out_path:
        raise ValueError("out_path は空でない文字列にしてください")
    folder = os.path.dirname(os.path.abspath(out_path))
    if not os.path.isdir(folder):
        raise ValueError("out_path の親フォルダがありません")
    res = txt2img_generate(req)
    pixels = res["pixels"]
    if res.get("channels", 1) == 3:
        # 色は ASCII の PPM（P3）で書く。各画素は R G B の 3 つの値
        lines = ["P3", f"{res['width']} {res['height']}", "255"]
        lines += [" ".join(str(x) for v in row for x in v) for row in pixels]
        fmt = "ppm"
    else:
        lines = ["P2", f"{res['width']} {res['height']}", "255"]
        lines += [" ".join(str(v) for v in row) for row in pixels]
        fmt = "pgm"
    try:
        with open(out_path, "w", encoding="ascii") as f:
            f.write("\n".join(lines) + "\n")
    except OSError as exc:
        raise ValueError(f"画像を書けません: {exc}") from exc
    return {"out_path": out_path, "height": res["height"], "width": res["width"], "format": fmt}


# {"責務":{"txt2img_generate_large":"成果物の大きさより大きい画像を、成果物の大きさのタイルに分けて生成して並べる（op: txt2img_generate_large）"},
#  "処理":["width・height を検査する（SIZE_MIN〜SIZE_MAX の 8 の倍数）","成果物の縦 × 横を 1 タイルとし、必要な数のタイルを左上から行順に作る","各タイルの seed は seed + タイル番号にして再現できるようにする","並べて width × height に切り出す"],
#  "引数":{"req":"model_dir・prompt・temperature・seed（txt2img_generate と同じ）・width・height（64〜1024 の 8 の倍数、既定 512）"},
#  "戻り値":{"pixels":"height × width の配列","height":"縦","width":"横","channels":"1 か 3","tiles":"生成したタイルの数","tile_size":"[縦, 横]"},
#  "副作用":{"ファイル":"成果物を読む"},"エラー":"大きさが範囲外・8 の倍数でない・整数でない時、ほか txt2img_generate と同じ入力の誤りは ValueError",
#  "補足":"タイルの継ぎ目は滑らかにしない（各タイルは独立）。実機での速度は未確認"}
def txt2img_generate_large(req):
    width, height = req.get("width", 512), req.get("height", 512)
    for name, v in (("width", width), ("height", height)):
        if not isinstance(v, int) or isinstance(v, bool) or not (SIZE_MIN <= v <= SIZE_MAX) or v % 8:
            raise ValueError(f"{name} は {SIZE_MIN}〜{SIZE_MAX} の 8 の倍数の整数にしてください")
    model, cfg = _load(req.get("model_dir"))
    prompt = req.get("prompt")
    if not isinstance(prompt, str) or not prompt or len(prompt.encode("utf-8")) > MAX_TEXT:
        raise ValueError(f"prompt は 1〜{MAX_TEXT} バイトの文字列にしてください")
    temperature = float(req.get("temperature", 1.0))
    if not (temperature >= 0 and math.isfinite(temperature)):
        raise ValueError("temperature は 0 以上の有限な数にしてください")
    seed = req.get("seed", 0)
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError("seed は整数にしてください")
    th, tw, channels = cfg["height"], cfg["width"], cfg.get("channels", 1)
    rows_n, cols_n = -(-height // th), -(-width // tw)
    blank = [0] * channels if channels == 3 else 0
    canvas = [[blank] * (cols_n * tw) for _ in range(rows_n * th)]
    for t in range(rows_n * cols_n):
        tile = _sample(model, cfg, prompt, temperature, seed + t)["pixels"]
        r0, c0 = (t // cols_n) * th, (t % cols_n) * tw
        for dr, row in enumerate(tile):
            canvas[r0 + dr][c0:c0 + tw] = row
    pixels = [row[:width] for row in canvas[:height]]
    return {"pixels": pixels, "height": height, "width": width, "channels": channels,
            "tiles": rows_n * cols_n, "tile_size": [th, tw]}
