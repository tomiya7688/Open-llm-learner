# img2txt: 画像をパッチに分けて埋め込み、文章の GRU の前に置いて、画像の説明文を予測する小さな構成。
# 画像は濃淡（0〜255）の二次元配列を JSON で受け取る（外部の画像ライブラリに依存しない）。
# {"責務":{"img2txt":"画像のパッチ埋め込み（画像エンコーダ）と文章の GRU を接続し、説明文の学習・生成を行う"},
#  "処理":["画像を p×p のパッチに分け、各パッチを線形に埋め込む","埋め込みを文章の先頭に置いて GRU に通す","文章の部分だけで次の byte を予測する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"学習の成果物を out_dir に書く（読み込みは成果物の config.json と model.pt）"}}
import json
import math
import os

import torch
import torch.nn as nn
import torch.nn.functional as F

FORMAT = "open-llm-learner.img2txt"
FORMAT_VERSION = "1"
PATCH = 4  # パッチの一辺（画素）


# {"責務":{"ImageTextModel":"パッチ埋め込みと文章の GRU を持つ説明文の言語モデル"},
#  "処理":["パッチを埋め込む","文章の byte を埋め込む","連結して GRU に通し、文章の位置の予測を返す"],
#  "フィールド":{"patch_proj":"パッチ（p×p）から d への線形変換","emb":"byte の埋め込み","gru":"再帰層","head":"出力層"}}
class ImageTextModel(nn.Module):
    # {"責務":{"ImageTextModel":"画像と文章を一つの系列にして予測する"},
    #  "処理":["パッチと文章を連結する","GRU に通す","文章の位置だけを返す"],"引数":{},"戻り値":{},"副作用":{}}

    def __init__(self, d_model, vocab=256):
        super().__init__()
        self.d_model = d_model
        self.patch_proj = nn.Linear(PATCH * PATCH, d_model)
        self.emb = nn.Embedding(vocab, d_model)
        self.gru = nn.GRU(d_model, d_model, batch_first=True)
        self.head = nn.Linear(d_model, vocab)

    def forward(self, patches, text):
        # patches: (b, n, p*p) の浮動小数点、text: (b, t) の byte 列。文章の位置のロジットを返す
        seq = torch.cat([self.patch_proj(patches), self.emb(text)], dim=1)
        out, _ = self.gru(seq)
        return self.head(out[:, patches.shape[1]:])


# {"責務":{"patchify":"濃淡の画像（H×W の 0〜255）を、p×p のパッチの列（0〜1）に分ける"},
#  "引数":{"pixels":"H×W の整数の二次元配列"},"戻り値":{"patches":"(n, p*p) の浮動小数点"},
#  "エラー":"縦横が p の倍数でない・形が二次元でない時は ValueError"}
def patchify(pixels):
    if not isinstance(pixels, list) or not pixels or not all(isinstance(r, list) and len(r) == len(pixels[0]) for r in pixels):
        raise ValueError("pixels は同じ長さの行の二次元配列にしてください")
    h, w = len(pixels), len(pixels[0])
    if h % PATCH or w % PATCH or h == 0 or w == 0:
        raise ValueError(f"画像の縦横は {PATCH} の倍数にしてください")
    t = torch.tensor(pixels, dtype=torch.float32) / 255.0
    t = t.reshape(h // PATCH, PATCH, w // PATCH, PATCH).permute(0, 2, 1, 3)
    return t.reshape(-1, PATCH * PATCH)


# {"責務":{"img2txt_train":"画像と説明文の組から学習し、成果物を out_dir に書く（op: img2txt_train）"},
#  "引数":{"req":"dataset（JSON の配列で {pixels, text} の並び）・out_dir・d_model（8〜256、既定 32）・steps（1〜10000、既定 50）・lr（既定 0.01）・seed"},
#  "戻り値":{"out_dir":"保存先","examples":"学習した組の数","final_loss":"最後の損失"},
#  "エラー":"不正な入力は ValueError"}
def img2txt_train(req):
    with open(req["dataset"], encoding="utf-8") as f:
        rows = json.load(f)
    if not isinstance(rows, list) or not rows:
        raise ValueError("dataset は {pixels, text} の配列にしてください")
    torch.manual_seed(int(req.get("seed", 0)))
    d_model, steps = int(req.get("d_model", 32)), int(req.get("steps", 50))
    lr = float(req.get("lr", 0.01))
    if not (8 <= d_model <= 256) or not (1 <= steps <= 10000) or not (lr > 0 and math.isfinite(lr)):
        raise ValueError("d_model は 8〜256、steps は 1〜10000、lr は正の有限な数にしてください")
    data = []
    for r in rows:
        if not isinstance(r, dict) or not isinstance(r.get("text"), str) or not r["text"]:
            raise ValueError("各行には空でない text が必要です")
        data.append((patchify(r.get("pixels")), list(r["text"].encode("utf-8"))))
    model = ImageTextModel(d_model)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    final = float("nan")
    for _ in range(steps):
        opt.zero_grad()
        loss = 0.0
        for patches, ids in data:
            # 先頭に区切りの 0 を置き、文章の各 byte を次々に予測する（生成と同じ並び）
            x = torch.tensor([[0] + ids[:-1]], dtype=torch.long)
            y = torch.tensor([ids], dtype=torch.long)
            logits = model(patches.unsqueeze(0), x)
            loss = loss + F.cross_entropy(logits.reshape(-1, 256), y.reshape(-1))
        loss = loss / len(data)
        loss.backward()
        opt.step()
        final = float(loss.detach())
    out = req["out_dir"]
    os.makedirs(out, exist_ok=True)
    torch.save(model.state_dict(), os.path.join(out, "model.pt"))
    with open(os.path.join(out, "config.json"), "w", encoding="utf-8") as f:
        json.dump({"format": FORMAT, "format_version": FORMAT_VERSION, "d_model": d_model, "patch": PATCH},
                  f, ensure_ascii=False, indent=2, sort_keys=True)
    return {"out_dir": out, "examples": len(data), "final_loss": final}


# {"責務":{"img2txt_generate":"画像から説明文を貪欲法で生成する（op: img2txt_generate）"},
#  "引数":{"req":"model_dir・pixels・max_new_tokens（1〜512、既定 40）"},
#  "戻り値":{"text":"生成した説明文（UTF-8 として読めた部分）"},"エラー":"成果物や画像の誤りは ValueError"}
def img2txt_generate(req):
    model_dir = req.get("model_dir")
    with open(os.path.join(model_dir, "config.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    if cfg.get("format") != FORMAT or cfg.get("format_version") != FORMAT_VERSION:
        raise ValueError("img2txt の成果物の形式・版が違います")
    model = ImageTextModel(int(cfg["d_model"]))
    model.load_state_dict(torch.load(os.path.join(model_dir, "model.pt"), map_location="cpu", weights_only=True))
    model.eval()
    n = int(req.get("max_new_tokens", 40))
    if not (1 <= n <= 512):
        raise ValueError("max_new_tokens は 1〜512 にしてください")
    patches = patchify(req.get("pixels")).unsqueeze(0)
    ids = []
    with torch.no_grad():
        for _ in range(n):
            x = torch.tensor([[0] + ids], dtype=torch.long)
            nxt = int(model(patches, x)[0, -1].argmax())
            ids.append(nxt)
    return {"text": bytes(ids).decode("utf-8", errors="replace")}
