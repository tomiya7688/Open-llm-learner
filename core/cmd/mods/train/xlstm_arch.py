#!/usr/bin/env python3
# xLSTM（指数ゲートつき LSTM 系）の言語モデル。層は mLSTM（行列の状態を持つ LSTM）を使い、入力ゲートと忘却ゲートを指数で作って安定化の最大値で支える。純粋な torch のみで書く。
# {"責務":{"module":"mLSTM の層を重ねた言語モデルを作る。学習・保存・生成は呼び出し側（学習の経路）が行う"},"処理":["mLSTM は語ごとに行列の状態 C と正規化の和 n を更新し、安定化の最大値 m を持つ","入力ゲートと忘却ゲートは指数（対数の空間で安定化）で作る","層は残差と層正規化で重ね、GLU の FFN を続ける","語彙の予測を出す"],"補足":["torch が無い環境では import の時点で ImportError になる（代わりの実装には切り替えない）","状態の更新は時間方向の Python のループで計算する（系列が長いほど遅い）","sLSTM（スカラーの状態）は未実装。mLSTM のみを使う"]}
import torch
import torch.nn as nn
import torch.nn.functional as F

VOCAB = 256  # trainer.VOCAB と同じ既定の語彙の大きさ（単独で読めるように重複して持つ）


# {"責務":{"MLSTM":"行列の状態を持つ mLSTM の層（指数の入力ゲートと忘却ゲート、安定化の最大値つき）"},"フィールド":{"q_proj":"問い合わせの射影","k_proj":"鍵の射影（1/√dh で縮める）","v_proj":"値の射影","gate_proj":"出力ゲートの射影","i_proj":"入力ゲートの前活性（ヘッドごと）","f_proj":"忘却ゲートの前活性（ヘッドごと）","o_proj":"出力の射影"}}
class MLSTM(nn.Module):
    # {"責務":{"__init__":"射影とゲートを作る。忘却ゲートの偏りは正にして初期の記憶を長くする"},"引数":{"d":"チャネルの次元","n_head":"ヘッドの数（d を割り切る）"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"d が n_head で割り切れない時"}}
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
        self.gate_proj = nn.Linear(d, d, bias=False)
        self.o_proj = nn.Linear(d, d, bias=False)
        self.i_proj = nn.Linear(d, n_head)
        self.f_proj = nn.Linear(d, n_head)
        # 忘却ゲートの偏りを正にして、初期の状態を残しやすくする
        nn.init.constant_(self.f_proj.bias, 3.0)

    # {"責務":{"forward":"語ごとに mLSTM の状態を更新し、過去の語だけから作った出力を返す"},"処理":["射影からヘッドごとの q・k・v・出力ゲートと、ゲートの前活性を作る","入力ゲートを指数、忘却ゲートを対数の sigmoid にして、安定化の最大値 m を更新する","行列の状態 C と和 n を、指数ゲートの重みで更新する","C q を |n·q| と exp(-m) の大きい方で割って読み出し、出力ゲートを掛ける"],"引数":{"x":"（B, T, d）の入力"},"戻り値":{"y":"（B, T, d）の出力"},"副作用":"なし","エラー":"なし"}
    def forward(self, x):
        B, T, _ = x.shape
        H, dh = self.n_head, self.dh
        q = self.q_proj(x).view(B, T, H, dh)
        k = self.k_proj(x).view(B, T, H, dh) / (dh ** 0.5)
        v = self.v_proj(x).view(B, T, H, dh)
        og = torch.sigmoid(self.gate_proj(x)).view(B, T, H, dh)
        i_pre = self.i_proj(x)  # (B, T, H) 入力ゲートの前活性（指数に入れる）
        log_f = F.logsigmoid(self.f_proj(x))  # (B, T, H) 忘却ゲートの対数（0 以下）
        # 状態 C（値の次元, 鍵の次元）と正規化の和 n、安定化の最大値 m
        C = x.new_zeros(B, H, dh, dh)
        n = x.new_zeros(B, H, dh)
        m = x.new_zeros(B, H)
        outs = []
        for t in range(T):
            # 対数の空間で最大値を取り、指数が溢れないように比を作る
            m_new = torch.maximum(log_f[:, t] + m, i_pre[:, t])
            f_s = torch.exp(log_f[:, t] + m - m_new)  # (B, H)
            i_s = torch.exp(i_pre[:, t] - m_new)  # (B, H)
            kt = k[:, t]
            vt = v[:, t]
            qt = q[:, t]
            C = f_s[..., None, None] * C + i_s[..., None, None] * (vt.unsqueeze(-1) * kt.unsqueeze(-2))
            n = f_s[..., None] * n + i_s[..., None] * kt
            m = m_new
            num = torch.einsum("bhij,bhj->bhi", C, qt)  # (B, H, dh)
            # 分母は |n·q| と exp(-m) の大きい方（安定化の下で元の式と同じ意味）
            den = torch.maximum((n * qt).sum(dim=-1).abs(), torch.exp(-m)).unsqueeze(-1) + 1e-6
            outs.append(num / den)
        y = torch.stack(outs, dim=1) * og  # (B, T, H, dh)
        return self.o_proj(y.reshape(B, T, self.d))


# {"責務":{"XLSTMBlock":"mLSTM と GLU の FFN を、残差と層正規化つきで重ねた一層"},"フィールド":{"ln1":"mLSTM の前の正規化","mix":"mLSTM の層","ln2":"FFN の前の正規化","up":"FFN の拡大（ゲートと値を一度に作る）","down":"FFN の縮小"}}
class XLSTMBlock(nn.Module):
    # {"責務":{"__init__":"正規化・mLSTM・FFN の層を作る"},"引数":{"d":"チャネルの次元","n_head":"ヘッドの数"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"d が n_head で割り切れない時"}}
    def __init__(self, d, n_head):
        super().__init__()
        self.ln1 = nn.LayerNorm(d)
        self.mix = MLSTM(d, n_head)
        self.ln2 = nn.LayerNorm(d)
        self.up = nn.Linear(d, 4 * d, bias=False)  # 2d のゲートと 2d の値に分ける
        self.down = nn.Linear(2 * d, d, bias=False)

    # {"責務":{"forward":"mLSTM と GLU の FFN を残差つきで通す"},"処理":["mLSTM を残差つきで通す","正規化の後、ゲートと値に分けて SiLU のゲートを掛ける","縮小して残差に足す"],"引数":{"h":"（B, T, d）"},"戻り値":{"h":"（B, T, d）"},"副作用":"なし","エラー":"なし"}
    def forward(self, h):
        h = h + self.mix(self.ln1(h))
        gate, val = self.up(self.ln2(h)).chunk(2, dim=-1)
        return h + self.down(F.silu(gate) * val)


# {"責務":{"XLSTMLM":"mLSTM の層を重ねた xLSTM の言語モデル（行列の状態を持つ LSTM 系。Transformer 以外の系列モデル）"},"フィールド":{"tok":"埋め込み","blocks":"xLSTM の層の列","norm":"最後の正規化","head":"出力層"}}
class XLSTMLM(nn.Module):
    # {"責務":{"__init__":"層を作る"},"引数":{"d":"埋め込みと隠れ層の次元","layers":"層の数","n_head":"ヘッドの数","vocab":"語彙の数"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"layers が 1 より小さい時、または d が n_head で割り切れない時"}}
    def __init__(self, d, layers, n_head, vocab=VOCAB):
        super().__init__()
        if layers < 1:
            raise ValueError("layers は 1 以上で指定してください")
        self.tok = nn.Embedding(vocab, d)
        self.blocks = nn.ModuleList(XLSTMBlock(d, n_head) for _ in range(layers))
        self.norm = nn.LayerNorm(d)
        self.head = nn.Linear(d, vocab)

    # {"責務":{"forward":"語彙の番号の列から、各位置の次の語彙の予測（ロジット）を出す"},"処理":["埋め込みを作る","各層の mLSTM と FFN を通す","正規化と語彙の線形層を通す"],"引数":{"x":"語彙の番号（batch, T）"},"戻り値":{"logits":"（batch, T, vocab）"},"副作用":"なし","エラー":"なし"}
    def forward(self, x):
        h = self.tok(x)
        for blk in self.blocks:
            h = blk(h)
        return self.head(self.norm(h))
