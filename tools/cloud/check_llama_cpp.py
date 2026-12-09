#!/usr/bin/env python3
# llama 構造の成果物を GGUF に書き、llama.cpp の読み込みで、トークン化と対数尤度が学習の側と一致するか照らす検査。
# {"責務":{"main":"小さな llama を学習し、GGUF に書き、llama.cpp の tokenize と perplexity の結果を、この MOD の符号化と損失と照らす"},
#  "処理":["学習の関数で小さな成果物を作る（既定は一時フォルダ）","export_gguf で GGUF を書く","llama-tokenize のトークン番号が符号化と一致するかを見る","llama-perplexity の値と、この MOD の損失から作った値を比べる"],
#  "引数":{"--llama-bin":"llama.cpp のビルドの bin フォルダ","--work":"作業のフォルダ（既定は一時フォルダ）"},
#  "戻り値":"終了コード（0 は一致、1 は不一致、2 は道具が無い）"}
import argparse
import json
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "core/cmd/mods/train"))
import torch  # noqa: E402
import trainer  # noqa: E402

SAMPLE = "the quick brown fox jumps over the lazy dog. The end!\n"


def make_corpus():
    # {"責務":{"make_corpus":"種類の多い単語の列を、seed 固定の乱数で作る（統合の規則を十分な数作れるように）"},"戻り値":"文字列"}
    import random
    rng = random.Random(0)
    letters = "abcdefghijklmnopqrstuvwxyz"
    words = ["".join(rng.choice(letters) for _ in range(rng.randint(2, 7))) for _ in range(400)]
    lines = []
    for _ in range(300):
        lines.append(" ".join(rng.choice(words) for _ in range(8)) + ".\n")
    return "".join(lines) + SAMPLE


def run(cmd):
    # {"責務":{"run":"道具を実行し、標準出力を返す（失敗は例外）"},"引数":{"cmd":"実行する引数の列"},"戻り値":{"out":"標準出力と標準エラーを合わせた文字列"}}
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if proc.returncode != 0:
        raise RuntimeError(f"{cmd[0]} が失敗: {proc.stderr[-400:]}")
    return proc.stdout + proc.stderr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--llama-bin", required=True)
    ap.add_argument("--work", default=None)
    args = ap.parse_args()
    bin_dir = Path(args.llama_bin)
    tokenize = bin_dir / "llama-tokenize"
    perplexity = bin_dir / "llama-perplexity"
    if not (tokenize.exists() and perplexity.exists()):
        print("llama-tokenize か llama-perplexity が見つかりません", file=sys.stderr)
        return 2
    work = Path(args.work or tempfile.mkdtemp())
    work.mkdir(parents=True, exist_ok=True)  # 作業のフォルダが無い時も作る
    corpus = work / "corpus.txt"
    corpus.write_text(make_corpus(), encoding="utf-8")
    out_dir = work / "llama"
    trainer.train({"dataset": str(corpus), "out_dir": str(out_dir), "arch": "llama", "d_model": 32,
                   "n_head": 2, "n_layer": 2, "context": 32, "batch_size": 8, "steps": 30,
                   "device": "cpu", "vocab_merges": 40})
    gguf = work / "llama.gguf"
    trainer.export_gguf({"model_dir": str(out_dir), "out_path": str(gguf)})

    # 1) トークン化: llama.cpp の番号と、この MOD の符号化の番号が一致するか
    # 比べる文章はコーパス全体（対数尤度と同じ列を使うため）
    ours = trainer.encode_bpe(torch.tensor(list(corpus.read_bytes()), dtype=torch.long),
                              trainer.load_merges(str(out_dir), json.load(open(out_dir / "config.json"))),
                              "gpt2").tolist()
    theirs_out = run([str(tokenize), "-m", str(gguf), "-f", str(corpus), "--ids", "--no-bos"])
    theirs = json.loads(theirs_out[theirs_out.index("["):theirs_out.rindex("]") + 1])
    tok_ok = ours == theirs
    print(f"トークン化の一致: {tok_ok}（この MOD {len(ours)} 個 / llama.cpp {len(theirs)} 個）")

    # 2) 対数尤度: llama-perplexity の値と、この MOD の損失（同じ列）を比べる
    text_ids = theirs if tok_ok else ours
    # llama-perplexity と同じ区切り（n_ctx ごとの非重複の窓。各窓は先頭を除いた位置を採点する）で、この MOD の値を出す
    ctx = 32
    model = trainer.make_model(json.load(open(out_dir / "config.json")))
    model.load_state_dict(torch.load(out_dir / "model.pt", weights_only=True))
    model.eval()
    # llama.cpp は各窓の後半（n_ctx/2 以降の位置）だけを採点する（tools/perplexity/perplexity.cpp の first = n_ctx/2）
    first = ctx // 2
    total, scored = 0.0, 0
    with torch.no_grad():
        for start in range(0, len(text_ids) - ctx + 1, ctx):
            window = torch.tensor(text_ids[start : start + ctx], dtype=torch.long)[None, :]
            logits = model(window[:, :-1])[0]
            total += torch.nn.functional.cross_entropy(logits[first:], window[0, first + 1 :], reduction="sum").item()
            scored += ctx - first - 1
    ours_ppl = math.exp(total / scored)
    prompt = work / "prompt.txt"
    prompt.write_text(corpus.read_text(encoding="utf-8"), encoding="utf-8")
    ppl_out = run([str(perplexity), "-m", str(gguf), "-f", str(prompt), "-c", str(ctx)])
    theirs_ppl = None
    for line in ppl_out.splitlines():
        if "PPL =" in line:
            theirs_ppl = float(line.split("PPL =")[1].split("+")[0].strip())
    ppl_ok = theirs_ppl is not None and abs(theirs_ppl - ours_ppl) / ours_ppl < 0.01
    print(f"対数尤度の一致: {ppl_ok}（この MOD {ours_ppl:.4f} / llama.cpp {theirs_ppl}）")
    return 0 if tok_ok and ppl_ok else 1


if __name__ == "__main__":
    sys.exit(main())
