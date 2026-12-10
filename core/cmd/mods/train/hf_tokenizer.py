# HF の BPE の tokenizer.json を読み、文字列を ID の列にする（U307）。バイトフォールバック（<0xXX>）に対応する。
# {"責務":{"module":"HF の BPE（vocab と merges）を読み、文字列の符号化と復号を行う。未知の文字はバイトの ID に分ける"}}
import heapq
import json
import os
import re

from trainer import InputError

# 語の中の <0xXX>（バイト）か、それ以外の一文字に分ける
_PIECE = re.compile(r"<0x([0-9A-Fa-f]{2})>|(.)", re.DOTALL)


class HFTokenizer:
    # {"責務":{"HFTokenizer":"HF の BPE の語彙と統合の規則を持ち、符号化と復号を行う"},
    #  "フィールド":{"vocab":"語 → ID","inv":"ID → 語","ranks":"統合の対 → 優先度（小さいほど先に統合する）","byte_ids":"バイト値 → ID（<0xXX> の語）"},
    #  "エラー":{"InputError":"形式が BPE でない・語彙や統合の形が合わない時"}}

    def __init__(self, data):
        # {"責務":{"__init__":"HF の tokenizer.json の辞書から語彙と統合の規則を作る"},"引数":{"data":"tokenizer.json の辞書"},"エラー":{"InputError":"形式が合わない時"}}
        model = data.get("model") if isinstance(data, dict) else None
        if not isinstance(model, dict) or model.get("type") != "BPE":
            raise InputError("tokenizer.json が BPE の形式ではありません")
        vocab = model.get("vocab")
        merges = model.get("merges")
        if not isinstance(vocab, dict) or not isinstance(merges, list):
            raise InputError("tokenizer.json に vocab と merges がありません")
        self.vocab = {k: int(v) for k, v in vocab.items()}
        self.inv = {v: k for k, v in self.vocab.items()}
        self.ranks = {}
        for i, m in enumerate(merges):
            pair = tuple(m.split(" ", 1)) if isinstance(m, str) else tuple(m)
            if len(pair) != 2:
                raise InputError("merges の形が合いません")
            self.ranks[pair] = i
        self.byte_ids = {}
        for b in range(256):
            tok = f"<0x{b:02X}>"
            if tok in self.vocab:
                self.byte_ids[b] = self.vocab[tok]

    def encode(self, text):
        # {"責務":{"encode":"文字列を ID の列にする。語の中で優先度の高い対から統合し、語彙に無い文字はバイトに分ける"},
        #  "引数":{"text":"文字列"},"戻り値":{"ids":"ID の列"},"エラー":{"InputError":"語彙に無く、バイトの ID も無い時"}}
        # 文字ごとの部分を全体で一列にしてから、一度だけ統合する（語をまたいで統合できるように）
        parts = []
        for ch in text:
            pieces = [ch] if ch in self.vocab else [f"<0x{b:02X}>" for b in ch.encode("utf-8")]
            for p in pieces:
                if p not in self.vocab:
                    raise InputError("語彙に無い文字です（バイトの ID もありません）")
                parts.append(p)
        return self._merge(parts)

    def _merge(self, toks):
        # {"責務":{"_merge":"部分の列を、優先度の高い隣り合う対から順に統合する。優先度の小さい対を先に、同じ優先度なら左から選ぶ（ヒープと連結リストで、語の長さに対して概ね線形の計算量）"},
        #  "引数":{"toks":"語の部分の列"},"戻り値":{"ids":"統合後の ID の列"}}
        n = len(toks)
        val = list(toks)
        nxt = list(range(1, n + 1))  # 右隣の添字（n は末尾）
        prv = list(range(-1, n - 1))  # 左隣の添字（-1 は先頭）
        alive = [True] * n
        heap = []
        for i in range(n - 1):
            r = self.ranks.get((val[i], val[i + 1]))
            if r is not None:
                heapq.heappush(heap, (r, i, val[i], val[i + 1]))
        while heap:
            _, i, a, b = heapq.heappop(heap)
            j = nxt[i] if alive[i] else n
            # 古くなった候補（既に統合された・隣が変わった）は捨てる
            if j >= n or val[i] != a or val[j] != b:
                continue
            val[i] = a + b
            alive[j] = False
            nxt[i] = nxt[j]
            if nxt[j] < n:
                prv[nxt[j]] = i
            p = prv[i]
            if p >= 0:
                r = self.ranks.get((val[p], val[i]))
                if r is not None:
                    heapq.heappush(heap, (r, p, val[p], val[i]))
            k = nxt[i]
            if k < n:
                r = self.ranks.get((val[i], val[k]))
                if r is not None:
                    heapq.heappush(heap, (r, i, val[i], val[k]))
        out = []
        i = 0
        while i < n:
            out.append(self.vocab[val[i]])
            i = nxt[i]
        return out

    def decode(self, ids):
        # {"責務":{"decode":"ID の列を文字列にする。語の中の <0xXX> はバイトとして集め、それ以外は UTF-8 の文字として扱う（統合された語にも対応）"},"引数":{"ids":"ID の列"},"戻り値":{"text":"文字列"}}
        raw = bytearray()
        for i in ids:
            tok = self.inv.get(int(i), "")
            for m in _PIECE.finditer(tok):
                if m.group(1) is not None:
                    raw.append(int(m.group(1), 16))
                else:
                    raw.extend(m.group(2).replace("▁", " ").encode("utf-8"))
        return raw.decode("utf-8", errors="replace")


def load(path):
    # {"責務":{"load":"tokenizer.json を読み、HFTokenizer を作る"},"引数":{"path":"tokenizer.json の場所"},"戻り値":{"tok":"HFTokenizer"},"エラー":{"InputError":"読めない・形式が違う時"}}
    if not os.path.isfile(path):
        raise InputError("tokenizer.json がありません")
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except ValueError:
        raise InputError("tokenizer.json が JSON として読めません")
    return HFTokenizer(data)
