#!/usr/bin/env python3
# TAH の記憶層（delta 則の線形注意）の torch 参照実装。速さより正しさを優先し、時間方向は素直なループで回す。
# 判断: β は β 用の線形射影の出力に sigmoid をかけて 0〜1 にし、ヘッドごとに 1 つ作る
# 判断: k の L2 正規化は F.normalize（eps=1e-6）を使う
# 判断: q・k・v の射影と出力の射影は bias を付けず、β の射影だけ bias を付ける
# 判断: 状態 S は各 forward の中で 0 から始め、時刻 t の出力は時刻 t の更新後の S で作る（自分の入力を含む）
# 判断: 出力の射影は heads × head_dim から dim へ戻す線形層にする

import torch
import torch.nn as nn
import torch.nn.functional as F


# {"責務":{"_check_positive_int":"引数が 1 以上の整数（bool は除く）であることを確かめる"},
#  "引数":{"name":"エラー文に出す引数名","value":"確かめる値"},
#  "戻り値":"なし（不正なら ValueError を送出する）",
#  "エラー":"value が 1 以上の整数でないときは ValueError"}
def _check_positive_int(name, value):
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"{name} は 1 以上の整数で指定してください")


# {"責務":{"TahDeltaLayer":"delta 則の線形注意を、時間方向のループで計算する記憶層"},
#  "処理":["q・k・v・β を線形射影で作る","k を L2 正規化する","各時刻で S = S + β_t (v_t − S k_t) k_tᵀ を更新する","S q_t を出力として集め、出力の射影で dim に戻す"],
#  "引数":{"dim":"入力と出力の次元","heads":"ヘッド数","head_dim":"ヘッドの次元"},
#  "戻り値":"forward は (batch, length, dim) の出力",
#  "フィールド":{"q_proj":"q の射影","k_proj":"k の射影","v_proj":"v の射影","beta_proj":"β の射影（ヘッドごとに 1 つ）","o_proj":"出力の射影"},
#  "副作用":"なし（状態は forward の中だけで持ち、外部に保持しない）",
#  "エラー":"dim・heads・head_dim が 1 以上の整数でないときは ValueError。入力が (batch, length, dim) でないときも ValueError",
#  "補足":["因果的: 時刻 t の出力は時刻 t 以前の入力だけに依る","状態の形は (batch, heads, head_dim, head_dim) で文脈長に依らない"]}
class TahDeltaLayer(nn.Module):
    # 初期化: 射影の層を作り、形の値を確かめる
    def __init__(self, dim, heads, head_dim):
        super().__init__()
        _check_positive_int("dim", dim)
        _check_positive_int("heads", heads)
        _check_positive_int("head_dim", head_dim)
        self.dim = dim
        self.heads = heads
        self.head_dim = head_dim
        inner = heads * head_dim
        self.q_proj = nn.Linear(dim, inner, bias=False)
        self.k_proj = nn.Linear(dim, inner, bias=False)
        self.v_proj = nn.Linear(dim, inner, bias=False)
        self.beta_proj = nn.Linear(dim, heads, bias=True)
        self.o_proj = nn.Linear(inner, dim, bias=False)

    # {"責務":{"forward":"入力の系列に delta 則の線形注意を適用する"},
    #  "処理":["入力の形を確かめる","射影で q・k・v・β を作り、ヘッドに分ける","k を L2 正規化する","時刻ごとに S を更新し、S q_t を集める","集めた出力を一つの系列にまとめ、出力の射影をかける"],
    #  "引数":{"x":"(batch, length, dim) の入力テンソル"},
    #  "戻り値":"(batch, length, dim) の出力テンソル",
    #  "エラー":"x が 3 次元でない、または末尾の次元が dim と違うときは ValueError"}
    def forward(self, x):
        if x.dim() != 3 or x.shape[-1] != self.dim:
            raise ValueError("x は (batch, length, dim) の形で指定してください")
        b, length, _ = x.shape
        h, d = self.heads, self.head_dim
        if length == 0:
            return x.new_zeros(b, 0, self.dim)

        q = self.q_proj(x).view(b, length, h, d)
        k = F.normalize(self.k_proj(x).view(b, length, h, d), dim=-1, eps=1e-6)
        v = self.v_proj(x).view(b, length, h, d)
        beta = torch.sigmoid(self.beta_proj(x))  # (b, length, h)

        # 状態 S[i, j] は（値の次元 i、鍵の次元 j）
        state = x.new_zeros(b, h, d, d)
        outs = []
        for t in range(length):
            kt = k[:, t]
            vt = v[:, t]
            qt = q[:, t]
            bt = beta[:, t]
            # 現在の S で鍵 k_t に対する予測を作り、値との差（誤差）を求める
            sk = torch.einsum("bhij,bhj->bhi", state, kt)
            err = vt - sk
            # 誤差を鍵の方向に書き込む（β で重みを掛ける）
            state = state + bt[..., None, None] * err[..., :, None] * kt[..., None, :]
            # 更新後の S で問い合わせ q_t に答える
            ot = torch.einsum("bhij,bhj->bhi", state, qt)
            outs.append(ot)

        o = torch.stack(outs, dim=1).reshape(b, length, h * d)
        return self.o_proj(o)
