#!/usr/bin/env python3
# テキストの拡散（マスク拡散）の最小実装（U921）。学習 1 step と生成の純粋な関数。操作（OPS）には未登録。
import torch
import torch.nn.functional as F

T_MIN = 1e-3  # 伏せる割合の下限（1/t の重みの発散を防ぐ）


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
