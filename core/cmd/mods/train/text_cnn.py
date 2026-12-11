# Text CNN の Recipe（文字の埋め込み・幅の違う畳み込み・最大値プーリング・分類）。torch を使い、分類の学習・予測・評価を行う。
# {"責務":{"module":"文字の列を畳み込みで分類する小さなモデルを学習・予測・評価する"},
#  "処理":["文字を語彙の番号にし、埋め込みを通す","幅の違う畳み込みを掛けて、各幅の最大値を取る","連結して線形層でラベルに分ける"],
#  "補足":"語彙は学習データの文字から作り、成果物に残す。乱数は seed で固定する。"}
import hashlib
import json
import os
import random

import torch
import torch.nn as nn
import torch.nn.functional as F
import datasets

FORMAT = "open-llm-learner.text-cnn"  # 成果物の形式名（cnn.json の format）
FORMAT_VERSION = "1"
MAX_LEN = 256  # 一つの文の最大の文字数（超えた分は切る）


# {"責務":{"TextCNN":"文字の埋め込みと幅の違う畳み込みで、ラベルの確率を出すモデル"},
#  "処理":["埋め込み → 1 次元の畳み込み（各幅）→ 時間方向の最大値 → 連結 → 線形層"],
#  "引数":{"vocab":"語彙の大きさ","labels":"ラベルの数","emb":"埋め込みの次元","filters":"畳み込みの本数","widths":"畳み込みの幅のリスト"},
#  "戻り値":"ラベルごとのスコア"}
class TextCNN(nn.Module):
    def __init__(self, vocab, labels, emb, filters, widths):
        super().__init__()
        self.embed = nn.Embedding(vocab, emb, padding_idx=0)
        self.convs = nn.ModuleList([nn.Conv1d(emb, filters, w) for w in widths])
        self.out = nn.Linear(filters * len(widths), labels)

    # {"責務":{"forward":"番号の列（batch×長さ）からラベルのスコアを出す"},"引数":{"x":"文字番号の LongTensor"},"戻り値":"スコア（batch×labels）"}
    def forward(self, x):
        e = self.embed(x).transpose(1, 2)
        pooled = [F.relu(conv(e)).max(dim=2).values for conv in self.convs]
        return self.out(torch.cat(pooled, dim=1))


# {"責務":{"encode":"文を語彙の番号の列にし、長さを揃える（0 で埋める）"},
#  "処理":["語彙にある文字は番号に、無い文字は 1（未知）にする","MAX_LEN で切り、最低でも最大の幅の長さになるよう 0 で埋める"],
#  "引数":{"text":"文","vocab":"文字から番号への辞書","min_len":"最低の長さ"},
#  "戻り値":"番号のリスト"}
def encode(text, vocab, min_len):
    ids = [vocab.get(ch, 1) for ch in text[:MAX_LEN]]
    while len(ids) < min_len:
        ids.append(0)
    return ids


# {"責務":{"read_rows":"ラベル<TAB>文 の行を読み、(ラベル, 文) のリストを返す"},
#  "引数":{"path":"データのパス"},"戻り値":"[(ラベル, 文)]","エラー":"形が違う時・空の時は ValueError"}
def read_rows(path):
    if not isinstance(path, str) or not path:
        raise ValueError("dataset を指定してください")
    try:
        with datasets.open_dataset(path) as f:
            lines = [ln.rstrip("\n") for ln in f if ln.strip()]
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"データを読めません: {exc}") from exc
    if not lines:
        raise ValueError("データが空です")
    rows = []
    for ln in lines:
        if "\t" not in ln:
            raise ValueError("各行は ラベル<TAB>文 の形にしてください")
        label, text = ln.split("\t", 1)
        if not label:
            raise ValueError("ラベルが空の行があります")
        rows.append((label, text))
    return rows


# {"責務":{"text_cnn_train":"ラベル付きデータで TextCNN を学習し、cnn.json と重みを保存する（op: text_cnn_train）"},
#  "処理":["設定を検査する","文字の語彙とラベルの一覧を作る","seed を固定して、学習の回数だけミニバッチで学習する","重みを保存し、学習データの正解率を返す"],
#  "引数":{"req":"dataset・out_dir・emb（4〜128、既定 16）・filters（1〜256、既定 16）・widths（1〜8 の整数のリスト、既定 [2,3]）・epochs（1〜200、既定 5）・lr（正、既定 0.01）・seed（既定 0）"},
#  "戻り値":{"out_dir":"保存先","labels":"ラベルの数","train_accuracy":"学習データの正解率"},
#  "エラー":"不正な入力は ValueError"}
def text_cnn_train(req):
    emb, filters = req.get("emb", 16), req.get("filters", 16)
    widths = req.get("widths", [2, 3])
    epochs, lr, seed = req.get("epochs", 5), req.get("lr", 0.01), req.get("seed", 0)
    if not _int_in(emb, 4, 128) or not _int_in(filters, 1, 256):
        raise ValueError("emb は 4 から 128、filters は 1 から 256 の整数で指定してください")
    if not isinstance(widths, list) or not widths or not all(_int_in(w, 1, 8) for w in widths):
        raise ValueError("widths は 1 から 8 の整数のリストで指定してください")
    if not _int_in(epochs, 1, 200) or not isinstance(lr, (int, float)) or isinstance(lr, bool) or not lr > 0:
        raise ValueError("epochs は 1 から 200、lr は正の数で指定してください")
    if not _int_in(seed, -(2**31), 2**31 - 1):
        raise ValueError("seed は整数で指定してください")
    out_dir = req.get("out_dir")
    if not isinstance(out_dir, str) or not out_dir:
        raise ValueError("out_dir を指定してください")
    rows = read_rows(req.get("dataset"))
    labels = sorted({label for label, _ in rows})
    chars = sorted({ch for _, text in rows for ch in text[:MAX_LEN]})
    vocab = {ch: i + 2 for i, ch in enumerate(chars)}  # 0 は埋め、1 は未知
    min_len = max(widths)
    torch.manual_seed(seed)
    random.seed(seed)
    model = TextCNN(len(vocab) + 2, len(labels), emb, filters, widths)
    opt = torch.optim.Adam(model.parameters(), lr=float(lr))
    index = {label: i for i, label in enumerate(labels)}
    xs = [encode(text, vocab, min_len) for _, text in rows]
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
    torch.save(model.state_dict(), os.path.join(out_dir, "cnn.pt"))
    body = {
        "format": FORMAT,
        "format_version": FORMAT_VERSION,
        "labels": labels,
        "vocab": vocab,
        "vocab_sha256": vocab_digest(vocab),
        "emb": emb,
        "filters": filters,
        "widths": widths,
    }
    with open(os.path.join(out_dir, "cnn.json"), "w", encoding="utf-8") as f:
        json.dump(body, f, ensure_ascii=False)
    correct = sum(1 for x, y in zip(xs, ys) if _predict_ids(model, x)[0] == y)
    return {"out_dir": out_dir, "labels": len(labels), "train_accuracy": correct / len(rows)}


# {"責務":{"vocab_digest":"語彙（文字→番号）の内容のハッシュを返す。番号の入れ替えを検出するために成果物へ保存する"},
#  "処理":["番号の昇順に (文字, 番号) の並びを JSON にし、SHA-256 の 16 進を返す"],
#  "引数":{"vocab":"文字から番号への辞書"},"戻り値":"16 進のハッシュ文字列。辞書でなければ空文字列","エラー":"なし"}
def vocab_digest(vocab):
    if not isinstance(vocab, dict):
        return ""
    items = sorted(vocab.items(), key=lambda kv: (kv[1], kv[0]))
    blob = json.dumps(items, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


# {"責務":{"load_model":"cnn.json と cnn.pt を読み、モデルと設定を返す"},
#  "引数":{"model_dir":"成果物のフォルダ"},
#  "戻り値":"(モデル, 設定 dict)",
#  "エラー":"形式・版・ファイルが違う時は ValueError"}
def load_model(model_dir):
    if not isinstance(model_dir, str) or not model_dir:
        raise ValueError("model_dir を指定してください")
    try:
        with open(os.path.join(model_dir, "cnn.json"), encoding="utf-8") as f:
            cfg = json.load(f)
        state = torch.load(os.path.join(model_dir, "cnn.pt"), map_location="cpu", weights_only=True)
    except (OSError, ValueError, RuntimeError) as exc:
        raise ValueError(f"Text CNN の成果物を読めません: {exc}") from exc
    if cfg.get("format") != FORMAT or cfg.get("format_version") != FORMAT_VERSION:
        raise ValueError("Text CNN の成果物の形式・版が違います")
    expected = cfg.get("vocab_sha256")
    if expected is not None and expected != vocab_digest(cfg.get("vocab")):
        # 語彙の大きさが同じでも、番号の入れ替え・文字の差し替えは別のモデルになるので拒否する
        raise ValueError("Text CNN の成果物の語彙が、保存時のハッシュと合いません")
    model = TextCNN(len(cfg["vocab"]) + 2, len(cfg["labels"]), cfg["emb"], cfg["filters"], cfg["widths"])
    try:
        model.load_state_dict(state)
    except RuntimeError as exc:
        # 構造（畳み込みの本数・語彙・ラベル数）が保存時と違う時は、内部の例外ではなく入力の誤りとして返す。
        raise ValueError(f"Text CNN の成果物の構造が設定と合いません: {exc}") from exc
    model.eval()
    return model, cfg


# {"責務":{"_predict_ids":"番号の列から、最も確率の高いラベルの番号と確率を返す"},
#  "引数":{"model":"TextCNN","ids":"番号のリスト"},"戻り値":"(ラベルの番号, 確率)"}
def _predict_ids(model, ids):
    with torch.no_grad():
        probs = F.softmax(model(torch.tensor([ids], dtype=torch.long)), dim=1)[0]
    best = int(torch.argmax(probs))
    return best, float(probs[best])


# {"責務":{"text_cnn_predict":"文を一つ受け取り、ラベルと確率を返す（op: text_cnn_predict）"},
#  "引数":{"req":"model_dir・text（文字列）"},"戻り値":{"label":"ラベル","probability":"確率"}}
def text_cnn_predict(req):
    text = req.get("text")
    if not isinstance(text, str):
        raise ValueError("text は文字列で指定してください")
    model, cfg = load_model(req.get("model_dir"))
    best, prob = _predict_ids(model, encode(text, cfg["vocab"], max(cfg["widths"])))
    return {"label": cfg["labels"][best], "probability": prob}


# {"責務":{"text_cnn_evaluate":"ラベル付きデータの正解率を返す（op: text_cnn_evaluate）"},
#  "引数":{"req":"model_dir・dataset（ラベル<TAB>文）"},"戻り値":{"accuracy":"正解率","rows":"評価した行数"}}
def text_cnn_evaluate(req):
    model, cfg = load_model(req.get("model_dir"))
    rows = read_rows(req.get("dataset"))
    index = {label: i for i, label in enumerate(cfg["labels"])}
    min_len = max(cfg["widths"])
    correct = 0
    for label, text in rows:
        best, _ = _predict_ids(model, encode(text, cfg["vocab"], min_len))
        if best == index.get(label, -1):
            correct += 1
    return {"accuracy": correct / len(rows), "rows": len(rows)}


# {"責務":{"_int_in":"値が整数で、範囲の中にあるかを確かめる"},"引数":{"v":"値","lo":"下限","hi":"上限"},"戻り値":"真偽値"}
def _int_in(v, lo, hi):
    return isinstance(v, int) and not isinstance(v, bool) and lo <= v <= hi


# {"責務":{"text_cnn_report":"ラベル付きデータで Text CNN の判断の詳細（正解率・ラベル別の指標・混同行列）を返す（op: text_cnn_report）"},
#  "処理":["成果物を読み、各行の予測を求める","judgment.report_from で指標を組む"],
#  "引数":{"req":"model_dir と dataset（ラベル<TAB>文）"},
#  "戻り値":{"accuracy":"正解率","rows":"行数","labels":"ラベルごとの指標","confusion":"混同行列"},
#  "エラー":"成果物・データの誤りは ValueError"}
def text_cnn_report(req):
    import judgment
    model, cfg = load_model(req.get("model_dir"))
    rows = read_rows(req.get("dataset"))
    min_len = max(cfg["widths"])
    pairs = []
    for label, text in rows:
        best, _ = _predict_ids(model, encode(text, cfg["vocab"], min_len))
        pairs.append((label, cfg["labels"][best]))
    return judgment.report_from(pairs)
