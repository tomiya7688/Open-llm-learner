# Hybrid の Recipe（CNN エンコーダ → GRU の再帰層 → 分類）。文字の列を畳み込みで局所の特徴にし、GRU で系列全体をまとめて分類する。torch を使う。
# {"責務":{"module":"CNN と GRU を組み合わせた分類モデルを学習・予測・評価する"},
#  "処理":["文字を埋め込み、幅 3 の 1 次元畳み込みで局所の特徴にする","その列を GRU で読み、最後の状態から分類する"],
#  "補足":"語彙は学習データの文字から作り、成果物に残す。乱数は seed で固定する。"}
import json
import os
import random

import torch
import torch.nn as nn
import torch.nn.functional as F

import text_cnn

FORMAT = "open-llm-learner.hybrid"  # 成果物の形式名（hybrid.json の format）
FORMAT_VERSION = "1"
KERNEL = 3  # 畳み込みの幅（局所の窓）


# {"責務":{"HybridCNNGRU":"CNN エンコーダの出力を GRU で読み、ラベルへ分類するモデル"},
#  "引数":{"vocab":"語彙の大きさ","labels":"ラベルの数","emb":"埋め込みの次元","filters":"畳み込みの本数","hidden":"GRU の隠れ状態の次元"},
#  "戻り値":"ラベルごとのスコア"}
class HybridCNNGRU(nn.Module):
    def __init__(self, vocab, labels, emb, filters, hidden):
        super().__init__()
        self.embed = nn.Embedding(vocab, emb, padding_idx=0)
        self.conv = nn.Conv1d(emb, filters, KERNEL, padding=KERNEL // 2)
        self.gru = nn.GRU(filters, hidden, batch_first=True)
        self.out = nn.Linear(hidden, labels)

    # {"責務":{"forward":"番号の列（batch×長さ）からラベルのスコアを出す"},"引数":{"x":"文字番号の LongTensor"},"戻り値":"スコア（batch×labels）"}
    def forward(self, x):
        e = self.embed(x).transpose(1, 2)
        local = F.relu(self.conv(e)).transpose(1, 2)  # batch×長さ×filters
        _, h = self.gru(local)
        return self.out(h[-1])


# {"責務":{"hybrid_train":"ラベル付きデータで Hybrid を学習し、hybrid.json と hybrid.pt を保存する（op: hybrid_train）"},
#  "処理":["設定を検査する","語彙とラベルを作る","seed を固定して、文ごとに交差エントロピーで学習する","学習データの正解率を返す"],
#  "引数":{"req":"dataset・out_dir・emb（4〜128、既定 16）・filters（1〜256、既定 16）・hidden（1〜256、既定 16）・epochs（1〜200、既定 5）・lr（正、既定 0.01）・seed（既定 0）"},
#  "戻り値":{"out_dir":"保存先","labels":"ラベルの数","train_accuracy":"学習データの正解率"},
#  "エラー":"不正な入力は ValueError"}
def hybrid_train(req):
    emb, filters, hidden = req.get("emb", 16), req.get("filters", 16), req.get("hidden", 16)
    epochs, lr, seed = req.get("epochs", 5), req.get("lr", 0.01), req.get("seed", 0)
    if not text_cnn._int_in(emb, 4, 128) or not text_cnn._int_in(filters, 1, 256) or not text_cnn._int_in(hidden, 1, 256):
        raise ValueError("emb は 4 から 128、filters と hidden は 1 から 256 の整数で指定してください")
    if not text_cnn._int_in(epochs, 1, 200) or not isinstance(lr, (int, float)) or isinstance(lr, bool) or not lr > 0:
        raise ValueError("epochs は 1 から 200、lr は正の数で指定してください")
    if not text_cnn._int_in(seed, -(2**31), 2**31 - 1):
        raise ValueError("seed は整数で指定してください")
    out_dir = req.get("out_dir")
    if not isinstance(out_dir, str) or not out_dir:
        raise ValueError("out_dir を指定してください")
    rows = text_cnn.read_rows(req.get("dataset"))
    labels = sorted({label for label, _ in rows})
    chars = sorted({ch for _, text in rows for ch in text[:text_cnn.MAX_LEN]})
    vocab = {ch: i + 2 for i, ch in enumerate(chars)}
    index = {label: i for i, label in enumerate(labels)}
    torch.manual_seed(seed)
    model = HybridCNNGRU(len(vocab) + 2, len(labels), emb, filters, hidden)
    opt = torch.optim.Adam(model.parameters(), lr=float(lr))
    xs = [text_cnn.encode(text, vocab, KERNEL) for _, text in rows]
    ys = [index[label] for label, _ in rows]
    order = list(range(len(rows)))
    rng = random.Random(seed)
    for _ in range(epochs):
        rng.shuffle(order)
        for i in order:
            x = torch.tensor([xs[i]], dtype=torch.long)
            y = torch.tensor([ys[i]], dtype=torch.long)
            loss = F.cross_entropy(model(x), y)
            opt.zero_grad()
            loss.backward()
            opt.step()
    os.makedirs(out_dir, exist_ok=True)
    torch.save(model.state_dict(), os.path.join(out_dir, "hybrid.pt"))
    body = {"format": FORMAT, "format_version": FORMAT_VERSION, "labels": labels, "vocab": vocab,
            "emb": emb, "filters": filters, "hidden": hidden}
    with open(os.path.join(out_dir, "hybrid.json"), "w", encoding="utf-8") as f:
        json.dump(body, f, ensure_ascii=False)
    model.eval()
    correct = 0
    with torch.no_grad():
        for x, y in zip(xs, ys):
            correct += int(model(torch.tensor([x], dtype=torch.long))[0].argmax()) == y
    return {"out_dir": out_dir, "labels": len(labels), "train_accuracy": correct / len(rows)}


# {"責務":{"load_hybrid":"hybrid.json と hybrid.pt を読み、モデルと設定を返す"},"引数":{"model_dir":"成果物のフォルダ"},"戻り値":"(モデル, 設定)","エラー":"形式・版が違う時は ValueError"}
def load_hybrid(model_dir):
    if not isinstance(model_dir, str) or not model_dir:
        raise ValueError("model_dir を指定してください")
    try:
        with open(os.path.join(model_dir, "hybrid.json"), encoding="utf-8") as f:
            cfg = json.load(f)
        state = torch.load(os.path.join(model_dir, "hybrid.pt"), map_location="cpu", weights_only=True)
    except (OSError, ValueError, RuntimeError) as exc:
        raise ValueError(f"Hybrid の成果物を読めません: {exc}") from exc
    if cfg.get("format") != FORMAT or cfg.get("format_version") != FORMAT_VERSION:
        raise ValueError("Hybrid の成果物の形式・版が違います")
    model = HybridCNNGRU(len(cfg["vocab"]) + 2, len(cfg["labels"]), cfg["emb"], cfg["filters"], cfg["hidden"])
    model.load_state_dict(state)
    model.eval()
    return model, cfg


# {"責務":{"hybrid_predict":"文を一つ受け取り、ラベルと確率を返す（op: hybrid_predict）"},
#  "引数":{"req":"model_dir・text（文字列）"},"戻り値":{"label":"ラベル","probability":"確率"}}
def hybrid_predict(req):
    text = req.get("text")
    if not isinstance(text, str) or not text:
        raise ValueError("text は空でない文字列で指定してください")
    model, cfg = load_hybrid(req.get("model_dir"))
    ids = text_cnn.encode(text, cfg["vocab"], KERNEL)
    with torch.no_grad():
        probs = F.softmax(model(torch.tensor([ids], dtype=torch.long)), dim=1)[0]
    best = int(torch.argmax(probs))
    return {"label": cfg["labels"][best], "probability": float(probs[best])}


# {"責務":{"hybrid_evaluate":"ラベル付きデータの正解率を返す（op: hybrid_evaluate）"},
#  "引数":{"req":"model_dir・dataset（ラベル<TAB>文）"},"戻り値":{"accuracy":"正解率","rows":"評価した行数"}}
def hybrid_evaluate(req):
    model, cfg = load_hybrid(req.get("model_dir"))
    rows = text_cnn.read_rows(req.get("dataset"))
    correct = 0
    with torch.no_grad():
        for label, text in rows:
            ids = text_cnn.encode(text, cfg["vocab"], KERNEL)
            pred = cfg["labels"][int(model(torch.tensor([ids], dtype=torch.long))[0].argmax())]
            correct += pred == label
    return {"accuracy": correct / len(rows), "rows": len(rows)}


# {"責務":{"hybrid_report":"ラベル付きデータで Hybrid の判断の詳細（正解率・ラベル別の指標・混同行列）を返す（op: hybrid_report）"},
#  "処理":["成果物を読み、各行の予測を求める","judgment.report_from で指標を組む"],
#  "引数":{"req":"model_dir と dataset（ラベル<TAB>文）"},
#  "戻り値":{"accuracy":"正解率","rows":"行数","labels":"ラベルごとの指標","confusion":"混同行列"},
#  "エラー":"成果物・データの誤りは ValueError"}
def hybrid_report(req):
    import judgment
    model, cfg = load_hybrid(req.get("model_dir"))
    rows = text_cnn.read_rows(req.get("dataset"))
    pairs = []
    with torch.no_grad():
        for label, text in rows:
            ids = text_cnn.encode(text, cfg["vocab"], KERNEL)
            pred = cfg["labels"][int(model(torch.tensor([ids], dtype=torch.long))[0].argmax())]
            pairs.append((label, pred))
    return judgment.report_from(pairs)
