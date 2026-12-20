#!/usr/bin/env python3
# H-Net 風の言語モデル（動的な文字列分割と階層処理）。バイト列を固定の区切り文字で文字列のまとまりに分け、まとまりごとに主の層を回してから各バイトへ戻す。
# {"責務":{"module":"H-Net 風の階層モデルを作る。分割は固定の規則（区切り文字の直後で切る）の単純な版で、学習で境界を決めない"},"処理":["バイトごとに埋め込みと因果的な局所層を通す","区切り文字の直後を新しいまとまりの始まりにして、まとまりごとに平均で要約する","まとまりの列に因果的な Attention の層を重ねる","直前に完了したまとまりの出力を、そのまとまりの後ろのバイトへ戻して足す","バイトごとの層を通して語彙の予測を出す"],"補足":["区切り文字は DELIMITERS の固定の集合。学習可能な境界予測（論文の動的な分割）は持たない","まとまりの出力は一つ後ろのまとまりに使うので、未来のバイトは読まない（因果的）","vocab は 256 以上（バイトの番号を区切りの判定に使う）","torch のみを使う。Python の時間方向のループは生成の時だけ"]}
import torch
import torch.nn as nn
import torch.nn.functional as F

VOCAB = 256  # trainer.VOCAB と同じ既定の語彙の大きさ（単独で読めるように重複して持つ）
# 区切り文字（バイト）。空白・改行・タブ・句読点。この直後で新しいまとまりを始める
DELIMITERS = b" \n\t.,!?;:"
CONV_K = 4  # 局所の因果的な畳み込みの幅


# {"責務":{"boundary_chunk_ids":"バイト列の各位置が、何番目のまとまりに属するかを固定の規則で決める"},"処理":["区切り文字の表を作る","各位置の直前が区切り文字なら、その位置で新しいまとまりが始まる（先頭は必ず始まり）","始まりの累積数から 0 始まりの番号を作る"],"引数":{"x":"（B, T）の整数のバイト列（0 から 255）"},"戻り値":{"cid":"（B, T）の整数。各位置のまとまりの番号（0 から）"},"副作用":"なし","エラー":"なし"}
def boundary_chunk_ids(x):
    # 区切り文字の表（256 要素）を作り、位置ごとの真偽を得る
    table = torch.zeros(256, dtype=torch.bool, device=x.device)
    table[torch.tensor(list(DELIMITERS), dtype=torch.long, device=x.device)] = True
    is_delim = table[x]
    # 位置 t が始まりかどうか：先頭は必ず始まり、それ以外は直前の位置が区切り文字なら始まり
    starts = torch.zeros_like(x, dtype=torch.long)
    starts[:, 0] = 1
    starts[:, 1:] = is_delim[:, :-1].long()
    return torch.cumsum(starts, dim=1) - 1


# {"責務":{"CausalSelfAttention":"まとまりの列に対する因果的な Attention（前のまとまりだけを見る）"},"フィールド":{"n_head":"ヘッドの数","qkv":"鍵・問い・値の射影","o_proj":"出力の射影"}}
class CausalSelfAttention(nn.Module):
    # {"責務":{"__init__":"射影を作る"},"引数":{"d":"チャネルの次元","n_head":"ヘッドの数（d を割り切る）"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"d が n_head で割り切れない時"}}
    def __init__(self, d, n_head):
        super().__init__()
        if n_head < 1 or d % n_head != 0:
            raise ValueError("d は n_head で割り切れる値にしてください")
        self.n_head = n_head
        self.qkv = nn.Linear(d, 3 * d, bias=False)
        self.o_proj = nn.Linear(d, d, bias=False)

    # {"責務":{"forward":"各位置が自分と前の位置だけを見て、混ぜた値を出す"},"処理":["射影を鍵・問い・値に分け、ヘッドごとに並べる","因果マスク付きの内積 Attention で混ぜる","ヘッドを戻して出力の射影に通す"],"引数":{"h":"（B, C, d）の入力"},"戻り値":{"y":"（B, C, d）の出力"},"副作用":"なし","エラー":"なし"}
    def forward(self, h):
        B, C, d = h.shape
        q, k, v = self.qkv(h).chunk(3, dim=-1)
        dh = d // self.n_head
        q = q.view(B, C, self.n_head, dh).transpose(1, 2)
        k = k.view(B, C, self.n_head, dh).transpose(1, 2)
        v = v.view(B, C, self.n_head, dh).transpose(1, 2)
        y = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        y = y.transpose(1, 2).reshape(B, C, d)
        return self.o_proj(y)


# {"責務":{"PreNormMLP":"正規化・二層の MLP・残差を一組にした層（バイト単位と主の層の両方で使う）"},"フィールド":{"ln":"正規化","fc1":"4 倍への射影","fc2":"元の幅への射影"}}
class PreNormMLP(nn.Module):
    # {"責務":{"__init__":"正規化と MLP を作る"},"引数":{"d":"チャネルの次元"},"戻り値":"なし","副作用":"なし","エラー":"なし"}
    def __init__(self, d):
        super().__init__()
        self.ln = nn.LayerNorm(d)
        self.fc1 = nn.Linear(d, 4 * d)
        self.fc2 = nn.Linear(4 * d, d)

    # {"責務":{"forward":"残差つきで MLP を通す"},"引数":{"h":"（B, T, d）"},"戻り値":{"h":"（B, T, d）"},"副作用":"なし","エラー":"なし"}
    def forward(self, h):
        return h + self.fc2(F.gelu(self.fc1(self.ln(h))))


# {"責務":{"HNetBlock":"主の層（まとまりの列）の一層。因果的な Attention と MLP を残差つきで重ねる"},"フィールド":{"ln":"Attention の前の正規化","attn":"因果的な Attention","mlp":"MLP"}}
class HNetBlock(nn.Module):
    # {"責務":{"__init__":"正規化・Attention・MLP を作る"},"引数":{"d":"チャネルの次元","n_head":"ヘッドの数"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"d が n_head で割り切れない時"}}
    def __init__(self, d, n_head):
        super().__init__()
        self.ln = nn.LayerNorm(d)
        self.attn = CausalSelfAttention(d, n_head)
        self.mlp = PreNormMLP(d)

    # {"責務":{"forward":"Attention と MLP を残差つきで通す"},"引数":{"h":"（B, C, d）"},"戻り値":{"h":"（B, C, d）"},"副作用":"なし","エラー":"なし"}
    def forward(self, h):
        h = h + self.attn(self.ln(h))
        return self.mlp(h)


# {"責務":{"HNetLM":"動的な文字列分割（固定の規則の版）と階層処理を持つ言語モデル。バイトの局所層・まとまりの主の層・バイトへの復元からなる"},"フィールド":{"tok":"バイトの埋め込み","conv":"局所の因果的な畳み込み","enc_mlp":"局所の MLP","main":"まとまりの列の主の層の列","main_norm":"主の層の最後の正規化","up_proj":"まとまりの出力をバイトの幅へ戻す射影","dec_mlp":"バイトごとの復元の MLP","norm":"最後の正規化","head":"出力層"}}
class HNetLM(nn.Module):
    # {"責務":{"__init__":"各層を作る"},"引数":{"d":"埋め込みと隠れ層の次元","layers":"主の層の数","n_head":"ヘッドの数","vocab":"語彙の数（256 以上）"},"戻り値":"なし","副作用":"なし","エラー":{"ValueError":"layers が 1 より小さい時、vocab が 256 より小さい時、または d が n_head で割り切れない時"}}
    def __init__(self, d, layers, n_head, vocab=VOCAB):
        super().__init__()
        if layers < 1:
            raise ValueError("layers は 1 以上で指定してください")
        if vocab < 256:
            raise ValueError("vocab は 256 以上にしてください（バイトの番号を区切りの判定に使う）")
        if n_head < 1 or d % n_head != 0:
            raise ValueError("d は n_head で割り切れる値にしてください")
        self.tok = nn.Embedding(vocab, d)
        self.conv = nn.Conv1d(d, d, kernel_size=CONV_K, groups=d)
        self.enc_mlp = PreNormMLP(d)
        self.main = nn.ModuleList(HNetBlock(d, n_head) for _ in range(layers))
        self.main_norm = nn.LayerNorm(d)
        self.up_proj = nn.Linear(d, d)
        self.dec_mlp = PreNormMLP(d)
        self.norm = nn.LayerNorm(d)
        self.head = nn.Linear(d, vocab)

    # {"責務":{"forward":"バイト列から、各位置の次のバイトの予測（ロジット）を出す。位置 t の出力は位置 t より後ろを読まない"},"処理":["埋め込みに因果的な畳み込みと MLP を足す","区切りの規則でまとまりの番号を作り、まとまりごとに平均で要約する","主の層をまとまりの列に通す","各まとまりの出力を一つ後ろのまとまりへずらし、そのまとまりのバイトへ足す","バイトごとの MLP と出力層を通す"],"引数":{"x":"語彙の番号（batch, T）。T は 1 以上"},"戻り値":{"logits":"（batch, T, vocab）"},"副作用":"なし","エラー":{"ValueError":"T が 0 の時"}}
    def forward(self, x):
        B, T = x.shape
        if T < 1:
            raise ValueError("系列の長さは 1 以上にしてください")
        d = self.tok.embedding_dim
        cid = boundary_chunk_ids(x)  # (B, T)
        h = self.tok(x)
        # 局所の因果的な畳み込み（左に詰め物をして未来を読まない）
        loc = self.conv(F.pad(h.transpose(1, 2), (CONV_K - 1, 0))).transpose(1, 2)
        h = h + loc
        h = self.enc_mlp(h)
        # まとまりごとの平均（まとまりの数は、この batch で一番多いもの）
        C = int(cid.max().item()) + 1
        idx = cid.unsqueeze(-1).expand(-1, -1, d)
        sums = h.new_zeros(B, C, d).scatter_add(1, idx, h)
        counts = h.new_zeros(B, C).scatter_add(1, cid, torch.ones_like(h[..., 0]))
        chunk = sums / counts.clamp(min=1.0).unsqueeze(-1)
        for blk in self.main:
            chunk = blk(chunk)
        chunk = self.main_norm(chunk)
        # 一つ後ろのまとまりへずらす（同じまとまりの中の未来の値を使わないため）
        shifted = F.pad(chunk, (0, 0, 1, 0))[:, :-1]
        up = torch.gather(shifted, 1, idx)
        h = h + self.up_proj(up)
        h = self.dec_mlp(h)
        return self.head(self.norm(h))

    # {"責務":{"generate":"プロンプトの後ろに、貪欲法（最大の確率の語）で n_new 個のバイトを足す"},"処理":["各ステップで全体を forward に通し、最後の位置のロジットの最大を取る","取った番号を系列の後ろに足す"],"引数":{"prompt":"語彙の番号の列（1, T）。T は 1 以上","n_new":"足すバイトの数（0 以上）"},"戻り値":{"seq":"（1, T + n_new）の語彙の番号"},"副作用":"なし","エラー":{"ValueError":"prompt の形が（1, T）でない時、または n_new が負の時"}}
    def generate(self, prompt, n_new):
        if prompt.dim() != 2 or prompt.shape[0] != 1:
            raise ValueError("prompt は（1, T）の形にしてください")
        if n_new < 0:
            raise ValueError("n_new は 0 以上にしてください")
        seq = prompt
        with torch.no_grad():
            for _ in range(n_new):
                nxt = self(seq)[:, -1].argmax(dim=-1, keepdim=True)
                seq = torch.cat([seq, nxt], dim=1)
        return seq
