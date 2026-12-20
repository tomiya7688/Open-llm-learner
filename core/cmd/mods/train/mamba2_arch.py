#!/usr/bin/env python3
# Mamba-2 風の言語モデル（arch "mamba2"）。構造化状態空間の双対形として、減衰つきの状態更新を因果マスク付きの行列積で並列に計算する。
# {"責務":{"module":"Mamba-2 風の層（入力依存の減衰と因果的な畳み込み）を重ねた言語モデルを作る。学習・保存・生成は呼び出し側の既存の経路を使う"},"処理":["入力から z・x・B・C・dt を一つの射影で作り、x・B・C に因果的な深さ方向の畳み込みをかける","ヘッドごとのスカラーの減衰 a = exp(-dt * exp(A_log)) の累積積から、位置 t と s の間の減衰行列を作る","B と C の内積に減衰行列と dt を掛けて、因果マスク付きの行列積で出力を作る（双対形）","ゲート（SiLU の z）と RMS 正規化を掛けて、出力の射影に通す"],"補足":["torch が無い環境では import の時点で ImportError になる（代わりの実装には切り替えない）","双対形は位置の二乗のメモリを使う（文脈が長いほど重い。再帰形の逐次計算には切り替えない）"]}
import torch
import torch.nn as nn
import torch.nn.functional as F

VOCAB = 256  # trainer.VOCAB と同じ既定の語彙の大きさ（単独で読めるように重複して持つ）


# {"責務":{"causal_conv":"深さ方向（チャネルごと）の因果的な畳み込みを行い、SiLU をかける（各位置は過去の数語だけを見る）"},"引数":{"x":"（B, T, C）の入力","weight":"（C, 1, K）の畳み込みの重み","bias":"（C）のバイアス"},"戻り値":{"y":"（B, T, C）の出力"},"副作用":"なし","エラー":"なし"}
def causal_conv(x, weight, bias):
    # 先頭だけ 0 で埋めて、未来の値を読まないようにする
    k = weight.shape[-1]
    xt = F.pad(x.transpose(1, 2), (k - 1, 0))  # (B, C, T + K - 1)
    y = F.conv1d(xt, weight, bias, groups=x.shape[-1])  # (B, C, T)
    return F.silu(y.transpose(1, 2))


# {"責務":{"Mamba2Mixer":"減衰つきの状態空間（双対形）による系列の混合の層"},"フィールド":{"in_proj":"z・(x, B, C)・dt を作る射影","conv_w":"(x, B, C) の因果的な畳み込みの重み","conv_b":"畳み込みのバイアス","dt_bias":"dt の下駄（softplus の前）","A_log":"ヘッドごとの減衰の強さの対数","D":"ヘッドごとのskip の係数","norm":"ゲート後の RMS 正規化の重み","out_proj":"出力の射影"}}
class Mamba2Mixer(nn.Module):
    # {"責務":{"__init__":"射影・畳み込み・減衰のパラメータを作る"},"引数":{"d":"チャネルの次元","n_head":"ヘッドの数（2 * d を割り切る）","d_state":"状態の次元（B と C の幅）","d_conv":"因果的な畳み込みの幅"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"2 * d が n_head で割り切れない時、または n_head が 1 より小さい時"}}
    def __init__(self, d, n_head, d_state=16, d_conv=4):
        super().__init__()
        d_inner = 2 * d
        if n_head < 1 or d_inner % n_head != 0:
            raise ValueError("2 * d は n_head で割り切れる値にしてください")
        self.d = d
        self.d_inner = d_inner
        self.n_head = n_head
        self.dh = d_inner // n_head
        self.d_state = d_state
        conv_ch = d_inner + 2 * d_state
        self.conv_ch = conv_ch
        self.in_proj = nn.Linear(d, d_inner + conv_ch + n_head, bias=False)
        self.conv_w = nn.Parameter(torch.randn(conv_ch, 1, d_conv) / d_conv ** 0.5)
        self.conv_b = nn.Parameter(torch.zeros(conv_ch))
        # dt の初期値は 0.001 から 0.1 に散らし、softplus の逆関数で下駄を作る
        dt0 = torch.linspace(0.001, 0.1, n_head)
        self.dt_bias = nn.Parameter(torch.log(torch.expm1(dt0)))
        # 減衰の強さは 1 から 16 に散らして、短い記憶と長い記憶を両方持てるようにする
        self.A_log = nn.Parameter(torch.log(torch.linspace(1.0, 16.0, n_head)))
        self.D = nn.Parameter(torch.ones(n_head))
        self.norm = nn.Parameter(torch.ones(d_inner))
        self.out_proj = nn.Linear(d_inner, d, bias=False)

    # {"責務":{"forward":"系列の各位置で、過去の位置だけから作った状態の出力を、双対形の行列積で並列に求める"},"処理":["射影から z・(x, B, C)・dt を分け、(x, B, C) に因果的な畳み込みをかける","dt から log 減衰を作り、位置ごとの累積和を取る","位置 t と s の減衰 exp(cum_t - cum_s) を、s <= t の下三角だけで作る","B と C の内積に減衰と dt を掛け、x との積で出力を作る（D の skip を足す）","SiLU(z) のゲートと RMS 正規化を掛けて出力の射影に通す"],"引数":{"u":"（B, T, d）の入力"},"戻り値":{"y":"（B, T, d）の出力"},"副作用":"なし","エラー":"なし"}
    def forward(self, u):
        B, T, _ = u.shape
        H, dh = self.n_head, self.dh
        zxbcdt = self.in_proj(u)
        z, xbc, dt_raw = torch.split(zxbcdt, [self.d_inner, self.conv_ch, H], dim=-1)
        xbc = causal_conv(xbc, self.conv_w, self.conv_b)
        x, Bm, Cm = torch.split(xbc, [self.d_inner, self.d_state, self.d_state], dim=-1)
        x = x.reshape(B, T, H, dh)
        dt = F.softplus(dt_raw + self.dt_bias)  # (B, T, H)、正の値
        log_a = -dt * torch.exp(self.A_log)  # (B, T, H)、0 以下（減衰）
        cum = torch.cumsum(log_a, dim=1)  # (B, T, H)
        # seg[b, t, s, h] = cum_t - cum_s。s > t は未来なので、exp の前にマスクする
        seg = cum.unsqueeze(2) - cum.unsqueeze(1)
        causal = torch.tril(torch.ones(T, T, dtype=torch.bool, device=u.device))
        L = torch.exp(seg.masked_fill(~causal.view(1, T, T, 1), float("-inf")))
        G = torch.einsum("btn,bsn->bts", Cm, Bm)  # (B, T, T)、ヘッドで共有する B と C の内積
        M = G.unsqueeze(-1) * L * dt.unsqueeze(1)  # dt は入力の位置 s の値
        y = torch.einsum("btsh,bshp->bthp", M, x) + self.D.view(1, 1, H, 1) * x
        y = y.reshape(B, T, self.d_inner) * F.silu(z)
        # ゲート後の RMS 正規化（分母が 0 にならないように小さい値を足す）
        y = y * torch.rsqrt(y.pow(2).mean(-1, keepdim=True) + 1e-5) * self.norm
        return self.out_proj(y)


# {"責務":{"Mamba2Block":"減衰つきの状態空間の混合を、残差と層正規化つきで重ねた一層"},"フィールド":{"ln":"混合の前の正規化","mixer":"Mamba-2 の混合"}}
class Mamba2Block(nn.Module):
    # {"責務":{"__init__":"正規化と混合の層を作る"},"引数":{"d":"チャネルの次元","n_head":"ヘッドの数"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"2 * d が n_head で割り切れない時"}}
    def __init__(self, d, n_head):
        super().__init__()
        self.ln = nn.LayerNorm(d)
        self.mixer = Mamba2Mixer(d, n_head)

    # {"責務":{"forward":"混合を残差つきで通す"},"引数":{"h":"（B, T, d）"},"戻り値":{"h":"（B, T, d）"},"副作用":"なし","エラー":"なし"}
    def forward(self, h):
        return h + self.mixer(self.ln(h))


# {"責務":{"Mamba2LM":"Mamba-2 風の層を重ねた言語モデル（構造化状態空間の双対形。Transformer 以外の系列モデル）"},"フィールド":{"tok":"埋め込み","blocks":"Mamba-2 の層の列","norm":"最後の正規化","head":"出力層"}}
class Mamba2LM(nn.Module):
    # {"責務":{"__init__":"層を作る"},"引数":{"d":"埋め込みと隠れ層の次元","layers":"層の数","n_head":"ヘッドの数","vocab":"語彙の数"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"layers が 1 より小さい時、または 2 * d が n_head で割り切れない時"}}
    def __init__(self, d, layers, n_head, vocab=VOCAB):
        super().__init__()
        if layers < 1:
            raise ValueError("layers は 1 以上で指定してください")
        self.tok = nn.Embedding(vocab, d)
        self.blocks = nn.ModuleList(Mamba2Block(d, n_head) for _ in range(layers))
        self.norm = nn.LayerNorm(d)
        self.head = nn.Linear(d, vocab)

    # {"責務":{"forward":"語彙の番号の列から、各位置の次の語彙の予測（ロジット）を出す"},"処理":["埋め込みを作る","各層の混合を残差つきで通す","正規化と語彙の線形層を通す"],"引数":{"x":"語彙の番号（batch, T）"},"戻り値":{"logits":"（batch, T, vocab）"},"副作用":"なし","エラー":"なし"}
    def forward(self, x):
        h = self.tok(x)
        for blk in self.blocks:
            h = blk(h)
        return self.head(self.norm(h))
