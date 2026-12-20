#!/usr/bin/env python3
# RWKV 風の言語モデル（arch "rwkv"。AR03）。時間混合は線形 Attention を減衰つきの再帰状態として持ち、チャネル混合は二乗 ReLU の FFN にする。
# {"責務":{"module":"RWKV 風の層（時間混合と線形の状態更新）を重ねた言語モデルを作る。学習・保存・生成は trainer の既存の経路を使う"},"処理":["時間混合は直前の語との混合（token shift）の後、ヘッドごとの行列の状態を減衰つきで更新して読み出す","チャネル混合は二乗 ReLU の FFN と受容ゲートで作る","層は残差と層正規化で重ね、語彙の予測を出す"],"補足":["torch が無い環境では import の時点で ImportError になる（代わりの実装には切り替えない）","状態の更新は時間方向の Python のループで計算する（系列が長いほど遅い）"]}
import torch
import torch.nn as nn
import torch.nn.functional as F

VOCAB = 256  # trainer.VOCAB と同じ既定の語彙の大きさ（単独で読めるように重複して持つ）


# {"責務":{"token_shift":"系列の各位置で、直前の位置の値を取り出す（先頭は 0）"},"引数":{"x":"（B, T, d）の入力"},"戻り値":{"prev":"（B, T, d）。位置 t の値は位置 t-1 の x（t = 0 は 0）"},"副作用":"なし","エラー":"なし"}
def token_shift(x):
    # 先頭だけ 0 で埋め、末尾の一つを落とす（因果的：未来の値を読まない）
    return F.pad(x, (0, 0, 1, 0))[:, :-1]


# {"責務":{"RWKVTimeMix":"線形 Attention を減衰つきの再帰状態として持つ時間混合の層"},"フィールド":{"r_proj":"読み出しの射影（正の特徴にして使う）","k_proj":"鍵の射影","v_proj":"値の射影","o_proj":"出力の射影","mu_r":"受容の混合率","mu_k":"鍵の混合率","mu_v":"値の混合率","w_raw":"ヘッドごとの減衰の元の値（sigmoid で 0 と 1 の間にする）"}}
class RWKVTimeMix(nn.Module):
    # {"責務":{"__init__":"射影・混合率・減衰を作る"},"引数":{"d":"チャネルの次元","n_head":"ヘッドの数（d を割り切る）"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"d が n_head で割り切れない時"}}
    def __init__(self, d, n_head):
        super().__init__()
        if n_head < 1 or d % n_head != 0:
            raise ValueError("d は n_head で割り切れる値にしてください")
        self.d = d
        self.n_head = n_head
        self.dh = d // n_head
        self.mu_r = nn.Parameter(torch.full((d,), 0.5))
        self.mu_k = nn.Parameter(torch.full((d,), 0.5))
        self.mu_v = nn.Parameter(torch.full((d,), 0.5))
        self.r_proj = nn.Linear(d, d, bias=False)
        self.k_proj = nn.Linear(d, d, bias=False)
        self.v_proj = nn.Linear(d, d, bias=False)
        self.o_proj = nn.Linear(d, d, bias=False)
        # 減衰は 0.5 から 0.99 の範囲に散らして初期化する（短い記憶と長い記憶を両方持てるように）
        decay0 = torch.linspace(0.5, 0.99, self.dh).repeat(n_head, 1)  # (H, dh)
        self.w_raw = nn.Parameter(torch.logit(decay0))

    # {"責務":{"forward":"系列の各位置で、過去の位置だけから作った状態を読み出す（線形 Attention の再帰形）"},"処理":["直前の語と混ぜて受容・鍵・値の入力を作り、正の特徴にする","ヘッドごとの行列の状態を、減衰したうえで鍵と値の外積で更新する","状態と受容の内積を分母で割って出力にする"],"引数":{"x":"（B, T, d）の入力"},"戻り値":{"y":"（B, T, d）の出力"},"副作用":"なし","エラー":"なし"}
    def forward(self, x):
        B, T, _ = x.shape
        xp = token_shift(x)
        xr = x * self.mu_r + xp * (1 - self.mu_r)
        xk = x * self.mu_k + xp * (1 - self.mu_k)
        xv = x * self.mu_v + xp * (1 - self.mu_v)
        # 正の特徴（elu + 1）にして、分母が負にならないようにする
        r = F.elu(self.r_proj(xr)) + 1.0
        k = F.elu(self.k_proj(xk)) + 1.0
        v = self.v_proj(xv)
        r = r.view(B, T, self.n_head, self.dh)
        k = k.view(B, T, self.n_head, self.dh)
        v = v.view(B, T, self.n_head, self.dh)
        decay = torch.sigmoid(self.w_raw)  # (H, dh)、0 と 1 の間
        # 状態 S は（鍵の次元, 値の次元）の行列、z は鍵の総和（分母）
        S = x.new_zeros(B, self.n_head, self.dh, self.dh)
        z = x.new_zeros(B, self.n_head, self.dh)
        outs = []
        for t in range(T):
            kt = k[:, t]  # (B, H, dh)
            vt = v[:, t]
            rt = r[:, t]
            # 鍵の次元ごとに減衰してから、鍵と値の外積を足す
            S = decay.unsqueeze(-1) * S + kt.unsqueeze(-1) * vt.unsqueeze(-2)
            z = decay * z + kt
            num = torch.einsum("bhd,bhde->bhe", rt, S)  # (B, H, dh)
            den = (rt * z).sum(dim=-1, keepdim=True) + 1e-6
            outs.append(num / den)
        y = torch.stack(outs, dim=1).reshape(B, T, self.d)  # (B, T, d)
        return self.o_proj(y)


# {"責務":{"RWKVChannelMix":"二乗 ReLU の FFN と受容ゲートによるチャネル混合の層"},"フィールド":{"key":"4 倍への射影","recept":"受容ゲートの射影","value":"元の幅への射影","mu_k":"鍵の混合率","mu_r":"受容の混合率"}}
class RWKVChannelMix(nn.Module):
    # {"責務":{"__init__":"射影と混合率を作る"},"引数":{"d":"チャネルの次元"},"戻り値":"なし","副作用":"なし","エラー":"なし"}
    def __init__(self, d):
        super().__init__()
        self.mu_k = nn.Parameter(torch.full((d,), 0.5))
        self.mu_r = nn.Parameter(torch.full((d,), 0.5))
        self.key = nn.Linear(d, 4 * d, bias=False)
        self.recept = nn.Linear(d, d, bias=False)
        self.value = nn.Linear(4 * d, d, bias=False)

    # {"責務":{"forward":"直前の語と混ぜた入力から、受容ゲート付きの二乗 ReLU の出力を作る"},"処理":["直前の語と混ぜて鍵と受容の入力を作る","鍵に ReLU を掛けて二乗し、値の射影に通す","受容ゲートの sigmoid を掛ける"],"引数":{"x":"（B, T, d）の入力"},"戻り値":{"y":"（B, T, d）の出力"},"副作用":"なし","エラー":"なし"}
    def forward(self, x):
        xp = token_shift(x)
        xk = x * self.mu_k + xp * (1 - self.mu_k)
        xr = x * self.mu_r + xp * (1 - self.mu_r)
        k = torch.square(F.relu(self.key(xk)))
        return torch.sigmoid(self.recept(xr)) * self.value(k)


# {"責務":{"RWKVBlock":"時間混合とチャネル混合を、残差と層正規化つきで重ねた一層"},"フィールド":{"ln1":"時間混合の前の正規化","time":"時間混合","ln2":"チャネル混合の前の正規化","chan":"チャネル混合"}}
class RWKVBlock(nn.Module):
    # {"責務":{"__init__":"正規化と二つの混合の層を作る"},"引数":{"d":"チャネルの次元","n_head":"ヘッドの数"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"d が n_head で割り切れない時"}}
    def __init__(self, d, n_head):
        super().__init__()
        self.ln1 = nn.LayerNorm(d)
        self.time = RWKVTimeMix(d, n_head)
        self.ln2 = nn.LayerNorm(d)
        self.chan = RWKVChannelMix(d)

    # {"責務":{"forward":"時間混合とチャネル混合を残差つきで通す"},"引数":{"h":"（B, T, d）"},"戻り値":{"h":"（B, T, d）"},"副作用":"なし","エラー":"なし"}
    def forward(self, h):
        h = h + self.time(self.ln1(h))
        return h + self.chan(self.ln2(h))


# {"責務":{"RWKVLM":"RWKV 風の層を重ねた言語モデル（線形 Attention の再帰形。Transformer 以外の系列モデル）"},"フィールド":{"tok":"埋め込み","blocks":"RWKV の層の列","norm":"最後の正規化","head":"出力層"}}
class RWKVLM(nn.Module):
    # {"責務":{"__init__":"層を作る"},"引数":{"d":"埋め込みと隠れ層の次元","layers":"層の数","n_head":"ヘッドの数","vocab":"語彙の数"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"layers が 1 より小さい時、または d が n_head で割り切れない時"}}
    def __init__(self, d, layers, n_head, vocab=VOCAB):
        super().__init__()
        if layers < 1:
            raise ValueError("layers は 1 以上で指定してください")
        self.tok = nn.Embedding(vocab, d)
        self.blocks = nn.ModuleList(RWKVBlock(d, n_head) for _ in range(layers))
        self.norm = nn.LayerNorm(d)
        self.head = nn.Linear(d, vocab)

    # {"責務":{"forward":"語彙の番号の列から、各位置の次の語彙の予測（ロジット）を出す"},"処理":["埋め込みを作る","各層の時間混合とチャネル混合を通す","正規化と語彙の線形層を通す"],"引数":{"x":"語彙の番号（batch, T）"},"戻り値":{"logits":"（batch, T, vocab）"},"副作用":"なし","エラー":"なし"}
    def forward(self, x):
        h = self.tok(x)
        for blk in self.blocks:
            h = blk(h)
        return self.head(self.norm(h))
