# 系列→系列（Transformer Encoder-Decoder）の学習と生成の最小実装。翻訳・文章校正・書き換えの用途向け（U650）。torch を使う。
# {"責務":{"module":"入力文と出力文の対（JSONL）から、文字単位の小さな Encoder-Decoder Transformer を学習・保存・生成する"},
#  "処理":["対を読んで検査し、文字の語彙と特殊記号（PAD・BOS・EOS）を作る","教師強制で次の文字の交差エントロピーを下げる","model.pt と config.json に保存し、貪欲法で上限長つきに生成する"],
#  "補足":"語彙・特殊記号の番号は config.json に残す。乱数は seed で固定する。U651 以降で評価・ビーム探索・トークナイザ連携を足す。"}
import json
import math
import os
import pickle
import random
import re

import torch
import torch.nn as nn
import torch.nn.functional as F

import datasets
import run_stop  # 停止要求の登録と確認（N306）

FORMAT = "open-llm-learner.seq2seq"  # 成果物の形式名（config.json の format）
FORMAT_VERSION = "1"
PAD, BOS, EOS = 0, 1, 2  # 特殊記号の番号。通常の文字は 3 以降
SPECIALS = ["<pad>", "<bos>", "<eos>"]
MAX_BEAM = 8  # ビーム幅の上限
MAX_LEN = 256  # 入力・出力の最大文字数（位置埋め込みの大きさ）


# {"責務":{"Seq2Seq":"文字の列を読み、別の文字の列を一文字ずつ出す Encoder-Decoder Transformer"},
#  "引数":{"vocab":"語彙の大きさ（特殊記号を含む）","d_model":"埋め込みの次元","n_head":"注意の頭の数","n_layer":"層の数","max_len":"位置埋め込みの長さ"},
#  "戻り値":"各位置の次の文字のスコア"}
class Seq2Seq(nn.Module):
    def __init__(self, vocab, d_model=32, n_head=2, n_layer=1, max_len=MAX_LEN):
        super().__init__()
        self.d_model = d_model
        self.embed = nn.Embedding(vocab, d_model, padding_idx=PAD)
        self.pos = nn.Embedding(max_len, d_model)
        self.tf = nn.Transformer(
            d_model=d_model, nhead=n_head, num_encoder_layers=n_layer, num_decoder_layers=n_layer,
            dim_feedforward=d_model * 2, dropout=0.0, batch_first=True,
        )
        self.out = nn.Linear(d_model, vocab)

    # {"責務":{"_emb":"文字番号の列に文字と位置の埋め込みを足す"},"引数":{"x":"LongTensor（batch×長さ）"},"戻り値":"batch×長さ×d_model"}
    def _emb(self, x):
        pos = torch.arange(x.size(1), device=x.device).unsqueeze(0)
        return self.embed(x) * math.sqrt(self.d_model) + self.pos(pos)

    # {"責務":{"encode":"入力の列を Encoder に通して記憶を作る"},"引数":{"src":"入力の文字番号（batch×長さ）"},"戻り値":"記憶（batch×長さ×d_model）"}
    def encode(self, src):
        return self.tf.encoder(self._emb(src), src_key_padding_mask=(src == PAD))

    # {"責務":{"decode":"記憶と出力済みの列から、各位置の次の文字のスコアを出す"},"引数":{"memory":"encode の結果","src":"入力の文字番号","tgt":"出力済みの文字番号"},"戻り値":"batch×長さ×語彙"}
    def decode(self, memory, src, tgt):
        n = tgt.size(1)
        causal = torch.triu(torch.ones(n, n, dtype=torch.bool, device=tgt.device), diagonal=1)  # 未来を見せない
        h = self.tf.decoder(
            self._emb(tgt), memory, tgt_mask=causal,
            tgt_key_padding_mask=(tgt == PAD), memory_key_padding_mask=(src == PAD),
        )
        return self.out(h)

    # {"責務":{"forward":"教師強制で、出力の各位置の次の文字のスコアを出す"},"引数":{"src":"入力の文字番号","tgt_in":"BOS から始まる出力の文字番号"},"戻り値":"batch×長さ×語彙"}
    def forward(self, src, tgt_in):
        return self.decode(self.encode(src), src, tgt_in)


# {"責務":{"read_pairs":"JSONL から入力と出力の対を読んで検査する"},
#  "引数":{"path":"JSONL のパス（各行 {\"input\":..., \"output\":...}）"},"戻り値":"(入力文, 出力文) のリスト",
#  "エラー":"読めない・空・JSON でない行・input/output が空か文字列でない行・長さ超過は ValueError"}
def read_pairs(path):
    if not isinstance(path, str) or not path:
        raise ValueError("dataset を指定してください")
    try:
        with datasets.open_dataset(path) as f:
            rows = [(i, ln) for i, ln in enumerate(f, 1) if ln.strip()]
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"データを読めません: {exc}") from exc
    if not rows:
        raise ValueError("データが空です")
    pairs = []
    for i, ln in rows:
        try:
            obj = json.loads(ln)
        except ValueError as exc:
            raise ValueError(f"{i} 行目が JSON ではありません") from exc
        if not isinstance(obj, dict):
            raise ValueError(f"{i} 行目は input と output を持つ JSON オブジェクトにしてください")
        src, tgt = obj.get("input"), obj.get("output")
        if not isinstance(src, str) or not isinstance(tgt, str) or not src or not tgt:
            raise ValueError(f"{i} 行目は input と output が空でない文字列の対になっていません")
        if len(src) > MAX_LEN or len(tgt) + 1 > MAX_LEN:
            raise ValueError(f"{i} 行目が長すぎます（上限 {MAX_LEN} 文字）")
        pairs.append((src, tgt))
    return pairs


# {"責務":{"_pair_check_flag":"学習要求の pair_check を真偽値として受け取る（既定は偽）"},
#  "処理":["pair_check が無ければ偽を返す","bool でなければ ValueError にする","bool ならその値を返す"],
#  "引数":{"req":"学習要求の dict"},
#  "戻り値":{"flag":"pair_check の真偽値（bool）"},
#  "副作用":{"ファイル":"なし"},"エラー":{"ValueError":"pair_check が bool でない時"}}
def _pair_check_flag(req):
    # 既定は偽で、指定された時だけ対訳の検査を通す（既存の動きは変えない）
    flag = req.get("pair_check", False)
    if not isinstance(flag, bool):
        raise ValueError("pair_check は true か false で指定してください")
    return flag


# 対の読込みに対訳の検査（parallel_pair_check.check_pairs）を通し、問題のある組を除いて返す。read_pairs の検査はそのまま行う。
# {"責務":{"read_pairs_checked":"read_pairs で読んだ対を check_pairs で検査し、問題のある組を除いて返す"},
#  "処理":["read_pairs で対を読む（形の検査は従来どおり）","対の列を check_pairs に渡す（遅延 import。未配線の既定の経路では読まない）","問題の文字列の先頭の「N 件目」から番号 N を取り出す","番号に当たる組を除き、残った組を返す"],
#  "引数":{"path":"JSONL のパス（read_pairs と同じ）"},
#  "戻り値":"検査を通った (入力文, 出力文) のリスト",
#  "副作用":{"ファイル":"読むのみ"},
#  "エラー":{"ValueError":"read_pairs と同じ。除いた結果が空になった時も ValueError"},
#  "補足":"check_pairs の問題は「N 件目: ...」の文字列（N は 1 始まり）。番号が読めない問題は無視せず ValueError にする"}
def read_pairs_checked(path):
    import parallel_pair_check  # 遅延 import: 既定の経路では読まない

    pairs = read_pairs(path)
    problems = parallel_pair_check.check_pairs(pairs)
    bad = set()
    for text in problems:
        m = re.match(r"(\d+) 件目", text)
        if m is None:
            raise ValueError("対訳の検査の結果を読めません: " + text)
        bad.add(int(m.group(1)))
    kept = [p for i, p in enumerate(pairs, start=1) if i not in bad]
    if not kept:
        raise ValueError("対訳の検査を通る組がありません")
    return kept


# {"責務":{"_pad_batch":"番号の列のリストを PAD で揃えた LongTensor にする"},"引数":{"seqs":"番号のリスト"},"戻り値":"LongTensor（batch×最大長）"}
def _pad_batch(seqs):
    n = max(len(s) for s in seqs)
    return torch.tensor([s + [PAD] * (n - len(s)) for s in seqs], dtype=torch.long)


# {"責務":{"seq2seq_train":"入力文→出力文の対で Encoder-Decoder を学習し model.pt と config.json を保存する（op: seq2seq_train）"},
#  "処理":["設定を検査する","対を読み語彙を作る","教師強制の交差エントロピー（PAD は除く）を AdamW で下げる","保存して、最初と最後のエポックの損失を返す"],
#  "引数":{"req":"dataset・out_dir・preset（任意。translate・proofread・annotate。d_model・n_head・n_layer・batch_size の既定を差し替え、明示した値を優先）・d_model（8〜256 で n_head の倍数、既定 32）・n_head（1〜8、既定 2）・n_layer（1〜4、既定 1）・epochs（1〜500、既定 30）・batch_size（1〜256、既定 8）・lr（正、既定 0.003）・seed（既定 0）・pair_check（任意。true で対訳の検査を通し問題のある組を除く、既定 false）"},
#  "戻り値":{"out_dir":"保存先","vocab":"語彙の大きさ","pairs":"対の数","first_loss":"最初のエポックの損失","final_loss":"最後のエポックの損失","preset_ignored":"preset 指定時のみ。seq2seq が使わず無視した設定名の一覧"},
#  "副作用":"out_dir に model.pt と config.json を書く","エラー":"不正な入力・未知の preset は ValueError"}
def seq2seq_train(req):
    defaults, ignored = _preset_defaults(req.get("preset")) if "preset" in req else ({}, None)
    d_model = req.get("d_model", defaults.get("d_model", 32))
    n_head = req.get("n_head", defaults.get("n_head", 2))
    n_layer = req.get("n_layer", defaults.get("n_layer", 1))
    epochs, batch_size = req.get("epochs", 30), req.get("batch_size", defaults.get("batch_size", 8))
    lr, seed = req.get("lr", 0.003), req.get("seed", 0)
    if not _int_in(d_model, 8, 256) or not _int_in(n_head, 1, 8) or not _int_in(n_layer, 1, 4):
        raise ValueError("d_model は 8 から 256、n_head は 1 から 8、n_layer は 1 から 4 の整数で指定してください")
    if d_model % n_head != 0:
        raise ValueError("d_model は n_head で割り切れる値にしてください")
    if not _int_in(epochs, 1, 500) or not _int_in(batch_size, 1, 256):
        raise ValueError("epochs は 1 から 500、batch_size は 1 から 256 の整数で指定してください")
    if not isinstance(lr, (int, float)) or isinstance(lr, bool) or not (lr > 0 and math.isfinite(lr)):
        raise ValueError("lr は正の有限な数で指定してください")
    if not _int_in(seed, -(2**31), 2**31 - 1):
        raise ValueError("seed は整数で指定してください")
    out_dir = req.get("out_dir")
    if not isinstance(out_dir, str) or not out_dir:
        raise ValueError("out_dir を指定してください")
    # pair_check が真の時だけ対訳の検査を通す。既定（偽）は従来の read_pairs のまま
    pairs = read_pairs_checked(req.get("dataset")) if _pair_check_flag(req) else read_pairs(req.get("dataset"))
    chars = sorted({ch for s, t in pairs for ch in s + t})
    index = {ch: i + len(SPECIALS) for i, ch in enumerate(chars)}
    vocab = len(chars) + len(SPECIALS)
    data = [([index[c] for c in s], [index[c] for c in t]) for s, t in pairs]
    torch.manual_seed(seed)
    model = Seq2Seq(vocab, d_model, n_head, n_layer)
    opt = torch.optim.AdamW(model.parameters(), lr=float(lr))
    rng = random.Random(seed)
    first = last = 0.0
    model.train()
    done, stopped = 0, False
    with run_stop.run_registered(out_dir):  # 実行中として登録し、POST /ops/stop を受けられるようにする（N306）
        for ep in range(epochs):
            if run_stop.stop_requested():  # 停止要求は一周（エポック）ごとに見る。今までの重みを保存して正常終了する
                stopped = True
                break
            rng.shuffle(data)
            total, count = 0.0, 0
            for b in range(0, len(data), batch_size):
                chunk = data[b:b + batch_size]
                src = _pad_batch([s for s, _ in chunk])
                tgt_in = _pad_batch([[BOS] + t for _, t in chunk])
                tgt_out = _pad_batch([t + [EOS] for _, t in chunk])
                logits = model(src, tgt_in)
                loss = F.cross_entropy(logits.reshape(-1, vocab), tgt_out.reshape(-1), ignore_index=PAD)
                opt.zero_grad()
                loss.backward()
                opt.step()
                total += float(loss) * len(chunk)
                count += len(chunk)
            last = total / count
            if ep == 0:
                first = last
            done += 1
    os.makedirs(out_dir, exist_ok=True)
    torch.save(model.state_dict(), os.path.join(out_dir, "model.pt"))
    cfg = {
        "format": FORMAT, "format_version": FORMAT_VERSION, "chars": chars, "specials": SPECIALS,
        "pad_id": PAD, "bos_id": BOS, "eos_id": EOS, "d_model": d_model, "n_head": n_head,
        "n_layer": n_layer, "max_len": MAX_LEN,
    }
    with open(os.path.join(out_dir, "config.json"), "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False)
    res = {"out_dir": out_dir, "vocab": vocab, "pairs": len(pairs), "first_loss": first, "final_loss": last,
           "stopped": stopped, "stopped_at_step": done}
    if stopped:
        run_stop.emit_stopped({"step": done, "steps": epochs, "kind": "seq2seq"})  # 停止で終わったことを EVENT で知らせる
    if ignored is not None:
        res["preset_ignored"] = ignored
    return res


# {"責務":{"_preset_defaults":"用途プリセットから、seq2seq が使う設定（d_model・n_head・n_layer・batch_size）だけを既定値として取り出す"},
#  "処理":["presets を使う時に読む（循環の読込みを避ける）","名前から探す","seq2seq が使う名前とそれ以外に分ける"],
#  "引数":{"name":"プリセット名"},"戻り値":"(既定値の辞書, 無視した設定名のリスト)",
#  "エラー":"文字列でない・未知の名前は ValueError"}
def _preset_defaults(name):
    import presets
    found = next((p for p in presets.PRESETS if p["id"] == name), None) if isinstance(name, str) else None
    if found is None:
        raise ValueError(f"未知の preset です: {name!r}")
    used = ("d_model", "n_head", "n_layer", "batch_size")  # seq2seq の入力に実在する名前（steps は epochs と単位が違うため使わない）
    settings = found["settings"]
    return {k: settings[k] for k in used if k in settings}, sorted(k for k in settings if k not in used)


# {"責務":{"load_seq2seq":"config.json と model.pt を読み、モデルと設定を返す"},"引数":{"model_dir":"成果物のフォルダ"},"処理":["config.json と model.pt を読む","形式・版・語彙・各数値を検査する","重みを読み込む"],"戻り値":"(モデル, 設定の辞書)","エラー":"読めない・形式・版が違う・語彙や設定が欠ける・重みが合わない時は ValueError"}
def load_seq2seq(model_dir):
    if not isinstance(model_dir, str) or not model_dir:
        raise ValueError("model_dir を指定してください")
    try:
        with open(os.path.join(model_dir, "config.json"), encoding="utf-8") as f:
            cfg = json.load(f)
        state = torch.load(os.path.join(model_dir, "model.pt"), map_location="cpu", weights_only=True)
    except (OSError, ValueError, RuntimeError, pickle.UnpicklingError, EOFError) as exc:
        raise ValueError(f"seq2seq の成果物を読めません: {exc}") from exc
    if not isinstance(cfg, dict) or cfg.get("format") != FORMAT or cfg.get("format_version") != FORMAT_VERSION:
        raise ValueError("seq2seq の成果物の形式・版が違います")
    # 必須項目の有無と型を先に確かめ、欠けた設定は KeyError ではなく ValueError にする。
    if not isinstance(cfg.get("chars"), list) or not all(isinstance(c, str) and len(c) == 1 for c in cfg["chars"]):
        raise ValueError("seq2seq の成果物の config.json に語彙（chars）がありません")
    if cfg.get("specials") != SPECIALS:
        raise ValueError("seq2seq の成果物の config.json の specials が不正です")
    for key in ("d_model", "n_head", "n_layer", "max_len", "pad_id", "bos_id", "eos_id"):
        if not _int_in(cfg.get(key), 0, 10**6):
            raise ValueError(f"seq2seq の成果物の config.json の {key} が不正です")
    if cfg["d_model"] < 1 or cfg["n_head"] < 1 or cfg["d_model"] % cfg["n_head"] != 0:
        raise ValueError("seq2seq の成果物の config.json の d_model・n_head が不正です")
    try:
        model = Seq2Seq(len(cfg["chars"]) + len(cfg["specials"]), cfg["d_model"], cfg["n_head"], cfg["n_layer"], cfg["max_len"])
        model.load_state_dict(state)
    except (RuntimeError, TypeError) as exc:
        raise ValueError(f"seq2seq の重みが設定と合いません: {exc}") from exc
    model.eval()
    return model, cfg


# {"責務":{"seq2seq_generate":"入力文から、貪欲法（beam=1）またはビーム探索で上限長つきに出力文を作る（op: seq2seq_generate）"},
#  "処理":["成果物を読み入力を Encoder に通す","beam=1 は BOS から確率の最も高い文字を EOS か上限長まで一つずつ足す","beam>1 は _beam_search で上位 beam 本の候補を保ち、長さで割った対数確率が最大のものを選ぶ"],
#  "引数":{"req":"model_dir・text（空でない文字列。語彙にある文字だけ）・max_new_tokens（1〜256、既定 64）・beam（1〜8 の整数、既定 1）"},
#  "戻り値":{"text":"生成した出力文"},"エラー":"不正な入力・語彙に無い文字・入力が上限（設定の max_len と MAX_LEN の小さい方）を超える時は ValueError"}
def seq2seq_generate(req):
    model, cfg = load_seq2seq(req.get("model_dir"))
    text, n = req.get("text"), req.get("max_new_tokens", 64)
    beam = req.get("beam", 1)
    if not _int_in(beam, 1, MAX_BEAM):
        raise ValueError(f"beam は 1 から {MAX_BEAM} の整数で指定してください")
    if not isinstance(text, str) or not text:
        raise ValueError("text は空でない文字列で指定してください")
    if not _int_in(n, 1, MAX_LEN):
        raise ValueError(f"max_new_tokens は 1 から {MAX_LEN} の整数で指定してください")
    limit = min(cfg["max_len"], MAX_LEN)  # 設定が MAX_LEN を超えていても、出力・入力とも MAX_LEN までに抑える
    if len(text) > limit:
        raise ValueError(f"text が長すぎます（上限 {limit} 文字）")
    chars = cfg["chars"]
    index = {ch: i + len(cfg["specials"]) for i, ch in enumerate(chars)}
    if any(ch not in index for ch in text):
        raise ValueError("text に学習データに無い文字があります")
    src = torch.tensor([[index[c] for c in text]], dtype=torch.long)
    ids = [cfg["bos_id"]]
    with torch.no_grad():
        memory = model.encode(src)
        if beam > 1:
            ids = _beam_search(model, memory, src, cfg, beam, min(n, limit - 1))
        for _ in range(0 if beam > 1 else min(n, limit - 1)):
            nxt = int(model.decode(memory, src, torch.tensor([ids], dtype=torch.long))[0, -1].argmax())
            if nxt == cfg["eos_id"]:
                break
            ids.append(nxt)
    return {"text": "".join(chars[i - len(cfg["specials"])] for i in ids[1:] if i >= len(cfg["specials"]))}


# {"責務":{"_beam_search":"ビーム探索で、長さで割った対数確率が最大の出力列を選ぶ（乱数を使わず決定的）"},
#  "処理":["BOS だけの候補から始める","各候補の次の文字の上位 beam 個を展開する","EOS に達した候補は完了として取り置く","上限長か候補が尽きるまで繰り返し、未完了の候補も完了に含めて選ぶ"],
#  "引数":{"model":"Seq2Seq","memory":"encode の結果","src":"入力の文字番号","cfg":"設定","beam":"ビーム幅","steps":"足せる文字数の上限"},
#  "戻り値":"BOS から始まり EOS を含まない文字番号の列"}
def _beam_search(model, memory, src, cfg, beam, steps):
    live = [([cfg["bos_id"]], 0.0)]
    done = []
    for _ in range(steps):
        cand = []
        for ids, score in live:
            logp = F.log_softmax(model.decode(memory, src, torch.tensor([ids], dtype=torch.long))[0, -1], dim=-1)
            top = torch.topk(logp, min(beam, logp.numel()))
            for lp, tok in zip(top.values.tolist(), top.indices.tolist()):
                cand.append((ids + [tok], score + lp))
        cand.sort(key=lambda c: (-c[1], c[0]))  # 同点は番号の列で決め、結果を固定する
        live = []
        for ids, score in cand[:beam]:
            if ids[-1] == cfg["eos_id"]:
                done.append((ids[:-1], score))
            else:
                live.append((ids, score))
        if not live:
            break
    done.extend(live)
    return max(done, key=lambda c: (c[1] / max(len(c[0]), 1), c[0]))[0]


# {"責務":{"_int_in":"値が整数で、範囲の中にあるかを確かめる"},"引数":{"v":"値","lo":"下限","hi":"上限"},"戻り値":"真偽値"}
def _int_in(v, lo, hi):
    return isinstance(v, int) and not isinstance(v, bool) and lo <= v <= hi
