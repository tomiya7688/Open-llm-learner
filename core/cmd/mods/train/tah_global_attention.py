#!/usr/bin/env python3
# TAH の全体注意（通常の因果注意。上三角をマスクする softmax 注意）の torch 参照実装。
# 判断: スコアの尺度は 1/sqrt(head_dim)（標準のスケーリング）とする
# 判断: 未来の位置は -inf でマスクする（上三角）
# 判断: q・k・v・出力の射影は bias を付けず、TahWindowAttention と同じ名前・形にする（重みを共有して比較できるようにする）

import torch
import torch.nn as nn


# {"責務":{"TahGlobalAttention":"文脈全体を見る因果的な注意（上三角をマスク）を計算する"},
#  "処理":["q・k・v を射影してヘッドに分ける","スコアを尺度で割り、未来の位置を -inf にする","softmax で重みを作り、v の重み付き和を取る","ヘッドを戻し、出力の射影をかける"],
#  "引数":{"dim":"入力と出力の次元","heads":"ヘッド数","head_dim":"ヘッドの次元"},
#  "戻り値":"forward は (batch, length, dim) の出力",
#  "フィールド":{"q_proj":"q の射影","k_proj":"k の射影","v_proj":"v の射影","o_proj":"出力の射影"},
#  "副作用":"なし",
#  "エラー":"dim・heads・head_dim が 1 以上の整数でないとき ValueError。入力が (batch, length, dim) でないときも ValueError",
#  "補足":["位置 t は位置 0 から t までを見る（TahWindowAttention で window を系列の長さ以上にした場合と同じ出力）"]}
class TahGlobalAttention(nn.Module):
    # 初期化: 射影の層を作り、形の値を確かめる
    def __init__(self, dim, heads, head_dim):
        super().__init__()
        for name, value in (("dim", dim), ("heads", heads), ("head_dim", head_dim)):
            if isinstance(value, bool) or not isinstance(value, int) or value < 1:
                raise ValueError(f"{name} は 1 以上の整数で指定してください")
        self.dim = dim
        self.heads = heads
        self.head_dim = head_dim
        inner = heads * head_dim
        self.q_proj = nn.Linear(dim, inner, bias=False)
        self.k_proj = nn.Linear(dim, inner, bias=False)
        self.v_proj = nn.Linear(dim, inner, bias=False)
        self.o_proj = nn.Linear(inner, dim, bias=False)

    # {"責務":{"forward":"因果的な全体注意を入力の系列に適用する"},
    #  "処理":["入力の形を確かめる","射影とヘッド分けをする","上三角をマスクしてスコアを隠し、softmax をかける","重みで v を集め、出力の射影をかける"],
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

        q = self.q_proj(x).view(b, length, h, d).transpose(1, 2)
        k = self.k_proj(x).view(b, length, h, d).transpose(1, 2)
        v = self.v_proj(x).view(b, length, h, d).transpose(1, 2)

        scores = (q @ k.transpose(-2, -1)) / (d ** 0.5)
        # 上三角（未来の位置）を -inf にする
        causal = torch.ones(length, length, dtype=torch.bool, device=x.device).tril()
        scores = scores.masked_fill(~causal, float("-inf"))
        attn = torch.softmax(scores, dim=-1)

        out = (attn @ v).transpose(1, 2).reshape(b, length, h * d)
        return self.o_proj(out)
