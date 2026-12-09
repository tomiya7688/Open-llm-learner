# BPE の符号化の高速版。統合の規則を順に当てる結果を、双方向の連結リストと位置の索引で求める（結果は encode_bpe と同じ）。
# {"責務":{"encode_seq_fast":"一つの区切り（チャンク）のバイトの列を、統合の規則の順に、左から重ならないように統合して番号の列にする"},
#  "処理":["各バイトを連結リストの節にし、隣り合う対の位置を索引に入れる","規則を順に、その対の位置を左から見て、まだ有効な節だけを統合する","統合のたびに、前後の新しい対を索引に足す"],
#  "引数":{"seq":"バイトの番号の列","merges":"統合の規則（対の列）"},
#  "戻り値":{"ids":"語彙の番号の列"},
#  "副作用":{"ファイル":"なし"}}
from collections import defaultdict

BYTE_VOCAB = 256  # 初めの語彙の大きさ（バイト）


def encode_seq_fast(seq, merges):
    # {"責務":{"encode_seq_fast":"バイトの列を、規則の順に統合した番号の列にする（encode_bpe と同じ結果）"},"引数":{"seq":"バイトの番号の列","merges":"統合の規則"},"戻り値":"番号の列"}
    n = len(seq)
    if n == 0:
        return []
    val = list(seq)
    nxt = list(range(1, n + 1))  # 次の節（末尾は n）
    prv = list(range(-1, n - 1))  # 前の節（先頭は -1）
    alive = [True] * n
    index = defaultdict(set)  # 対 -> その対の左の節の位置
    for i in range(n - 1):
        index[(val[i], val[i + 1])].add(i)
    for r, (a, b) in enumerate(merges):
        new = BYTE_VOCAB + r
        positions = index.pop((a, b), None)
        if not positions:
            continue
        for i in sorted(positions):
            # 消えた節や、対が変わった節は飛ばす（左から重ならないようにする）
            if not alive[i] or val[i] != a:
                continue
            j = nxt[i]
            if j >= n or not alive[j] or val[j] != b:
                continue
            # i と j を一つの節にまとめ、j を消す
            val[i] = new
            alive[j] = False
            nxt[i] = nxt[j]
            if nxt[j] < n:
                prv[nxt[j]] = i
            if nxt[i] < n:
                index[(new, val[nxt[i]])].add(i)
            p = prv[i]
            if p >= 0:
                index[(val[p], new)].add(p)
    return [val[i] for i in range(n) if alive[i]]
