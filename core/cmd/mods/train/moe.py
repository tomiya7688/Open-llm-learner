# MoE（Mixture of Experts：experts・top-k・router）の層（U545）。総パラメータ数と有効（active）パラメータ数を別々に指定できる。
# {"責務":{"module":"全結合を router と複数の expert に置き換えた Llama 系の言語モデルと、目標の総数・有効数から expert の数と幅を決める計画"},
#  "処理":["router が各位置の expert の確率を出し、上位 k 個だけを選んで重みを再正規化する","選ばれた expert（SwiGLU）の出力を重み付きで足す","共有 expert は常に通す"],
#  "補足":["trainer.py とは循環を避けるため、RMSNorm・RoPE は trainer のモジュールを引数 base で受け取る","負荷の偏りの損失（aux_loss）はモデルが持つ。学習ループへの足し込みは with_aux（U581）"]}
import math

import torch
import torch.nn as nn
import torch.nn.functional as F

DEFAULT_TOP_K = 2  # 既定の top-k
MAX_EXPERTS = 64  # 計画で探す expert 数の上限
AUX_KEYS = ("target_total_parameters", "target_active_parameters", "experts", "top_k", "shared_experts", "expert_hidden", "aux_coef")


# {"責務":{"is_pos_int":"真の整数（bool を除く）で 1 以上かを返す"},"引数":{"v":"検査する値"},"戻り値":{"ok":"真偽"}}
def is_pos_int(v):
    return isinstance(v, int) and not isinstance(v, bool) and v >= 1


# {"責務":{"check_spec":"moe の指定（辞書）の形と値の範囲を検査して、正規化した辞書を返す"},
#  "処理":["未知のキーを拒否する","総数と有効数は両方を指定するか、experts と expert_hidden を直接指定する","experts>=1、top_k>=1、top_k<=experts、shared>=0 を確かめる"],
#  "引数":{"spec":"指定の辞書"},"戻り値":{"spec":"検査済みの辞書（コピー）"},"エラー":{"ValueError":"形や範囲が正しくない時"}}
def check_spec(spec):
    if not isinstance(spec, dict):
        raise ValueError("moe は辞書で指定してください")
    for key in spec:
        if key not in AUX_KEYS:
            raise ValueError(f"moe に未知のキーがあります: {key}")
    out = dict(spec)
    for key in ("target_total_parameters", "target_active_parameters", "experts", "top_k", "expert_hidden"):
        if key in out and not is_pos_int(out[key]):
            raise ValueError(f"moe.{key} は 1 以上の整数で指定してください")
    sh = out.get("shared_experts", 0)
    if not isinstance(sh, int) or isinstance(sh, bool) or sh < 0:
        raise ValueError("moe.shared_experts は 0 以上の整数で指定してください")
    coef = out.get("aux_coef", 0.01)
    if isinstance(coef, bool) or not isinstance(coef, (int, float)) or not math.isfinite(coef) or coef < 0:
        raise ValueError("moe.aux_coef は 0 以上の有限な数で指定してください")
    direct = "experts" in out and "expert_hidden" in out
    targeted = "target_total_parameters" in out and "target_active_parameters" in out
    if not direct and not targeted:
        raise ValueError("moe は target_total_parameters と target_active_parameters の両方、または experts と expert_hidden を指定してください")
    if "experts" in out and "top_k" in out and out["top_k"] > out["experts"]:
        raise ValueError("moe.top_k は experts 以下にしてください")
    if targeted and out["target_active_parameters"] >= out["target_total_parameters"]:
        raise ValueError("target_active_parameters は target_total_parameters より小さくしてください")
    return out


# {"責務":{"fixed_params":"expert を除いた固定の重みの数（埋め込み・出力層・注意・正規化）を数える"},
#  "引数":{"d":"次元","layers":"層の数","heads":"頭数","kv_heads":"KV の頭数","vocab":"語彙の数"},"戻り値":{"n":"個数"}}
def fixed_params(d, layers, heads, kv_heads, vocab):
    kv_dim = kv_heads * (d // heads)
    per_layer = 2 * d * d + 2 * d * kv_dim + 2 * d  # q・o、k・v、二つの正規化
    return 2 * vocab * d + d + layers * per_layer  # 埋め込み、出力層、最後の正規化


# {"責務":{"count_params":"expert の数・幅から、総数と有効数を計算する"},
#  "引数":{"fixed":"固定の重みの数","d":"次元","layers":"層","experts":"expert の数","top_k":"選ぶ数","shared":"共有 expert の数","hidden":"expert の幅"},
#  "戻り値":{"total":"総パラメータ数","active":"1 トークンあたりの有効パラメータ数"}}
def count_params(fixed, d, layers, experts, top_k, shared, hidden):
    one = 3 * d * hidden  # SwiGLU の三つの行列
    router = d * experts
    total = fixed + layers * (router + (experts + shared) * one)
    active = fixed + layers * (router + (top_k + shared) * one)
    return total, active


# {"責務":{"plan":"目標の総数と有効数から、expert の数と幅を決める（指定された値は優先する）"},
#  "処理":["experts と expert_hidden の直接指定があればそのまま使う","無ければ experts を top_k+1 から上限まで走らせ、幅を総数に合わせて丸め、有効数が目標に最も近い組を選ぶ"],
#  "引数":{"spec":"moe の指定","d":"次元","layers":"層","heads":"頭数","kv_heads":"KV の頭数（None は heads）","vocab":"語彙の数"},
#  "戻り値":{"plan":"experts・top_k・shared_experts・expert_hidden・total・active・aux_coef の辞書"},
#  "エラー":{"ValueError":"目標が固定部分より小さいなど、実現できない時"}}
def plan(spec, d, layers, heads, kv_heads, vocab):
    spec = check_spec(spec)
    kv_heads = heads if kv_heads is None else kv_heads
    fixed = fixed_params(d, layers, heads, kv_heads, vocab)
    top_k = spec.get("top_k", DEFAULT_TOP_K)
    shared = spec.get("shared_experts", 0)
    if "experts" in spec and "expert_hidden" in spec:
        e, h = spec["experts"], spec["expert_hidden"]
        if top_k > e:
            raise ValueError("moe.top_k は experts 以下にしてください")
    else:
        t, a = spec["target_total_parameters"], spec["target_active_parameters"]
        if a <= fixed:
            raise ValueError(f"target_active_parameters が固定部分（{fixed}）以下で、expert を置けません")
        cands = [spec["experts"]] if "experts" in spec else range(top_k + 1, MAX_EXPERTS + 1)
        best = None
        for ne in cands:
            if top_k > ne:
                continue
            nh = round((t - fixed - layers * d * ne) / (layers * (ne + shared) * 3 * d))
            if "expert_hidden" in spec:
                nh = spec["expert_hidden"]
            if nh < 1:
                continue
            tot, act = count_params(fixed, d, layers, ne, top_k, shared, nh)
            err = abs(act - a) + abs(tot - t) * 1e-3  # 有効数を主、総数を従にして選ぶ
            if best is None or err < best[0]:
                best = (err, ne, nh)
        if best is None:
            raise ValueError("目標の総パラメータ数では expert を置けません（総数を増やすか、層・次元を小さくしてください）")
        e, h = best[1], best[2]
    total, active = count_params(fixed, d, layers, e, top_k, shared, h)
    return {"experts": e, "top_k": top_k, "shared_experts": shared, "expert_hidden": h, "total": total, "active": active,
            "aux_coef": spec.get("aux_coef", 0.01)}


# {"責務":{"Expert":"SwiGLU の一つの expert（gate・up・down の三つの全結合）"},"引数":{"d":"次元","hidden":"中間の幅"}}
class Expert(nn.Module):
    def __init__(self, d, hidden):
        super().__init__()
        self.gate = nn.Linear(d, hidden, bias=False)
        self.up = nn.Linear(d, hidden, bias=False)
        self.down = nn.Linear(hidden, d, bias=False)

    # {"責務":{"forward":"SwiGLU を通す"},"引数":{"x":"（N, d）"},"戻り値":{"y":"（N, d）"}}
    def forward(self, x):
        return self.down(F.silu(self.gate(x)) * self.up(x))


# {"責務":{"MoeFFN":"router と experts からなる全結合の置き換え（top-k の疎な選択と共有 expert つき）"},
#  "引数":{"d":"次元","experts":"expert の数","top_k":"選ぶ数","hidden":"expert の幅","shared":"共有 expert の数"},
#  "フィールド":{"router":"expert ごとのロジットを出す全結合","aux":"直近の forward の負荷偏りの損失（スカラ）"},
#  "エラー":{"ValueError":"experts が 1 未満、top_k が範囲外、hidden が 1 未満の時（空の experts を拒否）"}}
class MoeFFN(nn.Module):
    def __init__(self, d, experts, top_k, hidden, shared=0):
        super().__init__()
        if not is_pos_int(experts):
            raise ValueError("experts は 1 以上の整数にしてください（空の experts は作れません）")
        if not is_pos_int(top_k) or top_k > experts:
            raise ValueError("top_k は 1 以上 experts 以下の整数にしてください")
        if not is_pos_int(hidden):
            raise ValueError("expert の幅は 1 以上の整数にしてください")
        self.experts_n, self.top_k = experts, top_k
        self.router = nn.Linear(d, experts, bias=False)
        self.experts = nn.ModuleList(Expert(d, hidden) for _ in range(experts))
        self.shared = nn.ModuleList(Expert(d, hidden) for _ in range(shared))
        self.aux = None

    # {"責務":{"route":"router の出力から、top-k の expert 番号と、k 個の合計が 1 になる重みを出す"},
    #  "引数":{"x":"（N, d）"},"戻り値":{"probs":"全 expert の確率（N, E。各行の合計 1）","idx":"選ばれた番号（N, k）","w":"再正規化した重み（N, k。各行の合計 1）"}}
    def route(self, x):
        probs = F.softmax(self.router(x), dim=-1)
        top, idx = probs.topk(self.top_k, dim=-1)
        return probs, idx, top / top.sum(dim=-1, keepdim=True)

    # {"責務":{"forward":"各位置を top-k の expert に通して重み付きで足す。共有 expert は全位置に足す"},
    #  "処理":["route で選ぶ","expert ごとに、選ばれた位置だけを集めて計算し、重みを掛けて戻す","Switch 形式の負荷偏り損失 E*Σ f_i*P_i を self.aux に残す"],
    #  "引数":{"h":"（B, T, d）"},"戻り値":{"y":"（B, T, d）"}}
    def forward(self, h):
        b, t, d = h.shape
        x = h.reshape(-1, d)
        probs, idx, w = self.route(x)
        out = torch.zeros_like(x)
        for e, ex in enumerate(self.experts):
            rows, slot = (idx == e).nonzero(as_tuple=True)
            if rows.numel():
                out.index_add_(0, rows, ex(x[rows]) * w[rows, slot].unsqueeze(-1))
        for ex in self.shared:
            out = out + ex(x)
        frac = F.one_hot(idx, self.experts_n).sum(dim=1).float().mean(dim=0) / self.top_k  # 選ばれた割合 f_i
        self.aux = self.experts_n * (frac * probs.mean(dim=0)).sum()
        return out.reshape(b, t, d)


# {"責務":{"MoeBlock":"RMSNorm・RoPE つき注意と MoeFFN の一層（注意は LlamaBlock と同じ規則）"},
#  "引数":{"base":"trainer のモジュール（RMSNorm・apply_rope を借りる）","d":"次元","heads":"頭数","kv_heads":"KV の頭数","ffn":"MoeFFN"}}
class MoeBlock(nn.Module):
    def __init__(self, base, d, heads, kv_heads, ffn):
        super().__init__()
        self.base, self.heads, self.kv_heads = base, heads, kv_heads
        kv_dim = kv_heads * (d // heads)
        self.attn_norm = base.RMSNorm(d)
        self.q = nn.Linear(d, d, bias=False)
        self.k = nn.Linear(d, kv_dim, bias=False)
        self.v = nn.Linear(d, kv_dim, bias=False)
        self.o = nn.Linear(d, d, bias=False)
        self.ffn_norm = base.RMSNorm(d)
        self.ffn = ffn

    # {"責務":{"attend":"注意（RoPE・GQA）を計算して残差に足す。kv があれば過去に連結して一位置ずつ計算する"},
    #  "引数":{"h":"（B, T, d）","cos":"RoPE cos","sin":"RoPE sin","kv":"過去の（鍵, 値）または None"},"戻り値":"（h, 新しい（鍵, 値））"}
    def attend(self, h, cos, sin, kv=None):
        b, t, d = h.shape
        hd = d // self.heads
        a = self.attn_norm(h)
        q = self.base.apply_rope(self.q(a).view(b, t, self.heads, hd).transpose(1, 2), cos, sin)
        k = self.base.apply_rope(self.k(a).view(b, t, self.kv_heads, hd).transpose(1, 2), cos, sin)
        v = self.v(a).view(b, t, self.kv_heads, hd).transpose(1, 2)
        if kv is not None:
            k, v = torch.cat([kv[0], k], dim=2), torch.cat([kv[1], v], dim=2)
        new = (k, v)
        if self.kv_heads != self.heads:
            g = self.heads // self.kv_heads
            k, v = k.repeat_interleave(g, dim=1), v.repeat_interleave(g, dim=1)
        att = F.scaled_dot_product_attention(q, k, v, is_causal=kv is None)
        return h + self.o(att.transpose(1, 2).reshape(b, t, d)), new

    # {"責務":{"forward":"一層を通す"},"引数":{"h":"（B, T, d）","cos":"cos","sin":"sin"},"戻り値":{"h":"（B, T, d）"}}
    def forward(self, h, cos, sin):
        h, _ = self.attend(h, cos, sin)
        return h + self.ffn(self.ffn_norm(h))

    # {"責務":{"step":"新しい一位置を、キャッシュを使って計算する"},"引数":{"h":"（B, 1, d）","cos":"cos","sin":"sin","kv":"過去の（鍵, 値）"},"戻り値":"（h, 新しい（鍵, 値））"}
    def step(self, h, cos, sin, kv=None):
        h, new = self.attend(h, cos, sin, kv)
        return h + self.ffn(self.ffn_norm(h)), new


# {"責務":{"MoeLM":"MoE の言語モデル（Llama 系の注意と、MoeFFN の全結合）"},
#  "引数":{"base":"trainer のモジュール","d":"次元","layers":"層","heads":"頭数","vocab":"語彙","kv_heads":"KV の頭数（None は heads）","p":"plan の結果"},
#  "フィールド":{"plan":"採用した計画（総数・有効数を含む）"},
#  "補足":["lora_linears は空（LoRA は head だけ）。aux_loss() を学習の損失に足すと負荷が均される"]}
class MoeLM(nn.Module):
    def __init__(self, base, d, layers, heads, vocab, kv_heads, p):
        super().__init__()
        kv_heads = heads if kv_heads is None else kv_heads
        self.heads, self.plan = heads, p
        self.tok = nn.Embedding(vocab, d)
        self.blocks = nn.ModuleList(
            MoeBlock(base, d, heads, kv_heads, MoeFFN(d, p["experts"], p["top_k"], p["expert_hidden"], p["shared_experts"])) for _ in range(layers))
        self.norm = base.RMSNorm(d)
        self.head = nn.Linear(d, vocab, bias=False)
        self.base = base

    # {"責務":{"lora_linears":"LoRA の対象。moe は出力層だけに当てるため空"},"戻り値":{"items":"空の列"}}
    def lora_linears(self):
        return []

    # {"責務":{"aux_loss":"直近の forward の負荷偏り損失を、係数を掛けて層の平均で返す"},"戻り値":{"loss":"スカラ（forward 前は 0）"}}
    def aux_loss(self):
        parts = [blk.ffn.aux for blk in self.blocks if blk.ffn.aux is not None]
        if not parts:
            return torch.zeros(())
        return self.plan["aux_coef"] * torch.stack(parts).mean()

    # {"責務":{"forward":"語彙の列から各位置の次の語彙のロジットを出す"},"引数":{"x":"（B, T）"},"戻り値":{"logits":"（B, T, vocab）"}}
    def forward(self, x):
        h = self.tok(x)
        cos, sin = self.base.rope_angles(x.shape[1], h.shape[-1] // self.heads, x.device)
        for blk in self.blocks:
            h = blk(h, cos, sin)
        return self.head(self.norm(h))

    # {"責務":{"step":"一つの新しい語彙をキャッシュ付きで計算する"},"引数":{"x":"（B, 1）","pos":"位置","caches":"層ごとの（鍵, 値）"},"戻り値":"（ロジット（B, vocab）, 新しいキャッシュ）"}
    def step(self, x, pos, caches):
        h = self.tok(x)
        cos, sin = self.base.rope_angles(pos + 1, h.shape[-1] // self.heads, x.device)
        cos, sin = cos[pos:pos + 1], sin[pos:pos + 1]
        new = []
        for blk, kv in zip(self.blocks, caches):
            h, kv2 = blk.step(h, cos, sin, kv)
            new.append(kv2)
        return self.head(self.norm(h))[:, -1], new


# {"責務":{"build":"設定の moe 指定から計画を立て、MoeLM を作る"},
#  "引数":{"base":"trainer のモジュール","cfg":"検査済みの設定（moe キーを含む）","vocab":"語彙の数"},"戻り値":{"model":"MoeLM"},"エラー":{"ValueError":"指定が不正または実現できない時"}}
def build(base, cfg, vocab):
    p = plan(cfg.get("moe"), cfg["d_model"], cfg["n_layer"], cfg["n_head"], cfg.get("n_kv_head"), vocab)
    return MoeLM(base, cfg["d_model"], cfg["n_layer"], cfg["n_head"], vocab, cfg.get("n_kv_head"), p)


# {"責務":{"with_aux":"学習ループの損失に、MoE の負荷偏り損失（aux_loss）を足して返す"},
#  "処理":["モデルが aux_loss を持たない（MoE 以外）、または aux_coef が 0 の時は、loss をそのまま返す（従来と同じ）","それ以外は aux_loss を fp32 にして loss と同じ装置で足す"],
#  "引数":{"model":"学習中のモデル","loss":"交差エントロピーなどの損失（スカラ）"},"戻り値":{"loss":"足した後の損失（足さない時は引数と同一のオブジェクト）"}}
def with_aux(model, loss):
    fn = getattr(model, "aux_loss", None)
    plan_ = getattr(model, "plan", None)
    if fn is None or not isinstance(plan_, dict) or not plan_.get("aux_coef"):
        return loss
    return loss + fn().float().to(loss.device)
