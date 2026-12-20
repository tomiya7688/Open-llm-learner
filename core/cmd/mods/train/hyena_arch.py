#!/usr/bin/env python3
# Hyena の言語モデル（arch "hyena"。AR02）。入力に依存する長距離の畳み込み（暗黙のフィルタ＋FFT の因果畳み込み）と、ゲートの掛け算で作る。
# {"責務":{"HyenaLM":"Hyena の層を重ねた言語モデル。学習・保存・生成は trainer の既存の経路（forward で窓ごとに計算）を使う"},
#  "補足":["torch が無い環境では import の時点で ImportError になる（代わりの実装には切り替えない）"]}
import math

import torch
import torch.nn as nn
import torch.nn.functional as F

VOCAB = 256  # trainer.VOCAB と同じ既定の語彙の大きさ（単独で読めるように重複して持つ）
POS_SCALE = 1024.0  # 位置を割る固定の基準（絶対位置 / POS_SCALE）。系列長に依らないので、同じ位置の値は常に同じになる


# {"責務":{"HyenaFilter":"長い畳み込みの暗黙のフィルタ。位置の符号化を小さな MLP（sin 活性）に通し、チャンネルごとの減衰の窓を掛けて、長さ L のカーネルを作る"},
#  "フィールド":{"mlp":"位置の符号化から（L, d）のカーネルを作る層","rate_raw":"チャンネルごとの減衰率の元の値（softplus で正にする）"},
#  "補足":["位置は固定の基準 POS_SCALE で割った絶対位置を使う。系列長 L に依らないため、同じ位置のフィルタは長さに関係なく同じ値になり、先頭が一致する（prefix 不変）"]}
class HyenaFilter(nn.Module):
    # {"責務":{"__init__":"フィルタの層と減衰の初期値を作る"},"引数":{"d":"チャンネル数","freqs":"位置の符号化に使う周波数の数","hidden":"MLP の隠れ層の幅","omega":"sin 活性の角周波数"}}
    def __init__(self, d, freqs=8, hidden=32, omega=10.0):
        super().__init__()
        self.freqs = freqs
        self.omega = omega
        self.l1 = nn.Linear(1 + 2 * freqs, hidden)
        self.l2 = nn.Linear(hidden, hidden)
        self.l3 = nn.Linear(hidden, d)
        # 初めの減衰率はチャンネルごとに対数的に散らす（短い依存と長い依存を両方持てるように）
        rates = torch.logspace(math.log10(0.3), math.log10(3.0), d)
        self.rate_raw = nn.Parameter(torch.log(torch.expm1(rates)))

    # {"責務":{"forward":"長さ L の、チャンネルごとのフィルタ（L, d）を作る"},
    #  "処理":["絶対位置 t を POS_SCALE で割り、sin と cos の符号化を作る","MLP を二回の sin 活性で通してカーネルの値にする","t に比例する指数の減衰の窓を掛ける"],
    #  "引数":{"L":"フィルタの長さ（系列の長さ）","device":"計算装置"},"戻り値":{"h":"（L, d）のフィルタ"}}
    def forward(self, L, device):
        # 位置は絶対位置を固定の基準で割る。L で割ると系列長が変わるたびに過去の位置の値が変わり、prefix 不変が崩れる
        t = torch.arange(L, device=device, dtype=torch.float32).unsqueeze(1) / POS_SCALE  # (L, 1)
        k = torch.arange(1, self.freqs + 1, device=device, dtype=torch.float32)
        emb = torch.cat([t, torch.sin(2 * math.pi * k * t), torch.cos(2 * math.pi * k * t)], dim=1)  # (L, 1 + 2*freqs)
        h = torch.sin(self.omega * self.l1(emb))
        h = torch.sin(self.omega * self.l2(h))
        h = self.l3(h)  # (L, d)
        rate = F.softplus(self.rate_raw)  # (d,)、正の減衰率
        window = torch.exp(-rate.unsqueeze(0) * t * 8.0)  # (L, d)。遠い位置ほど小さくなる
        return h * window


# {"責務":{"causal_long_conv":"チャンネルごとの長い因果畳み込みを FFT で計算する（位置 t は過去の位置 t-s だけを使う）"},
#  "引数":{"u":"入力（B, T, d）","h":"フィルタ（T, d）"},"戻り値":{"y":"（B, T, d）の畳み込みの結果"},
#  "補足":["FFT は fp32 で計算し、結果を入力の型に戻す（bf16 の自動混合精度でも動くように）"]}
def causal_long_conv(u, h):
    # 因果性のため、長さ 2T の FFT で循環の回り込みを避け、先頭 T 個だけを取る
    T = u.shape[1]
    n = 2 * T
    uf = torch.fft.rfft(u.float().transpose(1, 2), n=n)  # (B, d, n/2+1)
    hf = torch.fft.rfft(h.float().transpose(0, 1), n=n)  # (d, n/2+1)
    y = torch.fft.irfft(uf * hf.unsqueeze(0), n=n)[..., :T]  # (B, d, T)
    return y.transpose(1, 2).to(u.dtype)


# {"責務":{"HyenaOperator":"次数 2 の Hyena の演算子。入力を 3 つに射影し、短い畳み込みを通したあと、長い畳み込みとゲートの掛け算を二回行う"},
#  "フィールド":{"in_proj":"入力を（x1, x2, v）の 3 つに射影する層","short":"チャンネルごとの短い因果畳み込み（幅 3）","filters":"長い畳み込みのフィルタ（2 つ）","out_proj":"出力の射影"},
#  "補足":["位置の情報はフィルタの形が担う（位置の埋め込みを持たない）"]}
class HyenaOperator(nn.Module):
    # {"責務":{"__init__":"射影・短い畳み込み・フィルタ・出力の射影を作る"},"引数":{"d":"チャンネル数"}}
    def __init__(self, d):
        super().__init__()
        self.d = d
        self.in_proj = nn.Linear(d, 3 * d)
        self.short = nn.Conv1d(3 * d, 3 * d, kernel_size=3, groups=3 * d)  # 因果性は forward で左側だけ埋めて保つ
        self.filters = nn.ModuleList([HyenaFilter(d), HyenaFilter(d)])
        self.out_proj = nn.Linear(d, d)

    # {"責務":{"forward":"系列の各位置に、過去の全ての位置からの長い畳み込みを適用する（未来の位置は見ない）"},
    #  "処理":["入力を射影して（x1, x2, v）に分ける","短い因果畳み込みを通す","z = v を始めに、z = x1 * (h1 * z)、z = x2 * (h2 * z) を順に行う","出力を射影する"],
    #  "引数":{"u":"（B, T, d）の入力"},"戻り値":{"y":"（B, T, d）の出力"}}
    def forward(self, u):
        T = u.shape[1]
        z = self.in_proj(u).transpose(1, 2)  # (B, 3d, T)
        z = F.conv1d(F.pad(z, (2, 0)), self.short.weight, self.short.bias, groups=3 * self.d)  # 左だけ埋める（因果的）
        x1, x2, v = z.transpose(1, 2).chunk(3, dim=-1)  # 各 (B, T, d)
        z = causal_long_conv(v, self.filters[0](T, u.device)) * x1
        z = causal_long_conv(z, self.filters[1](T, u.device)) * x2
        return self.out_proj(z)


# {"責務":{"HyenaBlock":"Hyena の演算子と、位置ごとの MLP を残差つきで重ねた一層"},
#  "フィールド":{"norm1":"演算子の前の正規化","op":"Hyena の演算子","norm2":"MLP の前の正規化","mlp":"位置ごとの 2 層の MLP"}}
class HyenaBlock(nn.Module):
    # {"責務":{"__init__":"正規化・演算子・MLP を作る"},"引数":{"d":"チャンネル数"}}
    def __init__(self, d):
        super().__init__()
        self.norm1 = nn.LayerNorm(d)
        self.op = HyenaOperator(d)
        self.norm2 = nn.LayerNorm(d)
        self.mlp = nn.Sequential(nn.Linear(d, 4 * d), nn.GELU(), nn.Linear(4 * d, d))

    # {"責務":{"forward":"演算子と MLP を残差つきで通す"},"引数":{"h":"（B, T, d）"},"戻り値":{"h":"（B, T, d）"}}
    def forward(self, h):
        h = h + self.op(self.norm1(h))
        return h + self.mlp(self.norm2(h))


# {"責務":{"HyenaLM":"Hyena の層を重ねた言語モデル（Transformer 以外の、長い畳み込みによる系列モデル）"},
#  "フィールド":{"tok":"埋め込み","blocks":"Hyena の層の列","norm":"最後の正規化","head":"出力層"}}
class HyenaLM(nn.Module):
    # {"責務":{"__init__":"層を作る"},"引数":{"d":"埋め込みと隠れ層の次元","layers":"Hyena の層の数","vocab":"語彙の数"}}
    def __init__(self, d, layers, vocab=VOCAB):
        super().__init__()
        self.tok = nn.Embedding(vocab, d)
        self.blocks = nn.ModuleList(HyenaBlock(d) for _ in range(layers))
        self.norm = nn.LayerNorm(d)
        self.head = nn.Linear(d, vocab)

    # {"責務":{"forward":"語彙の列から、各位置の次の語彙の予測（ロジット）を出す"},"引数":{"x":"語彙の番号（batch, T）"},"戻り値":{"logits":"（batch, T, vocab）"}}
    def forward(self, x):
        h = self.tok(x)
        for blk in self.blocks:
            h = blk(h)
        return self.head(self.norm(h))
