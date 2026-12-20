# 状態空間モデル S4（対角近似、S4D 系）の層と言語モデル。学習の arch "s4" として使う。torch を使う（無い時は ImportError のまま止める）。
# {"責務":{"module":"対角の線形状態空間の畳み込みを層にし、文字の列から次の語彙の予測を出す言語モデルを作る"},"処理":["各チャネルの状態行列を対角の負の実数で持ち、離散化した核を作る","核と入力を因果の畳み込みで結び、時間方向の再帰を一度に計算する","層を重ね、残差と正規化をつけ、語彙の予測を出す"],"補足":"核の長さは入力の長さに合わせて毎回作る。状態の数と層の数は設定で決める。乱数は seed で固定する。"}
import math

import torch
import torch.nn as nn
import torch.nn.functional as F


# {"責務":{"S4Layer":"対角近似の状態空間の層。入力の各チャネルを、因果の畳み込みで長い文脈へ写す"},"処理":["チャネルごとに dt と状態の減衰（負の実数）と出力の重み C を持つ","長さ T の核を作り、入力と FFT で因果の畳み込みをする","スキップの係数 D を入力に足し、出力の線形層へ渡す"],"引数":{"d":"チャネル（隠れ層）の次元","n_state":"チャネルごとの状態の数"},"戻り値":"なし（nn.Module）","副作用":"なし","エラー":{"ValueError":"d または n_state が 1 より小さい時"}}
class S4Layer(nn.Module):
    # {"責務":{"__init__":"パラメータを作る（dt・A・C・D と出力の線形層）"},"引数":{"d":"チャネルの次元","n_state":"状態の数"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"d または n_state が 1 より小さい時"}}
    def __init__(self, d, n_state=16):
        super().__init__()
        if d < 1 or n_state < 1:
            raise ValueError("d と n_state は 1 以上で指定してください")
        self.d = d
        self.n_state = n_state
        # 時間の刻み dt は 0.001〜0.1 の範囲に対数で散らして初期化する
        log_dt = torch.rand(d) * (math.log(0.1) - math.log(0.001)) + math.log(0.001)
        self.log_dt = nn.Parameter(log_dt)
        # 状態の減衰 A は -(n+1) の系列（S4D-Real の初期値）を、チャネルごとに持つ
        self.log_neg_a = nn.Parameter(torch.log(torch.arange(1, n_state + 1, dtype=torch.float32)).repeat(d, 1))
        # 出力の重み C は小さい乱数で初期化する
        self.C = nn.Parameter(torch.randn(d, n_state) * (1.0 / math.sqrt(n_state)))
        # スキップの係数 D は 1 で初期化する
        self.D = nn.Parameter(torch.ones(d))
        self.out = nn.Linear(d, d)

    # {"責務":{"kernel":"長さ T の因果の核（チャネルごと）を作る"},"処理":["dt と A から離散の減衰と入力の重みを作る","n 個の状態の等比の列を l 時刻ぶん並べ、C と掛けて和をとる"],"引数":{"length":"核の長さ T"},"戻り値":{"k":"（d, T）の核"},"副作用":"なし","エラー":"なし"}
    def kernel(self, length):
        # 時間の刻み dt（チャネルごと）を正の値にする
        dt = torch.exp(self.log_dt).unsqueeze(-1)  # (d, 1)
        a = -torch.exp(self.log_neg_a)  # (d, n)、必ず負の実数
        dta = dt * a  # (d, n)
        # 離散化: exp(dt A) と、入力の重み (exp(dt A) - 1) / A（B は 1 とする）
        da = torch.exp(dta)  # (d, n)、0 と 1 の間
        b_bar = (da - 1.0) / a  # (d, n)
        steps = torch.arange(length, device=a.device, dtype=a.dtype)  # (T,)
        # 各状態の l 時刻目の値は da^l。対数で作って大きな l でも安定にする
        powers = torch.exp(dta.unsqueeze(-1) * steps)  # (d, n, T)
        coef = (self.C * b_bar).unsqueeze(-1)  # (d, n, 1)
        return (coef * powers).sum(dim=1)  # (d, T)

    # {"責務":{"forward":"入力の系列（batch, d, T）を因果の畳み込みで変換する"},"処理":["核を作る","FFT で因果の畳み込みを行い、先頭 T 個を取る","スキップ D と出力の線形層を通す"],"引数":{"u":"（batch, d, T）の入力"},"戻り値":{"y":"（batch, T, d）の出力"},"副作用":"なし","エラー":"なし"}
    def forward(self, u):
        length = u.size(-1)
        k = self.kernel(length).to(u.dtype)  # (d, T)
        # 因果の畳み込み: 2T の長さで円環の回り込みを防ぐ
        n_fft = 2 * length
        uf = torch.fft.rfft(u, n=n_fft, dim=-1)
        kf = torch.fft.rfft(k, n=n_fft, dim=-1)
        y = torch.fft.irfft(uf * kf, n=n_fft, dim=-1)[..., :length]  # (batch, d, T)
        y = y + u * self.D.unsqueeze(-1)  # スキップの接続
        return self.out(y.transpose(1, 2))  # (batch, T, d)


# {"責務":{"S4LM":"S4 の層を重ねた言語モデル（Transformer 以外の系列モデル。LSTM と GRU と同じ役割）"},"処理":["文字の番号を埋め込みに変換する","S4 の層を残差と層正規化で重ねる","各位置の語彙の予測（ロジット）を出す"],"引数":{"d":"埋め込みと隠れ層の次元","layers":"S4 の層の数","vocab":"語彙の数"},"戻り値":"なし（nn.Module）","副作用":"なし","エラー":{"ValueError":"layers が 1 より小さい時"}}
class S4LM(nn.Module):
    # {"責務":{"__init__":"埋め込み・層・正規化・語彙の線形層を作る"},"引数":{"d":"埋め込みと隠れ層の次元","layers":"層の数","vocab":"語彙の数"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"layers が 1 より小さい時"}}
    def __init__(self, d, layers, vocab=260, n_state=16):
        super().__init__()
        if layers < 1:
            raise ValueError("layers は 1 以上で指定してください")
        self.tok = nn.Embedding(vocab, d)
        self.layers = nn.ModuleList(S4Layer(d, n_state) for _ in range(layers))
        self.norms = nn.ModuleList(nn.LayerNorm(d) for _ in range(layers))
        self.head = nn.Linear(d, vocab)

    # {"責務":{"forward":"語彙の番号の列から、各位置の次の語彙の予測（ロジット）を出す"},"処理":["埋め込みを作り、時間の軸を層の入力の形に並べる","各層で正規化・S4 の畳み込み・残差を行う","語彙の線形層を通す"],"引数":{"x":"語彙の番号（batch, T）"},"戻り値":{"logits":"（batch, T, vocab）"},"副作用":"なし","エラー":"なし"}
    def forward(self, x):
        h = self.tok(x)  # (batch, T, d)
        for norm, layer in zip(self.norms, self.layers):
            # 層の入力は正規化してから畳み込み、残差で足す
            h = h + layer(norm(h).transpose(1, 2))
        return self.head(h)
