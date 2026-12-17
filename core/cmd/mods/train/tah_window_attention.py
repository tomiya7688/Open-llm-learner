#!/usr/bin/env python3
# TAH の窓付き注意（因果的・softmax）の torch 参照実装。直近 window 個の位置だけを見る。
# 判断: スコアの尺度は 1/sqrt(head_dim)（標準のスケーリング）とする
# 判断: 窓の外と未来の位置は -inf でマスクし、softmax の重みを 0 にする
# 判断: q・k・v・出力の射影は bias を付けない（TahGlobalAttention と同じ名前・形にして重みを共有できるようにする）
# 判断: 位置 t の窓は max(0, t−window+1) から t まで（設計書の定義どおり）

import torch
import torch.nn as nn


# {"責務":{"_check_window":"窓の大きさが 1 以上の整数（bool は除く）であることを確かめる"},
#  "引数":{"window":"確かめる窓の大きさ"},
#  "戻り値":"なし（不正なら ValueError を送出する）",
#  "エラー":"window が 1 以上の整数でないときは ValueError"}
def _check_window(window):
    if isinstance(window, bool) or not isinstance(window, int) or window < 1:
        raise ValueError("window は 1 以上の整数で指定してください")


# {"責務":{"_window_mask":"因果的な窓のマスクを作る"},
#  "処理":["位置 i と j の行列を作る","j が i 以下で、かつ i − window < j の要素だけ True にする"],
#  "引数":{"length":"系列の長さ","window":"窓の大きさ","device":"作るテンソルの置き場所"},
#  "戻り値":"(length, length) の真偽値テンソル。True は見てよい位置"}
def _window_mask(length, window, device):
    i = torch.arange(length, device=device)[:, None]
    j = torch.arange(length, device=device)[None, :]
    return (j <= i) & (j > i - window)


# {"責務":{"TahWindowAttention":"直近 window 個の位置だけを見る因果的な注意を計算する"},
#  "処理":["q・k・v を射影してヘッドに分ける","スコアを尺度で割り、窓の外と未来を -inf にする","softmax で重みを作り、v の重み付き和を取る","ヘッドを戻し、出力の射影をかける"],
#  "引数":{"dim":"入力と出力の次元","heads":"ヘッド数","head_dim":"ヘッドの次元","window":"窓の大きさ（1 以上の整数）"},
#  "戻り値":"forward は (batch, length, dim) の出力",
#  "フィールド":{"q_proj":"q の射影","k_proj":"k の射影","v_proj":"v の射影","o_proj":"出力の射影","window":"窓の大きさ"},
#  "副作用":"なし",
#  "エラー":"window が 1 以上の整数でないとき、または dim・heads・head_dim が不正なとき ValueError。入力が (batch, length, dim) でないときも ValueError",
#  "補足":["window が系列の長さ以上のときは、通常の因果注意と同じ出力になる"]}
class TahWindowAttention(nn.Module):
    # 初期化: 射影の層を作り、窓の大きさを確かめる
    def __init__(self, dim, heads, head_dim, window):
        super().__init__()
        for name, value in (("dim", dim), ("heads", heads), ("head_dim", head_dim)):
            if isinstance(value, bool) or not isinstance(value, int) or value < 1:
                raise ValueError(f"{name} は 1 以上の整数で指定してください")
        _check_window(window)
        self.dim = dim
        self.heads = heads
        self.head_dim = head_dim
        self.window = window
        inner = heads * head_dim
        self.q_proj = nn.Linear(dim, inner, bias=False)
        self.k_proj = nn.Linear(dim, inner, bias=False)
        self.v_proj = nn.Linear(dim, inner, bias=False)
        self.o_proj = nn.Linear(inner, dim, bias=False)

    # {"責務":{"forward":"窓付きの因果注意を入力の系列に適用する"},
    #  "処理":["入力の形を確かめる","射影とヘッド分けをする","窓のマスクでスコアを隠し、softmax をかける","重みで v を集め、出力の射影をかける"],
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

        # (batch, heads, length, head_dim) に並べ替える
        q = self.q_proj(x).view(b, length, h, d).transpose(1, 2)
        k = self.k_proj(x).view(b, length, h, d).transpose(1, 2)
        v = self.v_proj(x).view(b, length, h, d).transpose(1, 2)

        scores = (q @ k.transpose(-2, -1)) / (d ** 0.5)
        mask = _window_mask(length, self.window, x.device)
        # 窓の外と未来は重みを 0 にする（各行は自分の位置を必ず含むので全部マスクされることはない）
        scores = scores.masked_fill(~mask, float("-inf"))
        attn = torch.softmax(scores, dim=-1)

        out = (attn @ v).transpose(1, 2).reshape(b, length, h * d)
        return self.o_proj(out)
