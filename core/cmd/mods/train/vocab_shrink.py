# 語彙の縮小版（派生 Artifact）の作成（U532）。使われない統合（BPE の語彙）を落とし、Embedding と出力層の行を減らす。
# {"責務":{"module":"神経の成果物から、評価文で使われない統合を落とした派生を別のフォルダに作る。正本は変えない"},
#  "処理":["評価文を符号化して、使われる語彙の番号を数える","使われる統合と、その材料になる統合だけを残す","残した番号に振り直し、Embedding・出力層の行と tokenizer.json・config.json を書き換える","vocab_shrink.json に前後の語彙数とバイト数を記録する"],
#  "副作用":{"ファイル":"out_dir に重み・設定・tokenizer.json・記録を原子的に書く"}}
import json
import os
import shutil

import atomic_io

FORMAT = "open-llm-learner.vocab-shrink"  # 記録の形式名
FORMAT_VERSION = "1"
WEIGHTS = "model.pt"  # 重みのファイル名
RECORD = "vocab_shrink.json"  # 派生の記録のファイル名
BYTE_VOCAB = 256  # バイト語彙の数（落とさない）
ROW_KEYS = ("tok.weight", "head.weight", "head.bias")  # 語彙の番号で行が並ぶ重みの名前


# {"責務":{"_need":"必須の文字列の入力を取り出す"},"引数":{"req":"入力","key":"項目名"},"戻り値":{"value":"文字列"},"エラー":"無い・空なら ValueError"}
def _need(req, key):
    value = req.get(key)
    if not isinstance(value, str) or not value:
        raise ValueError(f"{key} を文字列で指定してください")
    return value


# {"責務":{"plan_keep":"使われた語彙の番号から、残す統合を決める（材料になる統合も残す）"},
#  "処理":["使われた統合を起点に、材料の統合へ辿って残す集合を作る","残す統合を元の順に並べ、新しい番号の対応表を作る","統合の規則の材料の番号も新しい番号に直す"],
#  "引数":{"merges":"統合の規則（[a, b] の列）","used_ids":"使われた語彙の番号の集合"},
#  "戻り値":{"merges":"新しい統合の規則","id_map":"旧番号から新番号の辞書（バイト語彙と残した統合）","keep_ids":"残した旧番号の昇順の列"}}
def plan_keep(merges, used_ids):
    keep = set()
    stack = [i for i in used_ids if i >= BYTE_VOCAB]
    while stack:
        i = stack.pop()
        if i in keep:
            continue
        keep.add(i)
        for part in merges[i - BYTE_VOCAB]:
            if part >= BYTE_VOCAB:
                stack.append(part)
    keep_ids = list(range(BYTE_VOCAB)) + sorted(keep)
    id_map = {old: new for new, old in enumerate(keep_ids)}
    new_merges = [[id_map[merges[old - BYTE_VOCAB][0]], id_map[merges[old - BYTE_VOCAB][1]]] for old in sorted(keep)]
    return {"merges": new_merges, "id_map": id_map, "keep_ids": keep_ids}


# {"責務":{"_nbytes":"テンソルの辞書の大きさ（バイト）"},"引数":{"state":"名前からテンソルへの辞書"},"戻り値":{"bytes":"合計"}}
def _nbytes(state):
    return sum(t.numel() * t.element_size() for t in state.values())


# {"責務":{"vocab_shrink":"使われない統合を落とした派生 Artifact を作る（op: vocab_shrink）"},
#  "処理":["入出力と設定（BPE であること）を検査する（正本と同じ場所は拒否）","評価文を符号化して使われる番号を数える","残す番号を決め、重みの行を選び直す","他のファイルを複製し、重み・設定・tokenizer.json・記録を原子的に書く"],
#  "引数":{"req":"model_dir（正本）・out_dir（派生）・dataset（使われる語彙を数える評価文のファイル）"},
#  "戻り値":{"vocab_before":"縮小前の語彙数","vocab_after":"縮小後の語彙数","bytes_before":"重みの大きさ（前）","bytes_after":"重みの大きさ（後）","dropped":"落とした統合の数"},
#  "副作用":{"ファイル":"out_dir に書く。正本は変えない"},
#  "エラー":"入力の誤り・BPE でない成果物・重みの無いフォルダは ValueError。評価文に無い語彙は落ちるため、評価文は使う場面を代表させること"}
def vocab_shrink(req):
    import torch
    import trainer

    src = _need(req, "model_dir")
    dst = _need(req, "out_dir")
    dataset = _need(req, "dataset")
    if os.path.realpath(src) == os.path.realpath(dst):
        raise ValueError("派生の出力先は正本と別のフォルダにしてください（正本を消さないため）")
    if not os.path.isfile(dataset):
        raise ValueError("dataset のファイルが見つかりません")
    weights = os.path.join(src, WEIGHTS)
    if not os.path.isfile(weights):
        raise ValueError("神経の成果物（model.pt）が見つかりません")
    with open(os.path.join(src, "config.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    n = cfg.get("vocab_merges", 0)
    if cfg.get("tokenizer") != "bpe" or not n:
        raise ValueError("縮められるのは BPE の語彙の成果物だけです（バイト語彙は縮められません）")
    try:
        merges = trainer.load_merges(src, cfg)
    except trainer.InputError as e:
        raise ValueError(str(e))
    with open(os.path.join(src, "tokenizer.json"), encoding="utf-8") as f:
        tok = json.load(f)
    state = torch.load(weights, map_location="cpu", weights_only=True)
    old_vocab = BYTE_VOCAB + n

    # 評価文を符号化し、使われた番号を集める
    with open(dataset, "rb") as f:
        raw = torch.tensor(list(f.read()), dtype=torch.long)
    ids = trainer.encode_bpe(raw, merges, tok.get("pre", "none"))
    used = set(int(i) for i in ids.unique().tolist())
    plan = plan_keep(merges, used)
    keep_idx = torch.tensor(plan["keep_ids"], dtype=torch.long)

    # 語彙の番号で行が並ぶ重みだけ、残す行を選び直す
    shrunk = {}
    for k, t in state.items():
        if k in ROW_KEYS and t.shape[0] == old_vocab:
            shrunk[k] = t.index_select(0, keep_idx).clone()
        else:
            shrunk[k] = t
    new_vocab = len(plan["keep_ids"])
    new_cfg = dict(cfg, vocab_merges=len(plan["merges"]), vocab_size=new_vocab)
    new_tok = dict(tok, merges=plan["merges"])

    os.makedirs(dst, exist_ok=True)
    for name in os.listdir(src):
        if name in (WEIGHTS, "config.json", "tokenizer.json", RECORD, "sparse.pt"):
            continue
        path = os.path.join(src, name)
        if os.path.isfile(path):
            shutil.copy2(path, os.path.join(dst, name))
    before, after = _nbytes(state), _nbytes(shrunk)
    record = {"format": FORMAT, "format_version": FORMAT_VERSION, "vocab_before": old_vocab, "vocab_after": new_vocab,
              "bytes_before": before, "bytes_after": after, "dropped": n - len(plan["merges"])}
    atomic_io.atomic_torch_save(shrunk, os.path.join(dst, WEIGHTS))
    atomic_io.atomic_write_json(os.path.join(dst, "tokenizer.json"), new_tok, ensure_ascii=False, indent=2)
    atomic_io.atomic_write_json(os.path.join(dst, "config.json"), new_cfg, ensure_ascii=False, indent=2)
    atomic_io.atomic_write_json(os.path.join(dst, RECORD), record, ensure_ascii=False, indent=2, sort_keys=True)
    return {"vocab_before": old_vocab, "vocab_after": new_vocab, "bytes_before": before, "bytes_after": after,
            "dropped": record["dropped"]}
