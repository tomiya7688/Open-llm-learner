#!/usr/bin/env python3
# RetNet の保持（Retention）の層と言語モデル（学習の arch "retnet"、AR04）。減衰つきの保持を、並列形（行列）と再帰形（状態）の両方で計算でき、二つの結果は一致する。torch を使う（無い時は ImportError のまま止める）。
# {"責務":{"module":"減衰つきの保持を層にし、並列形と再帰形のどちらでも同じ出力になる言語モデルを作る"},"処理":["ヘッドごとに減衰率 gamma を 1 - 2^(-5-h) の固定値で持つ","並列形は因果の減衰マスク D と Q K^T を掛けて V に掛ける","再帰形は状態 S を gamma で減らしながら K^T V を足し、Q と掛ける"],"補足":"減衰率は学習しない固定値とする。位置の情報は減衰が担うため、位置の埋め込みは持たない。"}
import torch
import torch.nn as nn
import torch.nn.functional as F

VOCAB = 256  # trainer.VOCAB と同じ既定の語彙の大きさ（単独で読めるように重複して持つ）


# {"責務":{"RetentionLayer":"減衰つきの保持の層。ヘッドごとに Q・K・V を作り、並列形または再帰形で保持を計算し、ゲートで出力を調整する"},"フィールド":{"q":"Q への射影","k":"K への射影","v":"V への射影","g":"ゲートへの射影","out":"出力の射影","norm":"ヘッドごとの正規化","gamma":"ヘッドごとの減衰率（固定値）"},"補足":["ヘッドの次元 dk は d を n_head で割った値とする"]}
class RetentionLayer(nn.Module):
    # {"責務":{"__init__":"射影・正規化・ヘッドごとの減衰率を作る"},"引数":{"d":"チャンネル数","n_head":"ヘッドの数"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"n_head が 1 より小さい時、または d が n_head で割り切れない時"}}
    def __init__(self, d, n_head=2):
        super().__init__()
        if n_head < 1 or d % n_head != 0:
            raise ValueError("n_head は 1 以上で、d を割り切る値で指定してください")
        self.d = d
        self.n_head = n_head
        self.dk = d // n_head
        self.q = nn.Linear(d, d, bias=False)
        self.k = nn.Linear(d, d, bias=False)
        self.v = nn.Linear(d, d, bias=False)
        self.g = nn.Linear(d, d, bias=False)
        self.out = nn.Linear(d, d, bias=False)
        self.norm = nn.LayerNorm(self.dk)
        # 減衰率はヘッドごとに 1 - 2^(-5-h) とする（RetNet の既定の初期値）
        gamma = 1.0 - torch.pow(2.0, -5.0 - torch.arange(n_head, dtype=torch.float32))
        self.register_buffer("gamma", gamma)

    # {"責務":{"_split":"（batch, T, d）をヘッドごとの（batch, H, T, dk）に分ける"},"引数":{"x":"（batch, T, d）"},"戻り値":{"h":"（batch, H, T, dk）"},"副作用":"なし","エラー":"なし"}
    def _split(self, x):
        B, T, _ = x.shape
        return x.view(B, T, self.n_head, self.dk).transpose(1, 2)

    # {"責務":{"parallel":"並列形で保持を計算する（全位置を行列の積で一度に求める）"},
    #  "処理":["Q を √dk で割り、K と V をヘッドに分ける","因果の減衰マスク D（gamma^(n-m)、m<=n のみ）を作る","(Q K^T) と D の要素ごとの積を V に掛ける"],
    #  "引数":{"x":"（batch, T, d）の入力"},"戻り値":{"o":"（batch, H, T, dk）の保持の出力"},"副作用":"なし","エラー":"なし"}
    def parallel(self, x):
        T = x.shape[1]
        q = self._split(self.q(x)) / (self.dk ** 0.5)  # (B, H, T, dk)
        k = self._split(self.k(x))
        v = self._split(self.v(x))
        idx = torch.arange(T, device=x.device)
        diff = idx.unsqueeze(1) - idx.unsqueeze(0)  # (T, T)。n - m
        mask = (diff >= 0).to(x.dtype)  # 因果：過去（m <= n）だけを残す
        log_gamma = torch.log(self.gamma).to(x.dtype).view(self.n_head, 1, 1)  # (H, 1, 1)
        decay = torch.exp(log_gamma * diff.clamp(min=0).to(x.dtype)) * mask  # (H, T, T)
        s = (q @ k.transpose(-1, -2)) * decay  # (B, H, T, T)
        return s @ v  # (B, H, T, dk)

    # {"責務":{"recurrent":"再帰形で保持を計算する（位置ごとに状態 S を更新する）。状態の受け渡しは recurrent_with_state に任せる"},
    #  "引数":{"x":"（batch, T, d）の入力"},"戻り値":{"o":"（batch, H, T, dk）の保持の出力"},"副作用":"なし","エラー":"なし"}
    def recurrent(self, x):
        o, _ = self.recurrent_with_state(x)
        return o

    # {"責務":{"recurrent_with_state":"再帰形で保持を計算し、続きの系列のために最後の状態 S も返す"},
    #  "処理":["状態 S を、渡されなければ 0 で始める","各位置で S = gamma * S + k^T v を計算する","出力は q と S の積にする","最後の S を返す"],
    #  "引数":{"x":"（batch, T, d）の入力","S":"前の呼び出しの状態（batch, H, dk, dk）。None なら 0 から始める"},
    #  "戻り値":{"o":"（batch, H, T, dk）の保持の出力","S":"この系列の最後の状態（batch, H, dk, dk）"},"副作用":"なし","エラー":"なし"}
    def recurrent_with_state(self, x, S=None):
        B, T, _ = x.shape
        q = self._split(self.q(x)) / (self.dk ** 0.5)
        k = self._split(self.k(x))
        v = self._split(self.v(x))
        if S is None:
            S = torch.zeros(B, self.n_head, self.dk, self.dk, device=x.device, dtype=x.dtype)
        gamma = self.gamma.to(x.dtype).view(1, self.n_head, 1, 1)
        outs = []
        for t in range(T):
            kt = k[:, :, t].unsqueeze(-1)  # (B, H, dk, 1)
            vt = v[:, :, t].unsqueeze(-2)  # (B, H, 1, dk)
            S = gamma * S + kt @ vt  # (B, H, dk, dk)
            qt = q[:, :, t].unsqueeze(-2)  # (B, H, 1, dk)
            outs.append((qt @ S).squeeze(-2))  # (B, H, dk)
        return torch.stack(outs, dim=2), S  # (B, H, T, dk)

    # {"責務":{"forward":"保持の層を通す（並列形か再帰形を選ぶ。既定は並列形）。状態の受け渡しは forward_with_state に任せる"},
    #  "処理":["mode に応じて保持を計算する","ヘッドごとに正規化して結合し、ゲート swish を掛けて出力の射影を通す"],
    #  "引数":{"x":"（batch, T, d）の入力","mode":"\"parallel\" か \"recurrent\""},"戻り値":{"y":"（batch, T, d）の出力"},
    #  "副作用":"なし","エラー":{"ValueError":"mode が parallel と recurrent 以外の時"}}
    def forward(self, x, mode="parallel"):
        if mode == "parallel":
            o = self.parallel(x)
        elif mode == "recurrent":
            o = self.recurrent(x)
        else:
            raise ValueError("mode は parallel か recurrent を指定してください")
        return self._finish(x, o)

    # {"責務":{"_finish":"保持の出力を正規化・ゲートで整え、出力の射影を通す（forward と forward_with_state で共有）"},
    #  "引数":{"x":"（batch, T, d）の入力","o":"（batch, H, T, dk）の保持の出力"},"戻り値":{"y":"（batch, T, d）の出力"},"副作用":"なし","エラー":"なし"}
    def _finish(self, x, o):
        o = self.norm(o).transpose(1, 2).reshape(x.shape[0], x.shape[1], self.d)  # (B, T, d)
        gate = F.silu(self.g(x))
        return self.out(gate * o)

    # {"責務":{"forward_with_state":"再帰形で保持の層を通し、続きの系列のために最後の状態 S も返す（状態を渡す経路は再帰形に限る）"},
    #  "処理":["再帰形で保持を計算し、状態 S を受け渡す","正規化・ゲート・出力の射影は forward と同じ"],
    #  "引数":{"x":"（batch, T, d）の入力","state":"前の呼び出しの状態 S（batch, H, dk, dk）。None なら 0 から始める"},
    #  "戻り値":{"y":"（batch, T, d）の出力","new_state":"この系列の最後の状態 S"},"副作用":"なし","エラー":"なし"}
    def forward_with_state(self, x, state=None):
        o, S = self.recurrent_with_state(x, state)
        return self._finish(x, o), S


# {"責務":{"RetNetBlock":"保持の層と、位置ごとの MLP を残差つきで重ねた一層"},"フィールド":{"norm1":"保持の前の正規化","ret":"保持の層","norm2":"MLP の前の正規化","mlp":"位置ごとの 2 層の MLP"}}
class RetNetBlock(nn.Module):
    # {"責務":{"__init__":"正規化・保持・MLP を作る"},"引数":{"d":"チャンネル数","n_head":"ヘッドの数"},"戻り値":"なし","副作用":"なし","エラー":"なし"}
    def __init__(self, d, n_head):
        super().__init__()
        self.norm1 = nn.LayerNorm(d)
        self.ret = RetentionLayer(d, n_head)
        self.norm2 = nn.LayerNorm(d)
        self.mlp = nn.Sequential(nn.Linear(d, 4 * d), nn.GELU(), nn.Linear(4 * d, d))

    # {"責務":{"forward":"保持と MLP を残差つきで通す（並列形）"},"引数":{"h":"（batch, T, d）"},"戻り値":{"h":"（batch, T, d）"},"副作用":"なし","エラー":"なし"}
    def forward(self, h):
        out, _ = self.forward_with_state(h)
        return out

    # {"責務":{"forward_with_state":"保持と MLP を残差つきで通し（再帰形）、続きの系列のための状態 S も返す"},"処理":["保持の層を、前の状態 S を使って再帰形で通す","残差で足し、位置ごとの MLP を通す"],"引数":{"h":"（batch, T, d）","state":"前の呼び出しの状態 S。None なら 0 から始める"},"戻り値":{"h":"（batch, T, d）","new_state":"この系列の最後の状態 S"},"副作用":"なし","エラー":"なし"}
    def forward_with_state(self, h, state=None):
        mixed, S = self.ret.forward_with_state(self.norm1(h), state)
        h = h + mixed
        return h + self.mlp(self.norm2(h)), S


# {"責務":{"RetNetLM":"RetNet の保持の層を重ねた言語モデル（Transformer 以外の、減衰つきの再帰と並列の両立による系列モデル）"},"フィールド":{"tok":"埋め込み","blocks":"保持の層の列","norm":"最後の正規化","head":"出力層"},"補足":["学習・保存・生成は trainer の既存の経路（forward で窓ごとに計算）を使う"]}
class RetNetLM(nn.Module):
    # {"責務":{"__init__":"層を作る"},"引数":{"d":"埋め込みと隠れ層の次元","layers":"保持の層の数","vocab":"語彙の数","n_head":"ヘッドの数"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"layers が 1 より小さい時、または d が n_head で割り切れない時"}}
    def __init__(self, d, layers, vocab=VOCAB, n_head=2):
        super().__init__()
        if layers < 1:
            raise ValueError("layers は 1 以上で指定してください")
        self.tok = nn.Embedding(vocab, d)
        self.blocks = nn.ModuleList(RetNetBlock(d, n_head) for _ in range(layers))
        self.norm = nn.LayerNorm(d)
        self.head = nn.Linear(d, vocab)

    # {"責務":{"forward":"語彙の列から、各位置の次の語彙の予測（ロジット）を出す。状態の受け渡しは forward_with_state に任せる"},"引数":{"x":"語彙の番号（batch, T）"},"戻り値":{"logits":"（batch, T, vocab）"},"副作用":"なし","エラー":"なし"}
    def forward(self, x):
        logits, _ = self.forward_with_state(x)
        return logits

    # {"責務":{"forward_with_state":"語彙の列から予測を出し（再帰形）、続きの系列を同じ状態から計算できるように各層の状態も返す"},"処理":["埋め込みを作る","各層を、前の呼び出しの状態 S を使って再帰形で通す","正規化と語彙の線形層を通す","各層の最後の状態 S をリストで返す"],"引数":{"x":"語彙の番号（batch, T）","state":"前の呼び出しが返した各層の状態のリスト。None なら系列の先頭から始める"},"戻り値":{"logits":"（batch, T, vocab）","new_state":"各層の状態 S のリスト"},"副作用":"なし","エラー":"なし"}
    def forward_with_state(self, x, state=None):
        h = self.tok(x)
        new_state = []
        for i, blk in enumerate(self.blocks):
            h, S = blk.forward_with_state(h, None if state is None else state[i])
            new_state.append(S)
        return self.head(self.norm(h)), new_state
