#!/usr/bin/env python3
# TTT（Test-Time Training）風の言語モデル（arch "ttt"）。時間混合の状態を、系列を読みながら小さな線形モデル W で持ち、各語ごとに自己教師の再構成損失の勾配 1 歩で W を更新してから読み出す。チャネル混合は通常の二層の MLP にする。
# {"責務":{"module":"TTT 風の層（推論時に内部の小さなモデルを勾配で更新する時間混合）を重ねた言語モデルを作る。学習・保存は trainer の既存の経路を使い、このファイルは純粋な torch のみに依存する"},"処理":["時間混合は直前の語との混合（token shift）の後、鍵と値と問い（query）を作り、鍵を単位長にする","ヘッドごとの線形モデル W を、(鍵, 値) の再構成損失の勾配 1 歩で更新する（学習率は層ごとの学習可能な値）","更新後の W に問いを掛けて出力にする。各位置は過去と現在の語だけから作られる（因果的）"],"補足":["torch が無い環境では import の時点で ImportError になる（代わりの実装には切り替えない）","状態の更新は時間方向の Python のループで計算する（系列が長いほど遅い）","W は系列ごとに 0 から始める（系列をまたいで記憶を持たない）"]}
import torch
import torch.nn as nn
import torch.nn.functional as F

VOCAB = 256  # trainer.VOCAB と同じ既定の語彙の大きさ（単独で読めるように重複して持つ）
ETA_MAX = 0.5  # 内側の学習率の上限。単位長の鍵に対して 2η < 2 になり、更新が発散しないようにする


# {"責務":{"token_shift":"系列の各位置で、直前の位置の値を取り出す（先頭は 0）"},"引数":{"x":"（B, T, d）の入力"},"戻り値":{"prev":"（B, T, d）。位置 t の値は位置 t-1 の x（t = 0 は 0）"},"副作用":"なし","エラー":"なし"}
def token_shift(x):
    # 先頭だけ 0 で埋め、末尾の一つを落とす（因果的：未来の値を読まない）
    return F.pad(x, (0, 0, 1, 0))[:, :-1]


# {"責務":{"TTTTimeMix":"内側の線形モデル W を推論時に勾配で更新しながら読み出す時間混合の層"},"フィールド":{"q_proj":"問い（読み出し）の射影","k_proj":"鍵の射影（内側の入力）","v_proj":"値の射影（内側の再構成の目標）","o_proj":"出力の射影","mu_q":"問いの混合率","mu_k":"鍵の混合率","mu_v":"値の混合率","eta_raw":"ヘッドごとの内側の学習率の元の値（sigmoid と ETA_MAX で範囲を決める）"}}
class TTTTimeMix(nn.Module):
    # {"責務":{"__init__":"射影・混合率・内側の学習率を作る"},"引数":{"d":"チャネルの次元","n_head":"ヘッドの数（d を割り切る）"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"d が n_head で割り切れない時"}}
    def __init__(self, d, n_head):
        super().__init__()
        if n_head < 1 or d % n_head != 0:
            raise ValueError("d は n_head で割り切れる値にしてください")
        self.d = d
        self.n_head = n_head
        self.dh = d // n_head
        self.mu_q = nn.Parameter(torch.full((d,), 0.5))
        self.mu_k = nn.Parameter(torch.full((d,), 0.5))
        self.mu_v = nn.Parameter(torch.full((d,), 0.5))
        self.q_proj = nn.Linear(d, d, bias=False)
        self.k_proj = nn.Linear(d, d, bias=False)
        self.v_proj = nn.Linear(d, d, bias=False)
        self.o_proj = nn.Linear(d, d, bias=False)
        # 学習率は ETA_MAX の半分から始める（ヘッドごとに学習する）
        self.eta_raw = nn.Parameter(torch.full((n_head,), 0.0))

    # {"責務":{"forward":"系列の各位置で、内側の W を現在の語で一歩更新してから問いを掛けて出力する"},"処理":["直前の語と混ぜて問い・鍵・値の入力を作り、鍵を単位長にする","各位置で W の再構成誤差 W k - v を求め、外積の勾配で W を一歩更新する","更新後の W に問いを掛けて出力にし、出力の射影に通す"],"引数":{"x":"（B, T, d）の入力"},"戻り値":{"y":"（B, T, d）の出力"},"副作用":"なし","エラー":"なし"}
    def forward(self, x):
        B, T, _ = x.shape
        xp = token_shift(x)
        xq = x * self.mu_q + xp * (1 - self.mu_q)
        xk = x * self.mu_k + xp * (1 - self.mu_k)
        xv = x * self.mu_v + xp * (1 - self.mu_v)
        q = self.q_proj(xq).view(B, T, self.n_head, self.dh)
        # 鍵は単位長にして、内側の更新量が入力の大きさに左右されないようにする
        k = F.normalize(self.k_proj(xk).view(B, T, self.n_head, self.dh), dim=-1)
        v = self.v_proj(xv).view(B, T, self.n_head, self.dh)
        eta = ETA_MAX * torch.sigmoid(self.eta_raw).view(1, self.n_head, 1, 1)  # (1, H, 1, 1)
        # 内側のモデルは（出力の次元, 入力の次元）の行列 W。系列ごとに 0 から始める
        W = x.new_zeros(B, self.n_head, self.dh, self.dh)
        outs = []
        for t in range(T):
            kt = k[:, t]  # (B, H, dh)
            vt = v[:, t]
            qt = q[:, t]
            # 再構成誤差 W k - v の二乗損失の勾配は 2 (W k - v) k^T。その一歩を引く
            err = torch.einsum("bhij,bhj->bhi", W, kt) - vt  # (B, H, dh)
            W = W - 2.0 * eta * err.unsqueeze(-1) * kt.unsqueeze(-2)
            outs.append(torch.einsum("bhij,bhj->bhi", W, qt))  # (B, H, dh)
        y = torch.stack(outs, dim=1).reshape(B, T, self.d)  # (B, T, d)
        return self.o_proj(y)


# {"責務":{"TTTChannelMix":"通常の二層の MLP によるチャネル混合の層"},"フィールド":{"fc1":"4 倍への射影","fc2":"元の幅への射影"}}
class TTTChannelMix(nn.Module):
    # {"責務":{"__init__":"二層の射影を作る"},"引数":{"d":"チャネルの次元"},"戻り値":"なし","副作用":"なし","エラー":"なし"}
    def __init__(self, d):
        super().__init__()
        self.fc1 = nn.Linear(d, 4 * d)
        self.fc2 = nn.Linear(4 * d, d)

    # {"責務":{"forward":"二層の MLP（GELU）で各位置を変換する"},"引数":{"x":"（B, T, d）の入力"},"戻り値":{"y":"（B, T, d）の出力"},"副作用":"なし","エラー":"なし"}
    def forward(self, x):
        return self.fc2(F.gelu(self.fc1(x)))


# {"責務":{"TTTBlock":"時間混合とチャネル混合を、残差と層正規化つきで重ねた一層"},"フィールド":{"ln1":"時間混合の前の正規化","time":"時間混合","ln2":"チャネル混合の前の正規化","chan":"チャネル混合"}}
class TTTBlock(nn.Module):
    # {"責務":{"__init__":"正規化と二つの混合の層を作る"},"引数":{"d":"チャネルの次元","n_head":"ヘッドの数"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"d が n_head で割り切れない時"}}
    def __init__(self, d, n_head):
        super().__init__()
        self.ln1 = nn.LayerNorm(d)
        self.time = TTTTimeMix(d, n_head)
        self.ln2 = nn.LayerNorm(d)
        self.chan = TTTChannelMix(d)

    # {"責務":{"forward":"時間混合とチャネル混合を残差つきで通す"},"引数":{"h":"（B, T, d）"},"戻り値":{"h":"（B, T, d）"},"副作用":"なし","エラー":"なし"}
    def forward(self, h):
        h = h + self.time(self.ln1(h))
        return h + self.chan(self.ln2(h))


# {"責務":{"TTTLM":"TTT 風の層を重ねた言語モデル（推論時に内部の小さなモデルを更新する系列モデル）"},"フィールド":{"tok":"埋め込み","blocks":"TTT の層の列","norm":"最後の正規化","head":"出力層"}}
class TTTLM(nn.Module):
    # {"責務":{"__init__":"層を作る"},"引数":{"d":"埋め込みと隠れ層の次元","layers":"層の数","n_head":"ヘッドの数","vocab":"語彙の数"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"layers が 1 より小さい時、または d が n_head で割り切れない時"}}
    def __init__(self, d, layers, n_head, vocab=VOCAB):
        super().__init__()
        if layers < 1:
            raise ValueError("layers は 1 以上で指定してください")
        self.tok = nn.Embedding(vocab, d)
        self.blocks = nn.ModuleList(TTTBlock(d, n_head) for _ in range(layers))
        self.norm = nn.LayerNorm(d)
        self.head = nn.Linear(d, vocab)

    # {"責務":{"forward":"語彙の番号の列から、各位置の次の語彙の予測（ロジット）を出す"},"処理":["埋め込みを作る","各層の時間混合とチャネル混合を通す","正規化と語彙の線形層を通す"],"引数":{"x":"語彙の番号（batch, T）"},"戻り値":{"logits":"（batch, T, vocab）"},"副作用":"なし","エラー":"なし"}
    def forward(self, x):
        h = self.tok(x)
        for blk in self.blocks:
            h = blk(h)
        return self.head(self.norm(h))


# {"責務":{"greedy_generate":"与えた語彙の列の続きを、最も確率の高い語で指定の長さだけ作る"},"処理":["モデルを評価モードにし、勾配を計算しない","毎回の全体の予測から最後の位置の語を選び、列に足す","指定の長さに達したら、足した分だけの列を返す"],"引数":{"model":"TTTLM","prompt":"語彙の番号の列（長さ 1 以上の一次元の list か tensor）","n":"足す語の数（0 以上）"},"戻り値":{"ids":"足した語彙の番号の list（長さは n）"},"副作用":"モデルの mode を eval にする","エラー":{"ValueError":"prompt が空の時"}}
def greedy_generate(model, prompt, n):
    # 語彙の番号の列を作り、最後の位置の最大の語を繰り返し足す（学習の経路は使わない）
    if len(prompt) < 1:
        raise ValueError("prompt は 1 語以上で指定してください")
    model.eval()
    ids = torch.as_tensor(list(prompt), dtype=torch.long).view(1, -1)
    out = []
    with torch.no_grad():
        for _ in range(n):
            nxt = int(model(ids)[0, -1].argmax().item())
            out.append(nxt)
            ids = torch.cat([ids, torch.tensor([[nxt]], dtype=torch.long)], dim=1)
    return out
