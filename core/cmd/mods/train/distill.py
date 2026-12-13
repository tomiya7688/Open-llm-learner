# 蒸留（U262b）。教師の出力の確率を、小さい生徒に学習させる。生徒は教師と同じ語彙・文脈の上限を使う。
# {"責務":{"module":"教師の確率（温度つき）と正解の両方に近づけるよう、生徒を学習し、成果物として残す"},
#  "処理":["教師と生徒の構造・語彙・文脈を検査する","生徒の損失（温度 T の KL と正解の交差エントロピーの混合）で学習する","生徒を成果物（config.json・model.pt・tokenizer.json）に残す"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"out_dir に生徒の成果物を書く"}}
import json
import os
import shutil

import torch
import torch.nn as nn
import torch.nn.functional as F

import ssm
import trainer

MAX_STEPS = 500
MAX_T = 10.0
# 生徒の種類（U658）。transformer・llama は従来どおり、gru・lstm は小さな RNN、ssm は対角の線形再帰
# small_encoder は小さな双方向の Transformer 符号化器（U816）
STUDENT_KINDS = ("transformer", "llama", "gru", "lstm", "ssm", "small_encoder")


# {"責務":{"SmallEncoder":"1 層の小さな双方向 Transformer 符号化器の生徒（因果マスクなし。U816）"},
#  "処理":["埋め込みと位置の埋め込みを足す","1 層の符号化器で全位置を見て符号化する","語彙の大きさの出力へ線形に写す"],
#  "引数":{"vocab":"語彙の大きさ","d_model":"隠れ次元","n_head":"注意の頭数（d_model を割り切れない時は 1）","context":"位置の埋め込みの最大長"},
#  "戻り値":{"forward":"batch×長さ×語彙 のロジット（既存の生徒と同じ形）"}}
class SmallEncoder(nn.Module):
    def __init__(self, vocab, d_model, n_head, context):
        super().__init__()
        if n_head < 1 or d_model % n_head != 0:
            n_head = 1  # 割り切れない頭数は 1 に落とす
        self.emb = nn.Embedding(vocab, d_model)
        self.pos = nn.Embedding(context, d_model)
        layer = nn.TransformerEncoderLayer(d_model, n_head, dim_feedforward=d_model * 2,
                                           dropout=0.0, batch_first=True)
        self.enc = nn.TransformerEncoder(layer, num_layers=1, enable_nested_tensor=False)
        self.out = nn.Linear(d_model, vocab)

    def forward(self, x):
        pos = torch.arange(x.size(1), device=x.device)
        h = self.emb(x) + self.pos(pos)[None]
        return self.out(self.enc(h))


# {"責務":{"_make_student":"生徒の種類から生徒のモデルを作る"},
#  "処理":["未知の種類を拒否する","ssm は ssm.SSM を、small_encoder は SmallEncoder を、それ以外は trainer.make_model を使う"],
#  "引数":{"cfg":"arch・d_model・n_layer・n_head・context・vocab_merges を持つ設定"},
#  "戻り値":{"model":"nn.Module（出力は batch×長さ×語彙）"},
#  "エラー":{"ValueError":"生徒の種類が STUDENT_KINDS に無い時"}}
def _make_student(cfg):
    kind = cfg["arch"]
    if kind not in STUDENT_KINDS:
        raise ValueError(f"生徒の種類は {', '.join(STUDENT_KINDS)} のいずれかにしてください: {kind!r}")
    if kind == "ssm":
        return ssm.SSM(trainer.VOCAB + cfg["vocab_merges"], cfg["d_model"])
    if kind == "small_encoder":
        return SmallEncoder(trainer.VOCAB + cfg["vocab_merges"], cfg["d_model"], cfg["n_head"], cfg["context"])
    return trainer.make_model(cfg)


def _check(req):
    # {"責務":{"_check":"蒸留の入力（温度・混合・反復数・生徒の構造）を検査する"},"引数":{"req":"入力"},"戻り値":{"opts":"検査済みの値の辞書"},"エラー":{"InputError":"範囲外の時"}}
    steps = req.get("steps", 100)
    if isinstance(steps, bool) or not isinstance(steps, int) or not 1 <= steps <= MAX_STEPS:
        raise trainer.InputError(f"steps は 1 から {MAX_STEPS} の整数にしてください")
    temp = req.get("temperature", 2.0)
    if isinstance(temp, bool) or not isinstance(temp, (int, float)) or not 0 < temp <= MAX_T:
        raise trainer.InputError(f"temperature は 0 より大きく {MAX_T} 以下の数にしてください")
    alpha = req.get("alpha", 0.5)
    if isinstance(alpha, bool) or not isinstance(alpha, (int, float)) or not 0 <= alpha <= 1:
        raise trainer.InputError("alpha は 0 から 1 の数にしてください（蒸留の損失の割合）")
    lr = req.get("lr", 3e-3)
    if isinstance(lr, bool) or not isinstance(lr, (int, float)) or not 0 < lr < 1:
        raise trainer.InputError("lr は 0 より大きく 1 未満の数にしてください")
    return {"steps": steps, "temperature": float(temp), "alpha": float(alpha), "lr": float(lr)}


def distill(req):
    # {"責務":{"distill":"教師の出力を使って生徒を学習し、生徒の成果物を残す（op: distill）"},
    #  "処理":["入力を検査する","教師を読み、生徒を作る（語彙・文脈は教師に合わせる）","損失 = α·T²·KL(教師||生徒) + (1−α)·CE(正解) で学習する","生徒の検証の損失を教師と並べて記録する"],
    #  "引数":{"req":"teacher_dir（教師の成果物）・out_dir（生徒の出力先）・dataset・arch・d_model・n_layer・n_head・context と、任意で steps・temperature・alpha・lr・seed"},
    #  "戻り値":{"teacher_loss":"教師の検証の損失","student_loss_before":"学習前の生徒の検証の損失","student_loss":"学習後の生徒の検証の損失"},
    #  "エラー":{"InputError":"構造・語彙・文脈・入力・範囲が合わない時"}}
    opts = _check(req)
    teacher_dir = trainer.need_str(req, "teacher_dir")
    out_dir = trainer.need_str(req, "out_dir")
    dataset = trainer.need_str(req, "dataset")
    device = trainer.pick_device(req.get("device", "cpu"))
    teacher, tcfg, merges = trainer.load_model(teacher_dir, device)
    teacher.eval()
    if os.path.realpath(teacher_dir) == os.path.realpath(out_dir):
        raise trainer.InputError("生徒の出力先は教師と別のフォルダにしてください")
    ctx = req.get("context", tcfg["context"])
    if isinstance(ctx, bool) or not isinstance(ctx, int) or not 1 <= ctx <= tcfg["context"]:
        raise trainer.InputError(f"context は 1 から教師の文脈 {tcfg['context']} の整数にしてください")
    cfg = {"arch": req.get("arch", "transformer"), "d_model": req.get("d_model", 16),
           "n_layer": req.get("n_layer", 1), "n_head": req.get("n_head", 2), "context": ctx,
           "vocab_merges": tcfg["vocab_merges"], "pre_tokenizer": tcfg.get("pre_tokenizer", "none"),
           "batch_size": tcfg["batch_size"]}
    if cfg["arch"] not in STUDENT_KINDS:
        raise trainer.InputError("生徒の構造は transformer・llama・gru・lstm・ssm・small_encoder のいずれかにしてください（蒸留の出力は語彙の全体を使うため）")
    seed = req.get("seed", 0)
    torch.manual_seed(seed)
    student = _make_student(cfg).to(device)
    raw = trainer.load_tokens(dataset)
    tokens = trainer.encode_bpe(raw, merges, cfg["pre_tokenizer"])
    if len(tokens) <= ctx + 1:
        raise trainer.InputError("学習データが短すぎます（文脈より長いデータにしてください）")
    before = trainer.evaluate_loss(student, tokens, ctx, cfg["batch_size"], device)
    opt = torch.optim.AdamW(student.parameters(), lr=opts["lr"])
    gen = torch.Generator().manual_seed(seed)
    T, a = opts["temperature"], opts["alpha"]
    student.train()
    for _ in range(opts["steps"]):
        x, y = trainer.batch(tokens, ctx, cfg["batch_size"], gen)
        x, y = x.to(device), y.to(device)
        with torch.no_grad():
            t_logits = teacher(x)
        s_logits = student(x)
        kl = F.kl_div(F.log_softmax(s_logits / T, dim=-1), F.softmax(t_logits / T, dim=-1),
                      reduction="batchmean") * (T * T)
        ce = F.cross_entropy(s_logits.reshape(-1, s_logits.size(-1)), y.reshape(-1))
        loss = a * kl + (1 - a) * ce
        opt.zero_grad()
        loss.backward()
        opt.step()
    student.eval()
    after = trainer.evaluate_loss(student, tokens, ctx, cfg["batch_size"], device)
    teacher_loss = trainer.evaluate_loss(teacher, tokens, ctx, cfg["batch_size"], device)
    os.makedirs(out_dir, exist_ok=True)
    config = {"format": "open-llm-learner.language-model", "arch": cfg["arch"], "d_model": cfg["d_model"],
              "n_layer": cfg["n_layer"], "n_head": cfg["n_head"], "context": ctx,
              "vocab_size": trainer.VOCAB + cfg["vocab_merges"], "vocab_merges": cfg["vocab_merges"],
              "pre_tokenizer": cfg["pre_tokenizer"], "batch_size": cfg["batch_size"],
              "source": "distillation", "temperature": T, "alpha": a}
    with open(os.path.join(out_dir, "config.json"), "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    torch.save({k: v.detach().cpu() for k, v in student.state_dict().items()}, os.path.join(out_dir, "model.pt"))
    tok = os.path.join(teacher_dir, "tokenizer.json")
    if os.path.isfile(tok):
        shutil.copy2(tok, os.path.join(out_dir, "tokenizer.json"))
    return {"teacher_loss": float(teacher_loss), "student_loss_before": float(before), "student_loss": float(after)}
