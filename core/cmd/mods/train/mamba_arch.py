#!/usr/bin/env python3
# Mamba（選択的状態空間モデル）風の言語モデル。時間方向の状態を入力に依存する減衰（Δ）・入力行列（B）・出力行列（C）で更新する。専用の CUDA カーネルは使わず、純粋な torch の Python ループで計算する。
# {"責務":{"module":"選択的状態空間（S6）の層を重ねた言語モデルを作る。学習・保存・生成は呼び出し側（trainer など）の既存の経路を使う"},"処理":["各ブロックは層正規化の後、入力を二つに分けて片方を因果的な深さ方向の畳み込みと SiLU に通す","入力から Δ・B・C を作り、状態 h を h = exp(Δ A) h + Δ B x で更新して y = C h + D x を出す","もう片方のゲート（SiLU）を掛けて射影し、残差で足す"],"補足":["torch が無い環境では import の時点で ImportError になる（代わりの実装には切り替えない）","状態の更新は時間方向の Python のループで計算する（系列が長いほど遅い。並列スキャンは使わない）","n_head は他の arch と呼び出しの形を揃えるための引数で、Mamba では計算に使わない"]}
import torch
import torch.nn as nn
import torch.nn.functional as F

VOCAB = 256  # trainer.VOCAB と同じ既定の語彙の大きさ（単独で読めるように重複して持つ）


# {"責務":{"causal_conv_crop":"深さ方向の畳み込みの出力を、各位置が過去だけを読むように先頭の長さに切り詰める"},"引数":{"y":"（B, C, T + k - 1）の畳み込みの出力","T":"系列の長さ"},"戻り値":{"out":"（B, C, T）。位置 t は入力の位置 t 以前だけから作られる"},"副作用":"なし","エラー":"なし"}
def causal_conv_crop(y, T):
    # 畳み込みは左に k - 1 の詰め物をして右に伸びるため、先頭 T 個だけ使う（未来の値を読まない）
    return y[:, :, :T]


# {"責務":{"MambaBlock":"選択的状態空間の一層。層正規化・入力の射影・因果畳み込み・選択的な状態更新・ゲートと残差を含む"},"フィールド":{"norm":"層正規化","in_proj":"入力を（本流, ゲート）の二つに分ける射影","conv":"因果的な深さ方向の畳み込み","x_proj":"本流から（Δ の元, B, C）を作る射影","dt_proj":"Δ の元を Δ（正の値）に写す射影","A_log":"状態の減衰の元の値（A = -exp(A_log) が負になるように使う）","D":"入力を直接出力へ通す係数","out_proj":"出力を元の幅へ戻す射影"}}
class MambaBlock(nn.Module):
    # {"責務":{"__init__":"射影・畳み込み・状態の係数を作る"},"引数":{"d":"チャネルの次元","d_state":"状態の次元 N","d_conv":"畳み込みの幅","expand":"内部の幅の倍率"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"d・d_state・d_conv・expand のいずれかが 1 より小さい時"}}
    def __init__(self, d, d_state=16, d_conv=4, expand=2):
        super().__init__()
        if d < 1 or d_state < 1 or d_conv < 1 or expand < 1:
            raise ValueError("d・d_state・d_conv・expand は 1 以上で指定してください")
        self.d = d
        self.d_state = d_state
        self.d_inner = expand * d
        self.dt_rank = max(1, d // 16)
        self.norm = nn.LayerNorm(d)
        self.in_proj = nn.Linear(d, 2 * self.d_inner, bias=False)
        # 深さ方向の畳み込み（チャネルごとに独立）。左に詰めて因果的にする
        self.conv = nn.Conv1d(self.d_inner, self.d_inner, kernel_size=d_conv, groups=self.d_inner, padding=d_conv - 1)
        self.x_proj = nn.Linear(self.d_inner, self.dt_rank + 2 * d_state, bias=False)
        self.dt_proj = nn.Linear(self.dt_rank, self.d_inner, bias=True)
        # Δ の初期値は 0.001 から 0.1 の対数で散らす（softplus の逆関数で偏りを作る）
        dt0 = torch.exp(torch.linspace(-6.907755, -2.302585, self.d_inner))
        with torch.no_grad():
            self.dt_proj.bias.copy_(dt0 + torch.log(-torch.expm1(-dt0)))
        # 状態の減衰は 1 から N の対数で初期化する（A = -exp(A_log)）
        A = torch.arange(1, d_state + 1, dtype=torch.float32).repeat(self.d_inner, 1)
        self.A_log = nn.Parameter(torch.log(A))
        self.D = nn.Parameter(torch.ones(self.d_inner))
        self.out_proj = nn.Linear(self.d_inner, d, bias=False)

    # {"責務":{"forward":"系列の各位置で、過去だけから作った状態を入力に応じて更新し、残差つきの出力を返す"},"処理":["層正規化の後、本流とゲートに分ける","本流を因果畳み込みと SiLU に通し、Δ・B・C を作る","各位置で状態を減衰つきで更新し、C との内積と D x を出力にする","ゲートの SiLU を掛けて射影し、残差で足す"],"引数":{"h":"（B, T, d）の入力"},"戻り値":{"h":"（B, T, d）の出力"},"副作用":"なし","エラー":"なし"}
    def forward(self, h):
        B, T, _ = h.shape
        u = self.norm(h)
        x, z = self.in_proj(u).chunk(2, dim=-1)  # 各 (B, T, d_inner)
        x = causal_conv_crop(self.conv(x.transpose(1, 2)), T).transpose(1, 2)
        x = F.silu(x)
        dt_in, Bm, Cm = torch.split(self.x_proj(x), [self.dt_rank, self.d_state, self.d_state], dim=-1)
        dt = F.softplus(self.dt_proj(dt_in))  # (B, T, d_inner)、正の値
        A = -torch.exp(self.A_log)  # (d_inner, N)、負の値（減衰する）
        # 状態 h_s は (batch, d_inner, N)。位置ごとに Δ・B・C で更新して読み出す
        state = x.new_zeros(B, self.d_inner, self.d_state)
        outs = []
        for t in range(T):
            dt_t = dt[:, t].unsqueeze(-1)  # (B, d_inner, 1)
            dA = torch.exp(dt_t * A)  # (B, d_inner, N)
            dBx = dt_t * Bm[:, t].unsqueeze(1) * x[:, t].unsqueeze(-1)  # (B, d_inner, N)
            state = dA * state + dBx
            y_t = (state * Cm[:, t].unsqueeze(1)).sum(-1) + self.D * x[:, t]  # (B, d_inner)
            outs.append(y_t)
        y = torch.stack(outs, dim=1) * F.silu(z)  # (B, T, d_inner)
        return h + self.out_proj(y)


# {"責務":{"MambaLM":"選択的状態空間の層を重ねた言語モデル（Transformer を使わない系列モデル）"},"フィールド":{"tok":"埋め込み","blocks":"Mamba の層の列","norm":"最後の正規化","head":"出力層"}}
class MambaLM(nn.Module):
    # {"責務":{"__init__":"層を作る"},"引数":{"d":"埋め込みと隠れ層の次元","layers":"層の数","n_head":"他の arch と呼び出しの形を揃えるための引数（Mamba では使わず、1 以上であることだけを確かめる）","vocab":"語彙の数"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"layers または n_head が 1 より小さい時"}}
    def __init__(self, d, layers, n_head=1, vocab=VOCAB):
        super().__init__()
        if layers < 1:
            raise ValueError("layers は 1 以上で指定してください")
        if n_head < 1:
            raise ValueError("n_head は 1 以上で指定してください")
        self.tok = nn.Embedding(vocab, d)
        self.blocks = nn.ModuleList(MambaBlock(d) for _ in range(layers))
        self.norm = nn.LayerNorm(d)
        self.head = nn.Linear(d, vocab)

    # {"責務":{"forward":"語彙の番号の列から、各位置の次の語彙の予測（ロジット）を出す"},"処理":["埋め込みを作る","各層の選択的状態更新を通す","正規化と語彙の線形層を通す"],"引数":{"x":"語彙の番号（batch, T）"},"戻り値":{"logits":"（batch, T, vocab）"},"副作用":"なし","エラー":"なし"}
    def forward(self, x):
        h = self.tok(x)
        for blk in self.blocks:
            h = blk(h)
        return self.head(self.norm(h))
