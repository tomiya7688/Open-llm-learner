# img2txt: 画像をパッチに分けて埋め込み、文章の GRU の前に置いて、画像の説明文を予測する小さな構成。
# 画像は濃淡（0〜255）の二次元配列を JSON で受け取る（外部の画像ライブラリに依存しない）。
# {"責務":{"img2txt":"画像のパッチ埋め込み（画像エンコーダ）と文章の GRU を接続し、説明文の学習・生成を行う"},
#  "処理":["画像を p×p のパッチに分け、各パッチを線形に埋め込む","埋め込みを文章の先頭に置いて GRU に通す","文章の部分だけで次の byte を予測する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"学習の成果物を out_dir に書く（読み込みは成果物の config.json と model.pt）"}}
import json
import math
import os

import atomic_io
import run_stop  # 停止要求の登録と確認（N306）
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

    def __init__(self, d_model, vocab=256, channels=1, in_dim=None):
        super().__init__()
        self.d_model = d_model
        # in_dim は画像の入力の次元（既定は従来の線形埋め込み、ViT の特徴なら ViT の次元）
        self.patch_proj = nn.Linear(in_dim or PATCH * PATCH * channels, d_model)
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
def patchify(pixels, channels=1):
    # 濃淡（channels=1・H×W）か色（channels=3・H×W×3）の画像を、p×p×channels のパッチに分ける
    if not isinstance(pixels, list) or not pixels or not isinstance(pixels[0], list) or not pixels[0]:
        raise ValueError("pixels は同じ大きさの行の配列にしてください")
    h, w = len(pixels), len(pixels[0])
    if h % PATCH or w % PATCH or h == 0 or w == 0:
        raise ValueError(f"画像の縦横は {PATCH} の倍数にしてください")
    if channels == 1:
        if not all(isinstance(r, list) and len(r) == w and all(not isinstance(px, list) for px in r) for r in pixels):
            raise ValueError("濃淡の画像は H×W の二次元配列にしてください（色の画像は channels=3）")
        t = torch.tensor(pixels, dtype=torch.float32).unsqueeze(-1)
    elif channels == 3:
        ok = all(isinstance(r, list) and len(r) == w and all(isinstance(px, list) and len(px) == 3 for px in r) for r in pixels)
        if not ok:
            raise ValueError("色の画像は H×W×3（RGB）の配列にしてください")
        t = torch.tensor(pixels, dtype=torch.float32)
    else:
        raise ValueError("channels は 1（濃淡）か 3（色）にしてください")
    t = t / 255.0
    t = t.reshape(h // PATCH, PATCH, w // PATCH, PATCH, channels).permute(0, 2, 1, 3, 4)
    return t.reshape(-1, PATCH * PATCH * channels)


# {"責務":{"image_input":"画像を、成果物の encoder に応じた入力（パッチ、または ViT の特徴）にする"},
#  "引数":{"pixels":"画像の配列","channels":"1 か 3","vit_dir":"ViT のフォルダ（無ければ線形の埋め込み）"},
#  "戻り値":{"x":"(n, 次元) の浮動小数点"},"副作用":{"読込":"vit_dir（指定時）"},"エラー":"画像・フォルダの誤りは ValueError"}
def image_input(pixels, channels, vit_dir=None):
    if vit_dir is None:
        return patchify(pixels, channels)
    import vit_encoder  # 重い読込は ViT を使う時だけ行う
    feats = vit_encoder.vit_features({"model_dir": vit_dir, "pixels": pixels})["features"]
    return torch.tensor(feats, dtype=torch.float32)


# {"責務":{"image_channels":"画素の並びから濃淡（1）か色（3）かを決める"},
#  "引数":{"pixels":"画像の配列"},"戻り値":{"channels":"1 または 3"},"エラー":"空の配列は ValueError"}
def image_channels(pixels):
    if not isinstance(pixels, list) or not pixels or not isinstance(pixels[0], list) or not pixels[0]:
        raise ValueError("pixels は同じ大きさの行の配列にしてください")
    return 3 if isinstance(pixels[0][0], list) else 1


# {"責務":{"_square_size":"学習の画像がすべて同じ大きさの正方形なら、その一辺（画素）を返す（U476）"},
#  "処理":["各画像の縦（行数）と横（先頭行の長さ）を調べる","全部が同じ正方形の時だけ一辺を返し、それ以外は None を返す"],
#  "引数":{"rows":"検査済みの {pixels, text} の一覧"},"戻り値":{"size":"一辺（画素）。大きさが揃わない・正方形でない時は None"},
#  "補足":["None の時は config に image_size を書かない（配信の画面は従来の大きさのまま）"]}
def _square_size(rows):
    sizes = {(len(r["pixels"]), len(r["pixels"][0])) for r in rows}
    if len(sizes) != 1:
        return None
    h, w = next(iter(sizes))
    return h if h == w else None


# {"責務":{"_int_field":"整数の入力を読む。null・配列・辞書・真偽値は型違いとして InputError にする（U372）"},
#  "引数":{"req":"入力（辞書）","key":"読む項目の名前","default":"項目が無い時の既定値"},
#  "戻り値":{"value":"整数（int）"},"エラー":{"InputError":"型が整数でない時"},"副作用":{}}
def _int_field(req, key, default):
    value = req.get(key, default)
    if value is None or isinstance(value, (bool, list, dict)):
        import trainer  # 循環 import を避けるため、使う時だけ読む
        trainer.fail(f"{key} は整数にしてください")
    return int(value)


# {"責務":{"img2txt_train":"画像と説明文の組から学習し、成果物を out_dir に書く（op: img2txt_train）"},
#  "引数":{"req":"dataset（JSON の配列で {pixels, text} の並び）・out_dir・d_model（8〜256、既定 32）・steps（1〜10000、既定 50）・lr（既定 0.01）・seed"},
#  "戻り値":{"out_dir":"保存先","examples":"学習した組の数","final_loss":"最後の損失"},
#  "エラー":"不正な入力は ValueError"}
def img2txt_train(req):
    with open(req["dataset"], encoding="utf-8") as f:
        rows = json.load(f)
    if not isinstance(rows, list) or not rows:
        raise ValueError("dataset は {pixels, text} の配列にしてください")
    torch.manual_seed(_int_field(req, "seed", 0))
    d_model, steps = int(req.get("d_model", 32)), int(req.get("steps", 50))
    lr = float(req.get("lr", 0.01))
    if not (8 <= d_model <= 256) or not (1 <= steps <= 10000) or not (lr > 0 and math.isfinite(lr)):
        raise ValueError("d_model は 8〜256、steps は 1〜10000、lr は正の有限な数にしてください")
    for r in rows:
        if not isinstance(r, dict) or not isinstance(r.get("text"), str) or not r["text"]:
            raise ValueError("各行には空でない text が必要です")
    encoder, vit_dir = _encoder_option(req)
    channels = image_channels(rows[0]["pixels"])
    data = []
    for r in rows:
        if image_channels(r.get("pixels")) != channels:
            raise ValueError("濃淡の画像と色の画像を一つの学習に混ぜないでください")
        data.append((image_input(r["pixels"], channels, vit_dir), list(r["text"].encode("utf-8"))))
    vit_dim = int(data[0][0].shape[-1]) if vit_dir else None
    model = ImageTextModel(d_model, channels=channels, in_dim=vit_dim)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    final = float("nan")
    done, stopped = 0, False
    with run_stop.run_registered(req.get("out_dir")):  # 実行中として登録し、POST /ops/stop を受けられるようにする（N306）
        for _ in range(steps):
            if run_stop.stop_requested():  # 停止要求は一歩ごとに見る。今までの重みを保存して正常終了する
                stopped = True
                break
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
            done += 1
    out = req["out_dir"]
    os.makedirs(out, exist_ok=True)
    torch.save(model.state_dict(), os.path.join(out, "model.pt"))
    with open(os.path.join(out, "config.json"), "w", encoding="utf-8") as f:
        cfg = {"format": FORMAT, "format_version": FORMAT_VERSION, "d_model": d_model, "patch": PATCH,
               "channels": channels, "encoder": encoder}
        size = _square_size(rows)
        if size is not None:  # 学習の画像の一辺。配信の capabilities が画面へ返す（U476）
            cfg["image_size"] = size
        if vit_dir:
            cfg.update({"vit_dir": vit_dir, "vit_dim": vit_dim})
        json.dump(cfg, f, ensure_ascii=False, indent=2, sort_keys=True)
    if stopped:
        run_stop.emit_stopped({"step": done, "steps": steps, "kind": "img2txt"})  # 停止で終わったことを EVENT で知らせる
    return {"out_dir": out, "examples": len(data), "final_loss": final, "channels": channels, "encoder": encoder,
            "stopped": stopped, "stopped_at_step": done}


# {"責務":{"_encoder_option":"学習の要求から encoder（linear か vit）と vit_dir を取り出して検査する"},
#  "引数":{"req":"encoder（既定 linear）・vit_dir（vit の時に必要）"},"戻り値":{"encoder":"linear か vit","vit_dir":"ViT のフォルダ（線形は None）"},
#  "エラー":"encoder が不正・vit で vit_dir が無い時は ValueError"}
def _encoder_option(req):
    encoder = req.get("encoder", "linear")
    if encoder == "linear":
        return "linear", None
    if encoder != "vit":
        raise ValueError("encoder は linear か vit にしてください")
    vit_dir = req.get("vit_dir")
    if not isinstance(vit_dir, str) or not vit_dir:
        raise ValueError("encoder が vit の時は vit_dir（ViT のフォルダ）が必要です")
    return "vit", vit_dir


# {"責務":{"_load":"img2txt の成果物を読み、評価モードのモデルと channels と vit_dir を返す"},
#  "引数":{"model_dir":"成果物のフォルダ"},"戻り値":{"model":"ImageTextModel（評価モード）","channels":"画素のチャネル数","vit_dir":"ViT のフォルダ（線形なら None）"},
#  "エラー":"形式・版が違う時は ValueError"}
def _load(model_dir):
    cfg, weights_path = atomic_io.resolve_model_pair(model_dir)  # 同じ世代の組を読む（世代の無い成果物は従来どおり。U517）
    if cfg.get("format") != FORMAT or cfg.get("format_version") != FORMAT_VERSION:
        raise ValueError("img2txt の成果物の形式・版が違います")
    channels = int(cfg.get("channels", 1))
    encoder = cfg.get("encoder", "linear")
    vit_dir, vit_dim = None, None
    if encoder == "vit":
        vit_dir, vit_dim = cfg.get("vit_dir"), int(cfg.get("vit_dim", 0))
        if not isinstance(vit_dir, str) or vit_dim < 1:
            raise ValueError("img2txt の成果物の ViT の情報が不正です")
    elif encoder != "linear":
        raise ValueError("img2txt の成果物の encoder が不正です")
    model = ImageTextModel(int(cfg["d_model"]), channels=channels, in_dim=vit_dim)
    model.load_state_dict(torch.load(weights_path, map_location="cpu", weights_only=True))
    model.eval()
    return model, channels, vit_dir


# {"責務":{"img2txt_generate_iter":"画像から説明文の byte を貪欲法で一つずつ作り、作るたびに返す（逐次配信の元）"},
#  "引数":{"req":"model_dir・pixels・max_new_tokens（1〜512、既定 40）"},
#  "戻り値":"説明文の byte（整数）の列",
#  "エラー":"成果物や画像の誤りは ValueError（最初の取り出しの時に分かる）"}
def img2txt_generate_iter(req):
    model_dir = req.get("model_dir")
    model, channels, vit_dir = _load(model_dir)
    n = int(req.get("max_new_tokens", 40))
    if not (1 <= n <= 512):
        raise ValueError("max_new_tokens は 1〜512 にしてください")
    patches = image_input(req.get("pixels"), channels, vit_dir).unsqueeze(0)
    ids = []
    with torch.no_grad():
        for _ in range(n):
            x = torch.tensor([[0] + ids], dtype=torch.long)
            nxt = int(model(patches, x)[0, -1].argmax())
            ids.append(nxt)
            yield nxt


# {"責務":{"img2txt_generate":"画像から説明文を貪欲法で一度に作る（op: img2txt_generate）"},
#  "引数":{"req":"model_dir・pixels・max_new_tokens（1〜512、既定 40）"},
#  "戻り値":{"text":"生成した説明文（UTF-8 として読めた部分）"},"エラー":"成果物や画像の誤りは ValueError"}
def img2txt_generate(req):
    text = bytes(img2txt_generate_iter(req)).decode("utf-8", errors="replace")
    return {"text": text}


# {"責務":{"img2txt_evaluate":"画像と説明文のデータで、説明文の byte あたりの平均負の対数尤度と困惑度を返す（op: img2txt_evaluate）"},
#  "処理":["成果物を読む","各組で学習と同じ並び（先頭に 0 を置く）の損失を求める","byte 数で割った平均と困惑度を返す"],
#  "引数":{"req":"model_dir と dataset（JSON の配列で {pixels, text} の並び）"},
#  "戻り値":{"examples":"評価した組の数","nll_per_byte":"byte あたりの平均負の対数尤度","perplexity":"困惑度（exp の値）"},
#  "エラー":"成果物・データの誤りは ValueError"}
def img2txt_evaluate(req):
    model, channels, vit_dir = _load(req.get("model_dir"))
    with open(req.get("dataset"), encoding="utf-8") as f:
        rows = json.load(f)
    if not isinstance(rows, list) or not rows:
        raise ValueError("dataset は {pixels, text} の配列にしてください")
    total, count = 0.0, 0
    done = 0
    with torch.no_grad():
        for r in rows:
            if run_stop.stop_requested():  # 停止要求は一行ごとに見る。そこまでの数で止める（N307）
                run_stop.emit_stopped({"examples": done, "kind": "img2txt_eval"})
                nll = total / count if count else None
                return {"examples": done, "nll_per_byte": nll, "perplexity": math.exp(nll) if nll is not None else None, "stopped": True}
            if not isinstance(r, dict) or not isinstance(r.get("text"), str) or not r["text"]:
                raise ValueError("各行には空でない text が必要です")
            ids = list(r["text"].encode("utf-8"))
            patches = image_input(r.get("pixels"), channels, vit_dir).unsqueeze(0)
            x = torch.tensor([[0] + ids[:-1]], dtype=torch.long)
            y = torch.tensor([ids], dtype=torch.long)
            logits = model(patches, x)
            total += float(F.cross_entropy(logits.reshape(-1, 256), y.reshape(-1), reduction="sum"))
            count += len(ids)
            done += 1
    nll = total / count
    return {"examples": len(rows), "nll_per_byte": nll, "perplexity": math.exp(nll)}
