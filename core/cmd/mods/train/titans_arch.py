#!/usr/bin/env python3
# Titans 風の言語モデル（学習の arch "titans"）。推論中に重みを更新するニューラル長期記憶（小さな MLP）を、系列の塊（chunk）ごとに読み書きする。
# {"責務":{"module":"局所の因果 Attention と、塊ごとに更新される長期記憶の MLP を組み合わせた言語モデルを作る。学習・保存・生成は呼び出し側の既存の経路を使う"},"処理":["各塊では、記憶を読んでから局所 Attention の結果と足し合わせる（記憶は過去の塊だけで更新されている）","読んだ後で、その塊の鍵と値を使って記憶の重みを勾配で更新する（忘却つき）","層は残差と層正規化で重ね、語彙の予測を出す"],"補足":["torch が無い環境では import の時点で ImportError になる（代わりの実装には切り替えない）","記憶は全ヘッドで共有する単一の MLP。n_head は局所 Attention のヘッド数だけに使う","塊を順に処理するため、系列が長いほど Python のループが増える"]}
import torch
import torch.nn as nn
import torch.nn.functional as F

VOCAB = 256  # trainer.VOCAB と同じ既定の語彙の大きさ（単独で読めるように重複して持つ）
CHUNK = 8  # 記憶を読み書きする塊の長さ（位置の数）


# {"責務":{"memory_forward":"記憶の MLP を、サンプルごとの重み（batch 方向に並んだ行列）で適用する"},"処理":["第一層の行列積の後に GELU をかける","第二層の行列積で元の幅に戻す"],"引数":{"x":"（B, C, d）の入力","w1":"（B, d, d）の第一層の重み","w2":"（B, d, d）の第二層の重み"},"戻り値":{"y":"（B, C, d）の出力"},"副作用":"なし","エラー":"なし"}
def memory_forward(x, w1, w2):
    # サンプルごとの重みを batch 方向の行列積で掛ける
    h = F.gelu(torch.bmm(x, w1))
    return torch.bmm(h, w2)


# {"責務":{"ChunkMemory":"推論中に重みを更新する長期記憶。塊の読み出しと、鍵と値の対による勾配の更新を持つ"},"フィールド":{"mem_w1":"記憶の初期の第一層の重み（学習する）","mem_w2":"記憶の初期の第二層の重み（学習する）","eta_raw":"学習率の元の値（softplus で正にする）","alpha_raw":"忘却率の元の値（sigmoid で 0 と 1 の間にする）"}}
class ChunkMemory(nn.Module):
    # {"責務":{"__init__":"初期の重みと学習率・忘却率の元の値を作る"},"引数":{"d":"チャネルの次元"},"戻り値":"なし","副作用":"なし","エラー":"なし"}
    def __init__(self, d):
        super().__init__()
        # 初期の重みは小さく散らし、記憶の出力が最初から大きくならないようにする
        self.mem_w1 = nn.Parameter(torch.randn(d, d) * d ** -0.5)
        self.mem_w2 = nn.Parameter(torch.randn(d, d) * d ** -0.5)
        self.eta_raw = nn.Parameter(torch.tensor(-2.0))  # softplus(-2) は約 0.13
        self.alpha_raw = nn.Parameter(torch.tensor(-4.0))  # sigmoid(-4) は約 0.018

    # {"責務":{"init_state":"バッチごとの記憶の重み（学習した初期値を複製したもの）を作る"},"処理":["勾配の計算を有効にして複製する（推論の no_grad の中でも、初期値との接続を切らない）"],"引数":{"batch":"バッチの大きさ"},"戻り値":{"state":"（w1, w2）の組。各 （batch, d, d）"},"副作用":"なし","エラー":"なし"}
    def init_state(self, batch):
        # no_grad の中で作った expand は計算の鎖から外れるため、勾配を有効にして作る
        with torch.enable_grad():
            w1 = self.mem_w1.unsqueeze(0).expand(batch, -1, -1)
            w2 = self.mem_w2.unsqueeze(0).expand(batch, -1, -1)
        return (w1, w2)

    # {"責務":{"read":"現在の記憶の重みで、問い合わせの塊を読み出す"},"処理":["記憶の MLP を問い合わせに適用する"],"引数":{"q":"（B, C, d）の問い合わせ","state":"（w1, w2）の組"},"戻り値":{"y":"（B, C, d）の読み出し結果"},"副作用":"なし","エラー":"なし"}
    def read(self, q, state):
        w1, w2 = state
        return memory_forward(q, w1, w2)

    # {"責務":{"update":"鍵と値の対で記憶の再構成誤差の勾配を取り、忘却つきで重みを更新する（推論中の更新）"},"処理":["重みが勾配を取れる状態か確かめる（無ければ切り離して勾配を要るようにする）","鍵から値を再構成する平均二乗誤差の、重みに対する勾配を取る","学習時は勾配の計算を残し、外側の学習が記憶の更新を通して戻れるようにする","忘却率で元の重みを減らし、学習率で勾配を引く","推論時は重みを切り離し、系列をまたいで計算の鎖を伸ばさない"],"引数":{"k":"（B, C, d）の鍵","v":"（B, C, d）の値","state":"（w1, w2）の組"},"戻り値":{"state":"更新後の（w1, w2）の組"},"副作用":"なし（引数の重みは書き換えず、新しい組を返す）","エラー":"なし"}
    def update(self, k, v, state):
        w1, w2 = state
        if not w1.requires_grad:
            w1 = w1.detach().requires_grad_(True)
        if not w2.requires_grad:
            w2 = w2.detach().requires_grad_(True)
        with torch.enable_grad():
            # 位置と次元の平均を取り、サンプルの数に依らず一つのサンプルの勾配の大きさを保つ
            diff = memory_forward(k, w1, w2) - v
            loss = diff.pow(2).mean(dim=(1, 2)).sum()
            g1, g2 = torch.autograd.grad(loss, (w1, w2), create_graph=self.training)
        eta = F.softplus(self.eta_raw)
        alpha = torch.sigmoid(self.alpha_raw)
        w1 = (1.0 - alpha) * w1 - eta * g1
        w2 = (1.0 - alpha) * w2 - eta * g2
        if not self.training:
            w1, w2 = w1.detach(), w2.detach()
        return (w1, w2)


# {"責務":{"TitansBlock":"局所の因果 Attention と長期記憶の読み書きを、残差と層正規化つきで重ねた一層"},"フィールド":{"ln1":"Attention の前の正規化","q":"問い合わせの射影","k":"鍵の射影","v":"値の射影","o":"出力の射影","mem":"長期記憶","ln2":"FFN の前の正規化","ffn":"位置ごとの FFN","n_head":"局所 Attention のヘッド数"}}
class TitansBlock(nn.Module):
    # {"責務":{"__init__":"射影・記憶・FFN と正規化の層を作る"},"引数":{"d":"チャネルの次元","n_head":"局所 Attention のヘッド数（d を割り切る）"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"n_head が 1 より小さい時、または d が n_head で割り切れない時"}}
    def __init__(self, d, n_head):
        super().__init__()
        if n_head < 1 or d % n_head != 0:
            raise ValueError("d は n_head で割り切れる値にしてください")
        self.d = d
        self.n_head = n_head
        self.dh = d // n_head
        self.ln1 = nn.LayerNorm(d)
        self.q = nn.Linear(d, d, bias=False)
        self.k = nn.Linear(d, d, bias=False)
        self.v = nn.Linear(d, d, bias=False)
        self.o = nn.Linear(d, d, bias=False)
        self.mem = ChunkMemory(d)
        self.ln2 = nn.LayerNorm(d)
        self.ffn = nn.Sequential(nn.Linear(d, 4 * d, bias=False), nn.GELU(), nn.Linear(4 * d, d, bias=False))

    # {"責務":{"local_attn":"塊の中だけで因果 Attention を行う（塊の外の過去は記憶が担う）"},"処理":["（B, C, d）をヘッドごとに分ける","因果マスク付きの Attention を掛ける","ヘッドを戻して（B, C, d）にする"],"引数":{"q":"（B, C, d）の問い合わせ","k":"（B, C, d）の鍵","v":"（B, C, d）の値"},"戻り値":{"y":"（B, C, d）の出力"},"副作用":"なし","エラー":"なし"}
    def local_attn(self, q, k, v):
        B, C, _ = q.shape

        def heads(z):
            return z.view(B, C, self.n_head, self.dh).transpose(1, 2)

        y = F.scaled_dot_product_attention(heads(q), heads(k), heads(v), is_causal=True)
        return y.transpose(1, 2).reshape(B, C, self.d)

    # {"責務":{"forward":"系列を塊ごとに通し、読んでから記憶を更新する（過去の塊だけを使う因果的な処理）"},"処理":["各塊で、記憶の読み出しと局所 Attention の結果を足して出力にする","その塊の鍵と値で記憶を更新してから次の塊へ進む","出力を残差に足し、FFN を残差つきで通す"],"引数":{"h":"（B, T, d）"},"戻り値":{"h":"（B, T, d）"},"副作用":"なし（記憶の状態は呼び出しの中だけで持つ）","エラー":"なし"}
    def forward(self, h):
        x = self.ln1(h)
        B, T, _ = x.shape
        q, k, v = self.q(x), self.k(x), self.v(x)
        state = self.mem.init_state(B)
        outs = []
        for s in range(0, T, CHUNK):
            e = min(s + CHUNK, T)
            qc, kc, vc = q[:, s:e], k[:, s:e], v[:, s:e]
            # 読み出しは、この塊より前の記憶で行う（未来の塊を読まない）
            mem_out = self.mem.read(qc, state)
            outs.append(self.o(self.local_attn(qc, kc, vc)) + mem_out)
            state = self.mem.update(kc, vc, state)
        h = h + torch.cat(outs, dim=1)
        return h + self.ffn(self.ln2(h))


# {"責務":{"TitansLM":"Titans 風の層を重ねた言語モデル（推論中に更新される長期記憶つき）"},"フィールド":{"tok":"埋め込み","blocks":"Titans の層の列","norm":"最後の正規化","head":"出力層"}}
class TitansLM(nn.Module):
    # {"責務":{"__init__":"層を作る"},"引数":{"d":"埋め込みと隠れ層の次元","layers":"層の数","n_head":"局所 Attention のヘッド数","vocab":"語彙の数"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"layers が 1 より小さい時、または d が n_head で割り切れない時"}}
    def __init__(self, d, layers, n_head, vocab=VOCAB):
        super().__init__()
        if layers < 1:
            raise ValueError("layers は 1 以上で指定してください")
        self.tok = nn.Embedding(vocab, d)
        self.blocks = nn.ModuleList(TitansBlock(d, n_head) for _ in range(layers))
        self.norm = nn.LayerNorm(d)
        self.head = nn.Linear(d, vocab)

    # {"責務":{"forward":"語彙の番号の列から、各位置の次の語彙の予測（ロジット）を出す"},"処理":["埋め込みを作る","各層を塊ごとの記憶つきで通す","正規化と語彙の線形層を通す"],"引数":{"x":"語彙の番号（batch, T）"},"戻り値":{"logits":"（batch, T, vocab）"},"副作用":"なし","エラー":"なし"}
    def forward(self, x):
        h = self.tok(x)
        for blk in self.blocks:
            h = blk(h)
        return self.head(self.norm(h))

    # {"責務":{"generate":"語彙の番号の列の続きを、貪欲法で n_new 個作る"},"処理":["評価の状態にし、勾配を取らずに一語ずつ作る","各回は、それまでの列全体を通して最後の位置の最大の語彙を選ぶ","元の学習の状態に戻す"],"引数":{"ids":"最初の語彙の番号の列（空では不可）","n_new":"作る語の数（0 以上）"},"戻り値":{"ids":"入力の列に作った語を足した列（長さは len(ids) + n_new）"},"副作用":"呼び出しの間だけ評価の状態にする（終わると元に戻す）","エラー":{"ValueError":"ids が空の時、または n_new が負の時"}}
    def generate(self, ids, n_new):
        if len(ids) == 0:
            raise ValueError("ids は 1 つ以上の語彙の番号で指定してください")
        if n_new < 0:
            raise ValueError("n_new は 0 以上で指定してください")
        seq = [int(i) for i in ids]
        was_training = self.training
        self.eval()
        try:
            with torch.no_grad():
                for _ in range(n_new):
                    logits = self(torch.tensor([seq], dtype=torch.long))
                    seq.append(int(torch.argmax(logits[0, -1]).item()))
        finally:
            self.train(was_training)
        return seq
