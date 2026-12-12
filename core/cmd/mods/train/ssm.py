# 状態空間言語モデル（対角の線形再帰）。h_t = a ⊙ h_{t-1} + B x_t、y_t = C h_t で、次の文字を予測する。torch を使う。
# {"責務":{"module":"文字の列から次の文字を予測する状態空間モデルを学習・生成・評価する"},
#  "処理":["文字を埋め込み、対角の再帰を時間方向に進める（a は sigmoid で 0〜1 に収める）","各時刻の状態から次の文字の分布を出す"],
#  "補足":"語彙は学習データの文字から作り成果物に残す。乱数は seed で固定する。"}
import json
import math
import os
import random

import torch
import torch.nn as nn
import torch.nn.functional as F
import datasets

FORMAT = "open-llm-learner.ssm"  # 成果物の形式名（ssm.json の format）
FORMAT_VERSION = "1"


# {"責務":{"SSM":"対角の線形再帰で文字の列を読み、次の文字の分布を出すモデル"},
#  "引数":{"vocab":"語彙の大きさ","dim":"状態の次元"},"戻り値":"各時刻の次の文字のスコア"}
class SSM(nn.Module):
    def __init__(self, vocab, dim):
        super().__init__()
        self.embed = nn.Embedding(vocab, dim)
        self.a_raw = nn.Parameter(torch.zeros(dim))
        self.B = nn.Linear(dim, dim, bias=False)
        self.C = nn.Linear(dim, vocab)

    # {"責務":{"forward":"文字番号の列（batch×長さ）から、各時刻の次の文字のスコアを出す"},"引数":{"x":"LongTensor"},"戻り値":"batch×長さ×語彙"}
    def forward(self, x):
        a = torch.sigmoid(self.a_raw)  # 0〜1 に収め、状態が発散しないようにする
        u = self.embed(x)
        h = torch.zeros(x.size(0), u.size(2), device=u.device, dtype=u.dtype)  # 状態は入力（埋め込み）と同じ装置・dtype に作る
        outs = []
        for t in range(x.size(1)):
            h = a * h + self.B(u[:, t])
            outs.append(self.C(h))
        return torch.stack(outs, dim=1)


# {"責務":{"read_lines":"空でない行を読み、文字列のリストを返す"},"引数":{"path":"データのパス"},"戻り値":"文字列のリスト","エラー":"読めない・空の時は ValueError"}
def read_lines(path):
    if not isinstance(path, str) or not path:
        raise ValueError("dataset を指定してください")
    try:
        with datasets.open_dataset(path) as f:
            lines = [ln.rstrip("\n") for ln in f if ln.strip()]
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"データを読めません: {exc}") from exc
    if not lines:
        raise ValueError("データが空です")
    return lines


# {"責務":{"ssm_train":"文字の列で状態空間モデルを学習し ssm.json と ssm.pt を保存する（op: ssm_train）"},
#  "処理":["設定を検査する","語彙を作る","行ごとに次の文字を当てる交差エントロピーで学習する","損失を保存し、学習データの次の文字の正解率を返す"],
#  "引数":{"req":"dataset・out_dir・dim（4〜128、既定 16）・epochs（1〜50、既定 3）・lr（正、既定 0.01）・seed（既定 0）"},
#  "戻り値":{"out_dir":"保存先","vocab":"語彙の大きさ","train_accuracy":"次の文字の正解率"},
#  "エラー":"不正な入力は ValueError"}
def ssm_train(req):
    dim, epochs, lr, seed = req.get("dim", 16), req.get("epochs", 3), req.get("lr", 0.01), req.get("seed", 0)
    if not _int_in(dim, 4, 128) or not _int_in(epochs, 1, 50):
        raise ValueError("dim は 4 から 128、epochs は 1 から 50 の整数で指定してください")
    if not isinstance(lr, (int, float)) or isinstance(lr, bool) or not lr > 0:
        raise ValueError("lr は正の数で指定してください")
    if not _int_in(seed, -(2**31), 2**31 - 1):
        raise ValueError("seed は整数で指定してください")
    out_dir = req.get("out_dir")
    if not isinstance(out_dir, str) or not out_dir:
        raise ValueError("out_dir を指定してください")
    lines = read_lines(req.get("dataset"))
    chars = sorted({ch for ln in lines for ch in ln})
    vocab = {ch: i for i, ch in enumerate(chars)}
    torch.manual_seed(seed)
    model = SSM(len(vocab), dim)
    opt = torch.optim.Adam(model.parameters(), lr=float(lr))
    rng = random.Random(seed)
    seqs = [[vocab[c] for c in ln] for ln in lines if len(ln) >= 2]
    if not seqs:
        raise ValueError("次の文字を当てるには、2 文字以上の行が必要です")
    for _ in range(epochs):
        rng.shuffle(seqs)
        for ids in seqs:
            x = torch.tensor([ids[:-1]], dtype=torch.long)
            y = torch.tensor([ids[1:]], dtype=torch.long)
            loss = F.cross_entropy(model(x).reshape(-1, len(vocab)), y.reshape(-1))
            opt.zero_grad()
            loss.backward()
            opt.step()
    os.makedirs(out_dir, exist_ok=True)
    torch.save(model.state_dict(), os.path.join(out_dir, "ssm.pt"))
    body = {"format": FORMAT, "format_version": FORMAT_VERSION, "chars": chars, "dim": dim}
    with open(os.path.join(out_dir, "ssm.json"), "w", encoding="utf-8") as f:
        json.dump(body, f, ensure_ascii=False)
    correct = total = 0
    with torch.no_grad():
        for ids in seqs:
            pred = model(torch.tensor([ids[:-1]], dtype=torch.long))[0].argmax(dim=1).tolist()
            total += len(pred)
            correct += sum(1 for p, g in zip(pred, ids[1:]) if p == g)
    return {"out_dir": out_dir, "vocab": len(chars), "train_accuracy": correct / total}


# {"責務":{"load_ssm":"ssm.json と ssm.pt を読み、モデルと語彙を返す"},"引数":{"model_dir":"成果物のフォルダ"},"戻り値":"(モデル, 文字のリスト)","エラー":"形式・版が違う時は ValueError"}
def load_ssm(model_dir):
    if not isinstance(model_dir, str) or not model_dir:
        raise ValueError("model_dir を指定してください")
    try:
        with open(os.path.join(model_dir, "ssm.json"), encoding="utf-8") as f:
            cfg = json.load(f)
        state = torch.load(os.path.join(model_dir, "ssm.pt"), map_location="cpu", weights_only=True)
    except (OSError, ValueError, RuntimeError) as exc:
        raise ValueError(f"SSM の成果物を読めません: {exc}") from exc
    if cfg.get("format") != FORMAT or cfg.get("format_version") != FORMAT_VERSION:
        raise ValueError("SSM の成果物の形式・版が違います")
    model = SSM(len(cfg["chars"]), cfg["dim"])
    model.load_state_dict(state)
    model.eval()
    return model, cfg["chars"]


# {"責務":{"ssm_generate":"プロンプトの後に、確率の高い次の文字を続けて出す（op: ssm_generate）"},
#  "引数":{"req":"model_dir・prompt（文字列、語彙にある文字だけ）・max_new_tokens（1〜200）"},
#  "戻り値":{"text":"生成した文字列"}}
def ssm_generate(req):
    model, chars = load_ssm(req.get("model_dir"))
    prompt = req.get("prompt")
    n = req.get("max_new_tokens")
    if not isinstance(prompt, str) or not prompt:
        raise ValueError("prompt は空でない文字列で指定してください")
    if not _int_in(n, 1, 200):
        raise ValueError("max_new_tokens は 1 から 200 の整数で指定してください")
    index = {ch: i for i, ch in enumerate(chars)}
    if any(ch not in index for ch in prompt):
        raise ValueError("prompt に学習データに無い文字があります")
    ids = [index[c] for c in prompt]
    out = list(prompt)
    with torch.no_grad():
        for _ in range(n):
            nxt = int(model(torch.tensor([ids], dtype=torch.long))[0, -1].argmax())
            ids.append(nxt)
            out.append(chars[nxt])
    return {"text": "".join(out[len(prompt):])}


# {"責務":{"ssm_report":"テキストの行で、次の文字の予測を正しさの指標（全体の正解率・文字ごとの適合率・再現率・F1・混同表）で返す（op: ssm_report）"},
#  "処理":["成果物を読み、行ごとに先頭から次の文字を貪欲に予測する","予測と正解の組を judgment.report_from に渡して指標を作る"],
#  "引数":{"req":"model_dir と dataset（テキストのファイル。1 行 2 文字以上の行だけ使う）"},
#  "戻り値":{"accuracy":"次の文字の正解率","labels":"文字ごとの指標（適合率・再現率・F1・件数）","confusion":"正解と予測の混同表","rows":"評価した予測の数"},
#  "エラー":"成果物・データの誤りや語彙に無い文字は ValueError"}
def ssm_report(req):
    import judgment
    model, chars = load_ssm(req.get("model_dir"))
    index = {ch: i for i, ch in enumerate(chars)}
    lines = [ln for ln in read_lines(req.get("dataset")) if len(ln) >= 2]
    if not lines:
        raise ValueError("評価できる行（2 文字以上）がありません")
    pairs = []
    with torch.no_grad():
        for ln in lines:
            if any(ch not in index for ch in ln):
                raise ValueError("データに語彙に無い文字があります")
            ids = [index[c] for c in ln]
            logits = model(torch.tensor([ids[:-1]], dtype=torch.long))[0]
            preds = logits.argmax(dim=-1).tolist()
            for pred, truth in zip(preds, ids[1:]):
                pairs.append((chars[truth], chars[pred]))
    return judgment.report_from(pairs)


# {"責務":{"ssm_evaluate":"テキストの行で、次の文字の平均負の対数尤度と困惑度を返す（op: ssm_evaluate）"},
#  "処理":["成果物を読み、行ごとに先頭から次の文字を予測する（生成と同じ並び）","文字数で割った平均の負の対数尤度と、その指数（困惑度）を返す"],
#  "引数":{"req":"model_dir と dataset（テキストのファイル。1 行 2 文字以上の行だけ使う）"},
#  "戻り値":{"nll_per_char":"文字あたりの平均負の対数尤度","perplexity":"困惑度","chars":"評価した予測の数","lines":"使った行数"},
#  "エラー":"成果物・データの誤りや語彙に無い文字は ValueError"}
def ssm_evaluate(req):
    model, chars = load_ssm(req.get("model_dir"))
    index = {ch: i for i, ch in enumerate(chars)}
    lines = [ln for ln in read_lines(req.get("dataset")) if len(ln) >= 2]
    if not lines:
        raise ValueError("評価できる行（2 文字以上）がありません")
    total, count = 0.0, 0
    with torch.no_grad():
        for ln in lines:
            if any(ch not in index for ch in ln):
                raise ValueError("データに語彙に無い文字があります")
            ids = [index[c] for c in ln]
            logits = model(torch.tensor([ids[:-1]], dtype=torch.long))[0]
            total += float(F.cross_entropy(logits, torch.tensor(ids[1:], dtype=torch.long), reduction="sum"))
            count += len(ids) - 1
    nll = total / count
    return {"nll_per_char": nll, "perplexity": math.exp(nll), "chars": count, "lines": len(lines)}


# {"責務":{"_int_in":"値が整数で、範囲の中にあるかを確かめる"},"引数":{"v":"値","lo":"下限","hi":"上限"},"戻り値":"真偽値"}
def _int_in(v, lo, hi):
    return isinstance(v, int) and not isinstance(v, bool) and lo <= v <= hi
