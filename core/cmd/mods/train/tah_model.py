#!/usr/bin/env python3
# TAH の言語モデル本体。埋め込み、M・W・G の層の列、出力の射影を組み合わせ、次のトークン予測の損失を求める。外部への通信やファイル I/O はしない。
# 判断: 各層は前正規化（pre-norm）の残差とし、x = x + mixer(norm(x)) の後に x = x + ffn(norm(x)) をかける
# 判断: RMSNorm は自前で書き、eps は 1e-6、重み（スケール）は 1 で初期化する
# 判断: FFN は dim → 4·dim → dim の線形層、間に GELU を置く。線形層は bias を付けない
# 判断: 出力の射影は bias を付けず、埋め込みとは重みを共有しない
# 判断: 損失は位置 t の予測を位置 t+1 のトークンと比べる。長さ 1 以下の系列は予測が無いので ValueError にする
# 判断: 既定の window は 16（設計書に具体値が無いため。引数 window で変えられる）
# 判断: token_ids は長整数（torch.long）の二次元テンソルだけを受け付ける。bool の vocab・dim などは整数として扱わない

import torch
import torch.nn as nn
import torch.nn.functional as F

from tah_delta_layer import TahDeltaLayer
from tah_global_attention import TahGlobalAttention
from tah_layer_pattern import parse_pattern
from tah_window_attention import TahWindowAttention


# {"責務":{"_is_int":"値が整数か調べる（bool は整数として扱わない）"},
#  "引数":{"value":"調べる値"},
#  "戻り値":"整数なら True、そうでなければ False"}
def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


# {"責務":{"_check_positive_int":"引数が 1 以上の整数（bool は除く）であることを確かめる"},
#  "引数":{"name":"エラー文に出す引数名","value":"確かめる値"},
#  "戻り値":"なし（不正なら ValueError を送出する）",
#  "エラー":"value が 1 以上の整数でないときは ValueError"}
def _check_positive_int(name, value):
    if not _is_int(value) or value < 1:
        raise ValueError(f"{name} は 1 以上の整数で指定してください")


# {"責務":{"RMSNorm":"二乗平均の平方根で割る正規化（平均を引かず、スケールだけを学習する）"},
#  "処理":["末尾の次元の二乗平均を求める","平方根の逆数を掛けて大きさをそろえる","学習可能なスケールを掛ける"],
#  "引数":{"dim":"正規化する末尾の次元"},
#  "戻り値":"forward は入力と同じ形の出力",
#  "フィールド":{"weight":"末尾の次元ごとのスケール（1 で初期化）","eps":"0 除算を防ぐ小さい値（1e-6）"},
#  "副作用":"なし",
#  "エラー":"dim が 1 以上の整数でないときは ValueError",
#  "補足":["入力の形は (batch, length, dim) を想定する"]}
class RMSNorm(nn.Module):
    # 初期化: スケールを 1 で作り、次元を確かめる
    def __init__(self, dim):
        super().__init__()
        _check_positive_int("dim", dim)
        self.dim = dim
        self.eps = 1e-6
        self.weight = nn.Parameter(torch.ones(dim))

    # {"責務":{"forward":"末尾の次元を二乗平均の平方根で正規化し、スケールを掛ける"},
    #  "処理":["二乗平均を求める","逆平方根を掛ける","スケールを掛ける"],
    #  "引数":{"x":"(batch, length, dim) の入力テンソル"},
    #  "戻り値":"入力と同じ形の出力テンソル",
    #  "副作用":"なし",
    #  "エラー":"末尾の次元が dim と違うときは ValueError"}
    def forward(self, x):
        if x.shape[-1] != self.dim:
            raise ValueError("x の末尾の次元は dim と同じにしてください")
        ms = x.pow(2).mean(dim=-1, keepdim=True)
        return x * torch.rsqrt(ms + self.eps) * self.weight


# {"責務":{"_FeedForward":"位置ごとの二層の FFN（dim → 4·dim → dim、間に GELU）を計算する"},
#  "処理":["線形層で 4·dim に広げる","GELU をかける","線形層で dim に戻す"],
#  "引数":{"dim":"入力と出力の次元"},
#  "戻り値":"forward は入力と同じ形の出力",
#  "フィールド":{"up":"dim → 4·dim の線形層","down":"4·dim → dim の線形層"},
#  "副作用":"なし",
#  "エラー":"dim が 1 以上の整数でないときは ValueError"}
class _FeedForward(nn.Module):
    # 初期化: 二つの線形層を作る
    def __init__(self, dim):
        super().__init__()
        _check_positive_int("dim", dim)
        self.up = nn.Linear(dim, 4 * dim, bias=False)
        self.down = nn.Linear(4 * dim, dim, bias=False)

    # {"責務":{"forward":"位置ごとに FFN を適用する"},
    #  "引数":{"x":"(batch, length, dim) の入力テンソル"},
    #  "戻り値":"入力と同じ形の出力テンソル",
    #  "副作用":"なし",
    #  "エラー":"末尾の次元が違うときは線形層が RuntimeError を送出する"}
    def forward(self, x):
        return self.down(F.gelu(self.up(x)))


# {"責務":{"_make_mixer":"層の種類（M・W・G）に応じた注意または記憶の層を作る"},
#  "処理":["M なら TahDeltaLayer、W なら TahWindowAttention、G なら TahGlobalAttention を作る","種類が三つのどれでもなければ ValueError"],
#  "引数":{"kind":"層の種類 M・W・G","dim":"入力と出力の次元","heads":"ヘッド数","head_dim":"ヘッドの次元","window":"W の窓の大きさ"},
#  "戻り値":"作った層の nn.Module",
#  "副作用":"なし",
#  "エラー":"kind が M・W・G 以外のときは ValueError。dim・heads・head_dim・window が不正なときは各層が ValueError を送出する"}
def _make_mixer(kind, dim, heads, head_dim, window):
    if kind == "M":
        return TahDeltaLayer(dim, heads, head_dim)
    if kind == "W":
        return TahWindowAttention(dim, heads, head_dim, window)
    if kind == "G":
        return TahGlobalAttention(dim, heads, head_dim)
    raise ValueError("層の種類は M・W・G のどれかで指定してください")


# {"責務":{"_TahBlock":"一つの層（正規化・注意または記憶・残差・正規化・FFN・残差）を計算する"},
#  "処理":["入力を正規化して混合層（M・W・G）に通し、残差で足す","その出力を正規化して FFN に通し、残差で足す"],
#  "引数":{"kind":"層の種類 M・W・G","dim":"入力と出力の次元","heads":"ヘッド数","head_dim":"ヘッドの次元","window":"W の窓の大きさ"},
#  "戻り値":"forward は入力と同じ形の出力",
#  "フィールド":{"norm1":"混合層の前の正規化","mixer":"M・W・G のいずれかの層","norm2":"FFN の前の正規化","ffn":"位置ごとの FFN"},
#  "副作用":"なし",
#  "エラー":"引数が不正なときは各部品が ValueError を送出する"}
class _TahBlock(nn.Module):
    # 初期化: 正規化・混合層・FFN を作る
    def __init__(self, kind, dim, heads, head_dim, window):
        super().__init__()
        self.kind = kind
        self.norm1 = RMSNorm(dim)
        self.mixer = _make_mixer(kind, dim, heads, head_dim, window)
        self.norm2 = RMSNorm(dim)
        self.ffn = _FeedForward(dim)

    # {"責務":{"forward":"一つの層を入力の系列に適用する"},
    #  "処理":["混合層を残差で足す","FFN を残差で足す"],
    #  "引数":{"x":"(batch, length, dim) の入力テンソル"},
    #  "戻り値":"入力と同じ形の出力テンソル",
    #  "副作用":"なし",
    #  "エラー":"入力の形が合わないときは各部品が ValueError を送出する"}
    def forward(self, x):
        x = x + self.mixer(self.norm1(x))
        x = x + self.ffn(self.norm2(x))
        return x


# {"責務":{"TahLM":"TAH の言語モデル本体（埋め込み、層の列、出力の射影）"},
#  "処理":["配置の文字列を解析して層の種類の列を得る","埋め込み（vocab → dim）を作る","配置の順に層を積む","最後に正規化と出力の射影（dim → vocab）をかける"],
#  "引数":{"vocab":"語彙の大きさ（1 以上の整数）","dim":"モデルの次元（1 以上の整数）","heads":"ヘッド数（1 以上の整数）","head_dim":"ヘッドの次元（1 以上の整数）","pattern":"層の配置の文字列（例 \"MMMW MMMG\"）","window":"W の窓の大きさ（既定 16）"},
#  "戻り値":"forward は (batch, length, vocab) の logits。loss はスカラーの損失。num_parameters は学習可能なパラメータ数",
#  "フィールド":{"embed":"埋め込み層","layers":"層の列（ModuleList）","kinds":"層の種類 M・W・G の列","norm":"最後の正規化","head":"出力の射影"},
#  "副作用":"なし（状態は保持しない。forward ごとに記憶層の状態を 0 から作る）",
#  "エラー":"vocab・dim・heads・head_dim が 1 以上の整数でないときは ValueError。pattern が不正なときは parse_pattern が TypeError または ValueError を送出する",
#  "補足":["配置の文字は parse_pattern で解析し、M・W・G の順のまま層を作る","token_ids の値は 0 以上 vocab 未満でなければならない"]}
class TahLM(nn.Module):
    # 初期化: 配置を解析し、埋め込み・層・出力の射影を作る
    def __init__(self, vocab, dim, heads, head_dim, pattern, window=16):
        super().__init__()
        _check_positive_int("vocab", vocab)
        _check_positive_int("dim", dim)
        _check_positive_int("heads", heads)
        _check_positive_int("head_dim", head_dim)
        self.vocab = vocab
        self.dim = dim

        # 配置の文字列を解析し、層の種類の列を得る
        spec = parse_pattern(pattern)
        self.kinds = spec["layers"]

        self.embed = nn.Embedding(vocab, dim)
        self.layers = nn.ModuleList(
            [_TahBlock(kind, dim, heads, head_dim, window) for kind in self.kinds]
        )
        self.norm = RMSNorm(dim)
        self.head = nn.Linear(dim, vocab, bias=False)

    # {"責務":{"_check_token_ids":"token_ids が長整数の二次元テンソルで、値が語彙の範囲にあるか確かめる"},
    #  "処理":["テンソルか、二次元か、長整数かを確かめる","空でなければ値の最小と最大を調べ、0 以上 vocab 未満か確かめる"],
    #  "引数":{"token_ids":"確かめるトークン ID のテンソル","vocab":"語彙の大きさ"},
    #  "戻り値":"なし（不正なら ValueError を送出する）",
    #  "副作用":"なし",
    #  "エラー":"テンソルでない、二次元でない、長整数でない、または値が範囲外のときは ValueError"}
    def _check_token_ids(self, token_ids):
        if not isinstance(token_ids, torch.Tensor):
            raise ValueError("token_ids はテンソルで指定してください")
        if token_ids.dim() != 2:
            raise ValueError("token_ids は (batch, length) の形で指定してください")
        if token_ids.dtype != torch.long:
            raise ValueError("token_ids は長整数（torch.long）で指定してください")
        if token_ids.numel() == 0:
            return
        lo = int(token_ids.min())
        hi = int(token_ids.max())
        if lo < 0 or hi >= self.vocab:
            raise ValueError(f"token_ids の値は 0 以上 {self.vocab} 未満にしてください")

    # {"責務":{"forward":"トークン ID の系列から次のトークンの logits を求める"},
    #  "処理":["token_ids の形と値を確かめる","埋め込みをかける","配置の順に各層を通す","正規化をかけ、出力の射影で vocab 個の logits にする"],
    #  "引数":{"token_ids":"(batch, length) の長整数テンソル"},
    #  "戻り値":"(batch, length, vocab) の logits テンソル",
    #  "副作用":"なし",
    #  "エラー":"token_ids が不正なときは ValueError"}
    def forward(self, token_ids):
        self._check_token_ids(token_ids)
        x = self.embed(token_ids)
        for layer in self.layers:
            x = layer(x)
        x = self.norm(x)
        return self.head(x)

    # {"責務":{"loss":"次のトークン予測の交差エントロピー（平均）を求める"},
    #  "処理":["forward で logits を求める","位置 t の logits と位置 t+1 のトークンを対応させる","交差エントロピーを平均して返す"],
    #  "引数":{"token_ids":"(batch, length) の長整数テンソル。length は 2 以上"},
    #  "戻り値":"スカラーのテンソル（損失の平均）",
    #  "副作用":"なし",
    #  "エラー":"token_ids が不正なとき、または length が 2 未満のときは ValueError"}
    def loss(self, token_ids):
        if isinstance(token_ids, torch.Tensor) and token_ids.dim() == 2 and token_ids.shape[1] < 2:
            raise ValueError("損失を求めるには length は 2 以上にしてください")
        logits = self.forward(token_ids)
        # 位置 t の予測は位置 t+1 のトークンと比べる
        pred = logits[:, :-1, :].reshape(-1, self.vocab)
        target = token_ids[:, 1:].reshape(-1)
        return F.cross_entropy(pred, target)

    # {"責務":{"num_parameters":"学習可能なパラメータの総数を数える"},
    #  "処理":["全パラメータを見る","requires_grad が真のものの要素数を足す"],
    #  "引数":"なし",
    #  "戻り値":"学習可能なパラメータ数（正の整数）",
    #  "副作用":"なし",
    #  "エラー":"なし"}
    def num_parameters(self):
        return sum(p.numel() for p in self.parameters() if p.requires_grad)
