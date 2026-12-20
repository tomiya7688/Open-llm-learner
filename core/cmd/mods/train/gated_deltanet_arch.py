#!/usr/bin/env python3
# Gated DeltaNet 風の言語モデル（arch "gated_deltanet"）。線形 Attention の状態を、ゲート付きのデルタ則で書き換えながら記憶する。
# {"責務":{"module":"ゲート付きデルタ則の層を重ねた言語モデルを作る。純粋な torch のみを使い、学習・保存・生成の経路は呼び出し側に任せる"},"処理":["時間混合は鍵と値の外積を直接足すのではなく、今の状態が鍵から返す予測との誤差だけを書き込む（デルタ則）","忘却のゲート alpha で状態全体を減衰させ、書き込みの強さ beta で誤差の入り方を決める","読み出しは受容の射影と出力ゲートで整える","チャネル混合は GELU の二層 FFN にする","層は残差と層正規化で重ね、語彙の予測を出す"],"補足":["torch が無い環境では import の時点で ImportError になる（代わりの実装には切り替えない）","状態の更新は時間方向の Python のループで計算する（系列が長いほど遅い）","短い畳み込みは入れていない（純粋な torch の範囲に留める）"]}
import torch
import torch.nn as nn
import torch.nn.functional as F

VOCAB = 256  # trainer.VOCAB と同じ既定の語彙の大きさ（単独で読めるように重複して持つ）
ALPHA_BIAS0 = 2.2  # sigmoid(2.2) が約 0.9 になり、初めは状態をゆっくり忘れるようにする


# {"責務":{"l2_normalize":"最後の次元を単位長にする（鍵と受容の大きさを揃え、状態の発散を防ぐ）"},"引数":{"x":"任意の形のテンソル"},"戻り値":{"y":"同じ形で、最後の次元の L2 ノルムが 1 のテンソル"},"副作用":"なし","エラー":"なし"}
def l2_normalize(x):
    # 零ベクトルで割らないように eps を入れる
    return F.normalize(x, p=2.0, dim=-1, eps=1e-6)


# {"責務":{"GatedDeltaNetMix":"ゲート付きデルタ則で状態を更新する時間混合の層"},"フィールド":{"q_proj":"読み出しの射影","k_proj":"鍵の射影（単位長にして使う）","v_proj":"値の射影","beta_proj":"書き込みの強さ（ヘッドごと、0 と 1 の間）の射影","alpha_proj":"忘却のゲート（ヘッドごと、0 と 1 の間）の射影","g_proj":"出力ゲートの射影","norm":"ヘッドごとの出力の正規化","o_proj":"出力の射影"}}
class GatedDeltaNetMix(nn.Module):
    # {"責務":{"__init__":"射影・正規化・ゲートを作る"},"引数":{"d":"チャネルの次元","n_head":"ヘッドの数（d を割り切る）"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"d が n_head で割り切れない時、または n_head が 1 より小さい時"}}
    def __init__(self, d, n_head):
        super().__init__()
        if n_head < 1 or d % n_head != 0:
            raise ValueError("d は n_head で割り切れる値にしてください")
        self.d = d
        self.n_head = n_head
        self.dh = d // n_head
        self.q_proj = nn.Linear(d, d, bias=False)
        self.k_proj = nn.Linear(d, d, bias=False)
        self.v_proj = nn.Linear(d, d, bias=False)
        self.beta_proj = nn.Linear(d, n_head, bias=True)
        self.alpha_proj = nn.Linear(d, n_head, bias=True)
        self.g_proj = nn.Linear(d, d, bias=False)
        self.norm = nn.LayerNorm(self.dh)
        self.o_proj = nn.Linear(d, d, bias=False)
        # 忘却のゲートは初めゆっくり忘れる値に、書き込みは中くらいの強さから始める
        nn.init.constant_(self.alpha_proj.bias, ALPHA_BIAS0)
        nn.init.zeros_(self.beta_proj.bias)

    # {"責務":{"forward":"系列の各位置で、過去の位置だけから作った状態を読み出す（デルタ則の再帰形）"},"処理":["射影から鍵・値・受容・ゲートを作り、鍵は単位長にする","各位置で状態を忘却ゲートで減衰させる","状態が鍵から返す予測と値との誤差を、書き込みの強さつきで鍵の方向へ足す","更新後の状態に受容を掛けて読み出し、ヘッドごとに正規化して出力ゲートを掛ける"],"引数":{"x":"（B, T, d）の入力"},"戻り値":{"y":"（B, T, d）の出力"},"副作用":"なし","エラー":"なし"}
    def forward(self, x):
        B, T, _ = x.shape
        H, dh = self.n_head, self.dh
        q = l2_normalize(self.q_proj(x).view(B, T, H, dh))
        k = l2_normalize(self.k_proj(x).view(B, T, H, dh))
        v = self.v_proj(x).view(B, T, H, dh)
        beta = torch.sigmoid(self.beta_proj(x))  # (B, T, H)
        alpha = torch.sigmoid(self.alpha_proj(x))  # (B, T, H)
        # 状態 S は（値の次元, 鍵の次元）の行列。過去の位置だけから作られる
        S = x.new_zeros(B, H, dh, dh)
        outs = []
        for t in range(T):
            kt = k[:, t]  # (B, H, dh)
            vt = v[:, t]
            qt = q[:, t]
            at = alpha[:, t][..., None, None]  # (B, H, 1, 1)
            bt = beta[:, t][..., None, None]
            # 忘却のゲートで状態全体を減衰させてから、鍵が返す予測と値との誤差を書き込む
            S = at * S
            pred = torch.einsum("bhvk,bhk->bhv", S, kt)
            err = vt - pred
            S = S + bt * err.unsqueeze(-1) * kt.unsqueeze(-2)
            outs.append(torch.einsum("bhvk,bhk->bhv", S, qt))
        o = self.norm(torch.stack(outs, dim=1))  # (B, T, H, dh)
        g = torch.sigmoid(self.g_proj(x)).view(B, T, H, dh)
        y = (o * g).reshape(B, T, self.d)
        return self.o_proj(y)


# {"責務":{"GatedDeltaNetBlock":"ゲート付きデルタ則の時間混合と FFN を、残差と層正規化つきで重ねた一層"},"フィールド":{"ln1":"時間混合の前の正規化","mix":"時間混合","ln2":"FFN の前の正規化","mlp":"GELU の二層 FFN"}}
class GatedDeltaNetBlock(nn.Module):
    # {"責務":{"__init__":"正規化と二つの混合の層を作る"},"引数":{"d":"チャネルの次元","n_head":"ヘッドの数"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"d が n_head で割り切れない時"}}
    def __init__(self, d, n_head):
        super().__init__()
        self.ln1 = nn.LayerNorm(d)
        self.mix = GatedDeltaNetMix(d, n_head)
        self.ln2 = nn.LayerNorm(d)
        self.mlp = nn.Sequential(
            nn.Linear(d, 4 * d, bias=False),
            nn.GELU(),
            nn.Linear(4 * d, d, bias=False),
        )

    # {"責務":{"forward":"時間混合と FFN を残差つきで通す"},"引数":{"h":"（B, T, d）"},"戻り値":{"h":"（B, T, d）"},"副作用":"なし","エラー":"なし"}
    def forward(self, h):
        h = h + self.mix(self.ln1(h))
        return h + self.mlp(self.ln2(h))


# {"責務":{"GatedDeltaNetLM":"ゲート付きデルタ則の層を重ねた言語モデル（線形 Attention の再帰形。Transformer 以外の系列モデル）"},"フィールド":{"tok":"埋め込み","blocks":"層の列","norm":"最後の正規化","head":"出力層"}}
class GatedDeltaNetLM(nn.Module):
    # {"責務":{"__init__":"層を作る"},"引数":{"d":"埋め込みと隠れ層の次元","layers":"層の数","n_head":"ヘッドの数","vocab":"語彙の数"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"layers が 1 より小さい時、または d が n_head で割り切れない時"}}
    def __init__(self, d, layers, n_head, vocab=VOCAB):
        super().__init__()
        if layers < 1:
            raise ValueError("layers は 1 以上で指定してください")
        self.tok = nn.Embedding(vocab, d)
        self.blocks = nn.ModuleList(GatedDeltaNetBlock(d, n_head) for _ in range(layers))
        self.norm = nn.LayerNorm(d)
        self.head = nn.Linear(d, vocab)

    # {"責務":{"forward":"語彙の番号の列から、各位置の次の語彙の予測（ロジット）を出す"},"処理":["埋め込みを作る","各層の時間混合と FFN を通す","正規化と語彙の線形層を通す"],"引数":{"x":"語彙の番号（batch, T）"},"戻り値":{"logits":"（batch, T, vocab）"},"副作用":"なし","エラー":"なし"}
    def forward(self, x):
        h = self.tok(x)
        for blk in self.blocks:
            h = blk(h)
        return self.head(self.norm(h))

    # {"責務":{"generate":"与えた先頭の語彙の番号の列から、最も確からしい語彙を一つずつ足して長さを伸ばす（貪欲法）"},"処理":["直前までの系列の最後の位置のロジットを取る","最大の語彙を一つ選んで系列の末尾に足す","指定の数だけ繰り返す"],"引数":{"prompt":"先頭の語彙の番号（batch, T0）","n_new":"足す語彙の数"},"戻り値":{"seq":"（batch, T0 + n_new）の語彙の番号"},"副作用":"なし","エラー":{"ValueError":"n_new が 0 より小さい時"}}
    @torch.no_grad()
    def generate(self, prompt, n_new):
        if n_new < 0:
            raise ValueError("n_new は 0 以上で指定してください")
        seq = prompt
        for _ in range(n_new):
            logits = self.forward(seq)[:, -1]  # 最後の位置の次の語彙の予測
            nxt = logits.argmax(dim=-1, keepdim=True)
            seq = torch.cat([seq, nxt], dim=1)
        return seq
