#!/usr/bin/env python3
# RWKV-7 風の言語モデル（動的な状態更新を持つ RWKV）。時間混合は、鍵と値の外積で状態を書き、減衰と差し替え（デルタ則）で状態を更新する。純粋な torch のみで作る。
# {"責務":{"module":"RWKV-7 風の層（データ依存の減衰とデルタ則の状態更新）を重ねた言語モデルを作る。学習の登録は親が行う"},"処理":["時間混合は直前の語との混合（token shift）の後、受容・減衰・鍵・値・学習率・ゲートを作る","ヘッドごとの行列の状態を、減衰と「古い値の差し替え」と新しい値の書き込みで更新して読み出す","チャネル混合は二乗 ReLU の FFN にする","層は残差と層正規化で重ね、語彙の予測を出す"],"補足":["torch が無い環境では import の時点で ImportError になる（代わりの実装には切り替えない）","状態の更新は時間方向の Python のループで計算する（系列が長いほど遅い）","RWKV-7 の要点（データ依存の減衰、正規化した鍵によるデルタ則の状態更新）だけを取り、重み共有や v_first などの細部は省く"]}
import torch
import torch.nn as nn
import torch.nn.functional as F

VOCAB = 256  # trainer.VOCAB と同じ既定の語彙の大きさ（単独で読めるように重複して持つ）
LORA_DIM = 8  # データ依存のパラメータ（減衰・学習率・ゲート）の低ランク射影の幅
DECAY_SCALE = 0.606531  # exp(-e^{-1/2}) の係数。減衰を 0 と 1 の間に収めるための定数


# {"責務":{"token_shift":"系列の各位置で、直前の位置の値を取り出す（先頭は 0）"},"引数":{"x":"（B, T, d）の入力"},"戻り値":{"prev":"（B, T, d）。位置 t の値は位置 t-1 の x（t = 0 は 0）"},"副作用":"なし","エラー":"なし"}
def token_shift(x):
    # 先頭だけ 0 で埋め、末尾の一つを落とす（因果的：未来の値を読まない）
    return F.pad(x, (0, 0, 1, 0))[:, :-1]


# {"責務":{"RWKV7TimeMix":"データ依存の減衰とデルタ則の状態更新を持つ時間混合の層"},"フィールド":{"mix":"受容・減衰・鍵・値・学習率・ゲートの混合率（6 × d）","r_proj":"読み出しの射影","k_proj":"鍵の射影","v_proj":"値の射影","o_proj":"出力の射影","w0":"減衰の基準値（チャネルごと）","w1":"減衰の低ランク射影の入り口","w2":"減衰の低ランク射影の出口","a0":"学習率の基準値","a1":"学習率の低ランク射影の入り口","a2":"学習率の低ランク射影の出口","g1":"ゲートの低ランク射影の入り口","g2":"ゲートの低ランク射影の出口","k_k":"正規化する鍵の重み","k_a":"学習率で鍵を補正する重み","r_k":"ボーナス項の重み（ヘッドごと）","ln_x":"ヘッドごとの出力の正規化"}}
class RWKV7TimeMix(nn.Module):
    # {"責務":{"__init__":"射影・混合率・低ランクの射影・初期値を作る"},"引数":{"d":"チャネルの次元","n_head":"ヘッドの数（d を割り切る）"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"n_head が 1 より小さい時、または d が n_head で割り切れない時"}}
    def __init__(self, d, n_head):
        super().__init__()
        if n_head < 1 or d % n_head != 0:
            raise ValueError("d は n_head で割り切れる値にしてください")
        self.d = d
        self.n_head = n_head
        self.dh = d // n_head
        # 受容・減衰・鍵・値・学習率・ゲートの順に混合率を持つ（0.5 で前の語と半々）
        self.mix = nn.Parameter(torch.full((6, d), 0.5))
        self.r_proj = nn.Linear(d, d, bias=False)
        self.k_proj = nn.Linear(d, d, bias=False)
        self.v_proj = nn.Linear(d, d, bias=False)
        self.o_proj = nn.Linear(d, d, bias=False)
        # 減衰は初期値を散らし、短い記憶と長い記憶を両方持てるようにする
        self.w0 = nn.Parameter(torch.linspace(-6.0, -1.0, d))
        self.w1 = nn.Linear(d, LORA_DIM, bias=False)
        self.w2 = nn.Linear(LORA_DIM, d, bias=False)
        nn.init.zeros_(self.w2.weight)
        # 学習率（鍵の差し替えの強さ）は 0 と 1 の間。初期値は中くらい
        self.a0 = nn.Parameter(torch.zeros(d))
        self.a1 = nn.Linear(d, LORA_DIM, bias=False)
        self.a2 = nn.Linear(LORA_DIM, d, bias=False)
        nn.init.zeros_(self.a2.weight)
        self.g1 = nn.Linear(d, LORA_DIM, bias=False)
        self.g2 = nn.Linear(LORA_DIM, d, bias=False)
        nn.init.zeros_(self.g2.weight)
        self.k_k = nn.Parameter(torch.ones(d))
        self.k_a = nn.Parameter(torch.ones(d))
        self.r_k = nn.Parameter(torch.zeros(n_head, self.dh))
        self.ln_x = nn.LayerNorm(self.dh)

    # {"責務":{"forward":"系列の各位置で、過去の位置だけから作った状態を読み出す（デルタ則の再帰形）"},"処理":["直前の語と混ぜて各入力を作り、ヘッドごとに分ける","減衰・学習率・正規化した鍵を作る","ヘッドごとの行列の状態を、減衰と差し替え（古い値の消去と新しい値の書き込み）で更新する","状態と受容の積を正規化し、ボーナス項とゲートを掛けて出力にする"],"引数":{"x":"（B, T, d）の入力"},"戻り値":{"y":"（B, T, d）の出力"},"副作用":"なし","エラー":"なし"}
    def forward(self, x):
        B, T, _ = x.shape
        H, dh = self.n_head, self.dh
        xp = token_shift(x)
        mr, mw, mk, mv, ma, mg = self.mix.unbind(0)
        xr = x * mr + xp * (1 - mr)
        xw = x * mw + xp * (1 - mw)
        xk = x * mk + xp * (1 - mk)
        xv = x * mv + xp * (1 - mv)
        xa = x * ma + xp * (1 - ma)
        xg = x * mg + xp * (1 - mg)
        r = self.r_proj(xr).view(B, T, H, dh)
        # 減衰は 0 と 1 の間。データに依って変わる
        decay = torch.exp(-DECAY_SCALE * torch.sigmoid(self.w0 + self.w2(torch.tanh(self.w1(xw)))))
        decay = decay.view(B, T, H, dh)
        # 学習率は 0 と 1 の間。鍵の差し替えの強さを決める
        a = torch.sigmoid(self.a0 + self.a2(self.a1(xa))).view(B, T, H, dh)
        gate = torch.sigmoid(self.g2(torch.sigmoid(self.g1(xg))))  # (B, T, d)
        k = self.k_proj(xk)
        v = self.v_proj(xv).view(B, T, H, dh)
        # 正規化した鍵（kk）で差し替えの方向を決め、鍵は学習率で補正する
        kk = F.normalize((k * self.k_k).view(B, T, H, dh), dim=-1)
        k = (k * (1 + (a.reshape(B, T, self.d) - 1) * self.k_a)).view(B, T, H, dh)
        # 状態 S は（値の次元, 鍵の次元）の行列。各ヘッドで独立に更新する
        S = x.new_zeros(B, H, dh, dh)
        outs = []
        for t in range(T):
            rt = r[:, t]  # (B, H, dh)
            kt = k[:, t]
            vt = v[:, t]
            kkt = kk[:, t]
            at = a[:, t]
            wt = decay[:, t]
            # 古い値の差し替え（kk 方向の読み出しを消す）と新しい値の書き込みを、減衰の後に行う
            removed = S @ kkt.unsqueeze(-1)  # (B, H, dh, 1)
            S = S * wt.unsqueeze(-2) - removed * (kkt * at).unsqueeze(-2) + vt.unsqueeze(-1) * kt.unsqueeze(-2)
            y = (S @ rt.unsqueeze(-1)).squeeze(-1)  # (B, H, dh)
            # ボーナス項：その語自身の受容・鍵・値の一致を足す
            bonus = (rt * kt * self.r_k).sum(dim=-1, keepdim=True) * vt
            outs.append(self.ln_x(y) + bonus)
        y = torch.stack(outs, dim=1).reshape(B, T, self.d)  # (B, T, d)
        return self.o_proj(y * gate)


# {"責務":{"RWKV7ChannelMix":"二乗 ReLU の FFN によるチャネル混合の層"},"フィールド":{"mu_k":"鍵の混合率","key":"4 倍への射影","value":"元の幅への射影"}}
class RWKV7ChannelMix(nn.Module):
    # {"責務":{"__init__":"射影と混合率を作る"},"引数":{"d":"チャネルの次元"},"戻り値":"なし","副作用":"なし","エラー":"なし"}
    def __init__(self, d):
        super().__init__()
        self.mu_k = nn.Parameter(torch.full((d,), 0.5))
        self.key = nn.Linear(d, 4 * d, bias=False)
        self.value = nn.Linear(4 * d, d, bias=False)

    # {"責務":{"forward":"直前の語と混ぜた入力から、二乗 ReLU の出力を作る"},"処理":["直前の語と混ぜて鍵の入力を作る","鍵に ReLU を掛けて二乗し、値の射影に通す"],"引数":{"x":"（B, T, d）の入力"},"戻り値":{"y":"（B, T, d）の出力"},"副作用":"なし","エラー":"なし"}
    def forward(self, x):
        xp = token_shift(x)
        xk = x * self.mu_k + xp * (1 - self.mu_k)
        return self.value(torch.square(F.relu(self.key(xk))))


# {"責務":{"RWKV7Block":"時間混合とチャネル混合を、残差と層正規化つきで重ねた一層"},"フィールド":{"ln1":"時間混合の前の正規化","time":"時間混合","ln2":"チャネル混合の前の正規化","chan":"チャネル混合"}}
class RWKV7Block(nn.Module):
    # {"責務":{"__init__":"正規化と二つの混合の層を作る"},"引数":{"d":"チャネルの次元","n_head":"ヘッドの数"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"d が n_head で割り切れない時"}}
    def __init__(self, d, n_head):
        super().__init__()
        self.ln1 = nn.LayerNorm(d)
        self.time = RWKV7TimeMix(d, n_head)
        self.ln2 = nn.LayerNorm(d)
        self.chan = RWKV7ChannelMix(d)

    # {"責務":{"forward":"時間混合とチャネル混合を残差つきで通す"},"引数":{"h":"（B, T, d）"},"戻り値":{"h":"（B, T, d）"},"副作用":"なし","エラー":"なし"}
    def forward(self, h):
        h = h + self.time(self.ln1(h))
        return h + self.chan(self.ln2(h))


# {"責務":{"RWKV7LM":"RWKV-7 風の層を重ねた言語モデル（データ依存の状態更新を持つ系列モデル）"},"フィールド":{"tok":"埋め込み","blocks":"RWKV-7 の層の列","norm":"最後の正規化","head":"出力層"}}
class RWKV7LM(nn.Module):
    # {"責務":{"__init__":"層を作る"},"引数":{"d":"埋め込みと隠れ層の次元","layers":"層の数","n_head":"ヘッドの数","vocab":"語彙の数"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"layers が 1 より小さい時、または d が n_head で割り切れない時"}}
    def __init__(self, d, layers, n_head, vocab=VOCAB):
        super().__init__()
        if layers < 1:
            raise ValueError("layers は 1 以上で指定してください")
        self.tok = nn.Embedding(vocab, d)
        self.blocks = nn.ModuleList(RWKV7Block(d, n_head) for _ in range(layers))
        self.norm = nn.LayerNorm(d)
        self.head = nn.Linear(d, vocab)

    # {"責務":{"forward":"語彙の番号の列から、各位置の次の語彙の予測（ロジット）を出す"},"処理":["埋め込みを作る","各層の時間混合とチャネル混合を通す","正規化と語彙の線形層を通す"],"引数":{"x":"語彙の番号（batch, T）"},"戻り値":{"logits":"（batch, T, vocab）"},"副作用":"なし","エラー":"なし"}
    def forward(self, x):
        h = self.tok(x)
        for blk in self.blocks:
            h = blk(h)
        return self.head(self.norm(h))

    # {"責務":{"generate":"与えた語彙の番号の列の後ろに、貪欲法（最も確率の高い語）で新しい語を n_new 個足す"},"処理":["系列の末尾の位置の予測を取る","最も大きいロジットの語を末尾に足す","n_new 回くり返す"],"引数":{"ids":"語彙の番号（batch, T）の初めの列","n_new":"足す語の数（0 以上）"},"戻り値":{"seq":"（batch, T + n_new）の語彙の番号"},"副作用":"なし（推論のため勾配は取らない）","エラー":{"ValueError":"n_new が負の時"}}
    def generate(self, ids, n_new):
        if n_new < 0:
            raise ValueError("n_new は 0 以上で指定してください")
        seq = ids
        with torch.no_grad():
            for _ in range(n_new):
                nxt = self.forward(seq)[:, -1].argmax(dim=-1, keepdim=True)
                seq = torch.cat([seq, nxt], dim=1)
        return seq
