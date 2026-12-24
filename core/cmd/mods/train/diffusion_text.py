#!/usr/bin/env python3
# テキストの拡散（マスク拡散）の最小実装（U921）。学習 1 step と生成の純粋な関数。
# 操作（OPS）の diffusion_train・diffusion_generate への接続は U923（保存・読込みと入力の検査を含む）。
import json
import os

import torch
import torch.nn.functional as F

from atomic_io import atomic_write
import run_stop  # 停止要求の登録と確認（N306）

T_MIN = 1e-3  # 伏せる割合の下限（1/t の重みの発散を防ぐ）
ARCH = "diffusion"  # config.json の arch（学習の arch の表には入れず、専用の操作から使う）
CONFIG_NAME = "config.json"  # 成果物の設定ファイル名
WEIGHTS_NAME = "model.pt"  # 成果物の重みファイル名
MAX_STEPS = 10000  # 学習の step 数の上限（誤って大きい値を渡して止まらないようにする）


# {"責務":{"TinyDenoiser":"伏せた列から全位置の語の確率を出す、双方向の小さな Transformer 符号化器"},
#  "フィールド":{"emb":"語の埋め込み（語彙 + MASK）","pos":"位置の埋め込み","enc":"双方向の符号化器","head":"出力の線形層"},
#  "補足":"語彙の大きさ vocab の次の id（vocab）を MASK として使う"}
class TinyDenoiser(torch.nn.Module):
    # {"責務":{"__init__":"層を作る"},"引数":{"vocab":"語彙の大きさ（MASK を除く）","d_model":"次元","n_layer":"層の数","n_head":"頭の数","context":"最大の長さ"}}
    def __init__(self, vocab, d_model=32, n_layer=2, n_head=2, context=32):
        super().__init__()
        self.vocab = vocab
        self.emb = torch.nn.Embedding(vocab + 1, d_model)
        self.pos = torch.nn.Embedding(context, d_model)
        layer = torch.nn.TransformerEncoderLayer(d_model, n_head, 2 * d_model, dropout=0.0, batch_first=True)
        self.enc = torch.nn.TransformerEncoder(layer, n_layer)
        self.head = torch.nn.Linear(d_model, vocab + 1)

    # {"責務":{"forward":"語の列から全位置の logits を返す"},"引数":{"x":"(B, L) の語の id"},"戻り値":"(B, L, vocab+1) の logits"}
    def forward(self, x):
        h = self.emb(x) + self.pos(torch.arange(x.shape[1], device=x.device))
        return self.head(self.enc(h))


# {"責務":{"_check_tokens":"学習の入力の列を検査する"},"引数":{"tokens":"(B, L) の整数テンソル","vocab":"語彙の大きさ"},
#  "エラー":{"ValueError":"テンソルでない・2 次元でない・空・整数でない・範囲外の id"}}
def _check_tokens(tokens, vocab):
    if not isinstance(tokens, torch.Tensor) or tokens.dim() != 2 or tokens.numel() == 0:
        raise ValueError("tokens は空でない (B, L) のテンソルにしてください")
    if tokens.dtype != torch.long:
        raise ValueError("tokens は整数（int64）にしてください")
    if int(tokens.min()) < 0 or int(tokens.max()) >= vocab:
        raise ValueError(f"tokens の id は 0 以上 {vocab} 未満にしてください")


# {"責務":{"mask_tokens":"列ごとに割合 t を引き、各位置を確率 t で MASK にする（前向きの過程）"},
#  "処理":["t を (T_MIN, 1] の一様乱数で列ごとに引く","各位置を確率 t で伏せる","伏せた位置が 0 の列は、1 か所を伏せる"],
#  "引数":{"tokens":"(B, L)","vocab":"語彙の大きさ（MASK の id と同じ）","gen":"torch.Generator"},
#  "戻り値":{"noisy":"伏せた列","masked":"伏せた位置の真偽値 (B, L)","t":"(B,) の割合"}}
def mask_tokens(tokens, vocab, gen):
    _check_tokens(tokens, vocab)
    b, n = tokens.shape
    t = T_MIN + (1 - T_MIN) * torch.rand(b, generator=gen)
    masked = torch.rand(b, n, generator=gen) < t[:, None]
    empty = ~masked.any(dim=1)
    if empty.any():  # 損失が 0 割りにならないよう、少なくとも 1 か所を伏せる
        pick = torch.randint(0, n, (b,), generator=gen)
        masked[empty, pick[empty]] = True
    noisy = torch.where(masked, torch.full_like(tokens, vocab), tokens)
    return noisy, masked, t


# {"責務":{"train_step":"拡散の学習を 1 step 進める（伏せた位置の交差エントロピーを 1/t で重み付けして平均する）"},
#  "処理":["mask_tokens で伏せる","モデルで logits を出し、伏せた位置だけの損失を 1/t で重み付けする","逆伝播して optimizer を 1 回進める"],
#  "引数":{"model":"(B, L)→(B, L, vocab+1) の nn.Module","optimizer":"最適化器","tokens":"(B, L) の整数","vocab":"語彙の大きさ","gen":"torch.Generator"},
#  "戻り値":{"loss":"有限の float"},"副作用":"model の重みを更新する",
#  "エラー":{"ValueError":"入力が不正、または損失が有限でない時"}}
def train_step(model, optimizer, tokens, vocab, gen):
    noisy, masked, t = mask_tokens(tokens, vocab, gen)
    logits = model(noisy)
    ce = F.cross_entropy(logits.reshape(-1, logits.shape[-1]), tokens.reshape(-1), reduction="none").reshape(tokens.shape)
    per_seq = (ce * masked).sum(dim=1) / masked.sum(dim=1) / t  # 列ごとの伏せた位置の平均を 1/t で重み付け
    loss = per_seq.mean()
    if not torch.isfinite(loss):
        raise ValueError("損失が有限ではありません")
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
    return float(loss.detach())


# {"責務":{"generate":"全てを MASK にした列から、確信度の高い位置を少しずつ確定して、長さ length の列を作る"},
#  "処理":["全位置を MASK にする","steps 回、全位置の確率を出し、伏せた位置の最尤の語と確信度を得る","埋まる数が length × i / steps になるよう、確信度の高い順に確定する（確定済みは変えない）"],
#  "引数":{"model":"train_step と同じ形のモデル","length":"作る長さ（1 以上）","steps":"反復の回数（1 以上 length 以下）","vocab":"語彙の大きさ"},
#  "戻り値":{"ids":"長さ length の整数のリスト（MASK を含まない）"},
#  "エラー":{"ValueError":"length・steps・vocab が不正な時"},"補足":"最尤の語（argmax）で決まるため乱数は使わず、同じ入力なら同じ結果"}
@torch.no_grad()
def generate(model, length, steps, vocab):
    if not (isinstance(length, int) and isinstance(steps, int) and isinstance(vocab, int)) or isinstance(length, bool):
        raise ValueError("length・steps・vocab は整数にしてください")
    if vocab < 1 or length < 1 or not (1 <= steps <= length):
        raise ValueError("vocab と length は 1 以上、steps は 1 以上 length 以下にしてください")
    x = torch.full((1, length), vocab, dtype=torch.long)
    for i in range(1, steps + 1):
        logits = model(x)[0, :, :vocab]  # MASK 自身は選ばない
        conf, pred = logits.softmax(-1).max(-1)
        still = x[0] == vocab
        conf = torch.where(still, conf, torch.full_like(conf, -1.0))  # 確定済みは対象外
        target = length * i // steps
        need = target - int((~still).sum())
        if need > 0:
            idx = conf.topk(need).indices
            x[0, idx] = pred[idx]
    return x[0].tolist()


# {"責務":{"_int_field":"要求の整数の項目を読む（bool と小数は拒否し、範囲外も拒否する）"},
#  "引数":{"req":"要求の辞書","key":"項目名","default":"省略時の値","lo":"下限","hi":"上限"},
#  "戻り値":{"value":"範囲内の整数"},"エラー":{"ValueError":"整数でない、または範囲外の時"}}
def _int_field(req, key, default, lo, hi):
    v = req.get(key, default)
    if isinstance(v, bool) or not isinstance(v, int) or not (lo <= v <= hi):
        raise ValueError(f"{key} は {lo} 以上 {hi} 以下の整数にしてください")
    return v


# {"責務":{"_read_tokens":"学習の要求の tokens（二重の list）を (B, L) の整数テンソルにする"},
#  "処理":["二重の空でない list か見る","列の長さが全て同じで、文脈長以下か見る","整数だけか見て、テンソルにする","既存の _check_tokens で範囲を見る"],
#  "引数":{"raw":"整数の list の list","context":"最大の長さ","vocab":"語彙の大きさ"},
#  "戻り値":{"tokens":"(B, L) の int64 テンソル"},
#  "エラー":{"ValueError":"二重の list でない・空・長さが揃わない・文脈長を超える・整数でない・範囲外の時"}}
def _read_tokens(raw, context, vocab):
    if not isinstance(raw, list) or not raw or not all(isinstance(r, list) and r for r in raw):
        raise ValueError("tokens は空でない列の list（二重の list）にしてください")
    n = len(raw[0])
    if any(len(r) != n for r in raw):
        raise ValueError("tokens の列の長さは全て同じにしてください")
    if n > context:
        raise ValueError(f"tokens の長さは文脈長 {context} 以下にしてください")
    if not all(isinstance(v, int) and not isinstance(v, bool) for r in raw for v in r):
        raise ValueError("tokens は整数にしてください")
    tokens = torch.tensor(raw, dtype=torch.long)
    _check_tokens(tokens, vocab)  # 範囲外の id は既存の検査で拒否する
    return tokens


# {"責務":{"save_artifact":"拡散の成果物（model.pt と config.json）を out_dir に原子的に保存する"},
#  "処理":["out_dir が無ければ作る","重みを model.pt に書く","設定を config.json に書く"],
#  "引数":{"out_dir":"保存先のフォルダ","model":"TinyDenoiser","cfg":"config.json に書く辞書（arch を含む）"},
#  "副作用":{"ファイル":"out_dir に model.pt と config.json を置き換えて書く"},
#  "補足":["model.pt を先に書き、config.json を後に書く（設定だけ新しく重みが古い状態を残さない）"]}
def save_artifact(out_dir, model, cfg):
    os.makedirs(out_dir, exist_ok=True)
    state = model.state_dict()
    atomic_write(os.path.join(out_dir, WEIGHTS_NAME), lambda f: torch.save(state, f))
    atomic_write(os.path.join(out_dir, CONFIG_NAME), json.dumps(cfg, ensure_ascii=False, indent=2).encode("utf-8"))


# {"責務":{"load_artifact":"save_artifact の成果物を読み、TinyDenoiser と設定を返す"},
#  "処理":["config.json と model.pt が両方あるか見る","config.json の arch が diffusion か見る","設定から TinyDenoiser の形を作り、重みを weights_only で読んで評価の状態にする"],
#  "引数":{"model_dir":"成果物のフォルダ"},
#  "戻り値":{"model":"重みを読んだ TinyDenoiser（評価の状態）","cfg":"config.json の辞書"},
#  "エラー":{"ValueError":"ファイルが無い・arch が diffusion でない・設定の項目が足りない時"}}
def load_artifact(model_dir):
    cfg_path = os.path.join(model_dir, CONFIG_NAME)
    weights_path = os.path.join(model_dir, WEIGHTS_NAME)
    if not (os.path.isfile(cfg_path) and os.path.isfile(weights_path)):
        raise ValueError("成果物のフォルダに config.json と model.pt がありません（diffusion_train で作った out_dir を指定してください）")
    with open(cfg_path, encoding="utf-8") as f:
        cfg = json.load(f)
    arch = cfg.get("arch") if isinstance(cfg, dict) else None
    if arch != ARCH:
        raise ValueError(f"拡散の生成は arch が diffusion の成果物だけです（arch: {arch!r}）")
    try:
        model = TinyDenoiser(cfg["vocab"], d_model=cfg["d_model"], n_layer=cfg["n_layer"], n_head=cfg["n_head"], context=cfg["context"])
    except (KeyError, TypeError) as e:
        raise ValueError("config.json の構造の項目が足りません") from e
    state = torch.load(weights_path, map_location="cpu", weights_only=True)
    model.load_state_dict(state)
    model.eval()
    return model, cfg


# {"責務":{"train_run":"拡散の学習を要求どおりに行い、成果物を out_dir に保存する（op: diffusion_train の本体）"},
#  "処理":["out_dir・語彙・構造・steps・seed・lr を検査する","tokens を検査してテンソルにする","TinyDenoiser と Adam を作り、train_step を steps 回回す","成果物を save_artifact で out_dir に保存する"],
#  "引数":{"req":"out_dir（文字列）・tokens（整数の二重の list）・vocab（必須）・d_model・n_layer・n_head・context・steps・seed・lr（省略可）"},
#  "戻り値":{"result":"out_dir・arch・steps・first_loss・last_loss・stopped・stopped_at_step の辞書（停止要求で止めた時は stopped が真で、その時点までの重みを保存する）"},
#  "副作用":{"ファイル":"out_dir に model.pt と config.json を書く。停止の時は stopped の EVENT を出す"},
#  "エラー":{"ValueError":"入力が不正な時（InputError への変換は trainer 側で行う）"},
#  "補足":["GGUF の書き出しは対象外（arch が diffusion の成果物は export_gguf が拒否する）","学習は CPU で行う（重みの書き出しと乱数は CPU のまま）"]}
def train_run(req):
    out_dir = req.get("out_dir")
    if not isinstance(out_dir, str) or not out_dir:
        raise ValueError("out_dir は空でない文字列にしてください")
    vocab = _int_field(req, "vocab", None, 1, 1 << 20)
    d_model = _int_field(req, "d_model", 32, 1, 1024)
    n_layer = _int_field(req, "n_layer", 2, 1, 8)
    n_head = _int_field(req, "n_head", 2, 1, 16)
    context = _int_field(req, "context", 32, 1, 1024)
    steps = _int_field(req, "steps", 100, 1, MAX_STEPS)
    seed = _int_field(req, "seed", 0, 0, 2**31 - 1)
    lr = req.get("lr", 1e-2)
    if isinstance(lr, bool) or not isinstance(lr, (int, float)) or not (0 < lr <= 1):
        raise ValueError("lr は 0 より大きく 1 以下の数にしてください")
    if d_model % n_head != 0:
        raise ValueError("d_model は n_head で割り切れるようにしてください")
    tokens = _read_tokens(req.get("tokens"), context, vocab)

    torch.manual_seed(seed)
    model = TinyDenoiser(vocab, d_model=d_model, n_layer=n_layer, n_head=n_head, context=context)
    opt = torch.optim.Adam(model.parameters(), lr=float(lr))
    gen = torch.Generator().manual_seed(seed)
    first = last = None
    done, stopped = 0, False
    with run_stop.run_registered(out_dir):  # 実行中として登録し、POST /ops/stop を受けられるようにする（N306）
        for _ in range(steps):
            if run_stop.stop_requested():  # 停止要求は一歩ごとに見る。今までの重みを保存して正常終了する
                stopped = True
                break
            last = train_step(model, opt, tokens, vocab, gen)  # 損失が有限でなければ train_step が ValueError を出す
            if first is None:
                first = last
            done += 1
    cfg = {"arch": ARCH, "vocab": vocab, "d_model": d_model, "n_layer": n_layer, "n_head": n_head,
           "context": context, "steps": done if stopped else steps, "seed": seed}
    save_artifact(out_dir, model, cfg)
    if stopped:
        run_stop.emit_stopped({"step": done, "steps": steps, "kind": "diffusion"})  # 停止で終わったことを EVENT で知らせる
    return {"out_dir": out_dir, "arch": ARCH, "steps": done if stopped else steps, "first_loss": first,
            "last_loss": last, "stopped": stopped, "stopped_at_step": done}


# {"責務":{"generate_run":"保存された拡散の成果物から、長さ length の列を生成する（op: diffusion_generate の本体）"},
#  "処理":["model_dir を検査し、load_artifact で成果物を読む","length が文脈長以下か、vocab が成果物と同じかを見る","generate で列を作る"],
#  "引数":{"req":"model_dir（文字列）・length・steps・vocab（整数）"},
#  "戻り値":{"result":"ids（長さ length の整数のリスト）と length の辞書"},
#  "副作用":"なし（成果物は読むだけ）",
#  "エラー":{"ValueError":"model_dir が不正・成果物が無い・arch が違う・vocab が成果物と違う・length が文脈長を超える時"}}
def generate_run(req):
    model_dir = req.get("model_dir")
    if not isinstance(model_dir, str) or not model_dir:
        raise ValueError("model_dir は空でない文字列にしてください")
    model, cfg = load_artifact(model_dir)
    length, steps, vocab = req.get("length"), req.get("steps"), req.get("vocab")
    if isinstance(length, bool) or not isinstance(length, int) or not (1 <= length <= cfg["context"]):
        raise ValueError(f"length は 1 以上 {cfg['context']} 以下の整数にしてください（文脈長）")
    if isinstance(vocab, bool) or vocab != cfg["vocab"]:
        raise ValueError(f"vocab は成果物と同じ {cfg['vocab']} にしてください")
    ids = generate(model, length, steps, vocab)  # steps の検査は generate が行う
    return {"ids": ids, "length": length}
