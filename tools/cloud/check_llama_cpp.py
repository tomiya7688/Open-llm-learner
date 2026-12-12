#!/usr/bin/env python3
# llama 構造の成果物を GGUF に書き、llama.cpp の読み込みで、トークン化と対数尤度が学習の側と一致するか照らす検査。
# {"責務":{"main":"小さな llama を学習し、GGUF に書き、llama.cpp の tokenize と perplexity の結果を、この MOD の符号化と損失と照らす"},
#  "処理":["学習の関数で小さな成果物を作る（既定は一時フォルダ）","export_gguf で GGUF を書く","llama-tokenize のトークン番号が符号化と一致するかを見る","llama-perplexity の値と、この MOD の損失から作った値を比べる"],
#  "引数":{"--llama-bin":"llama.cpp のビルドの bin フォルダ（省略時は環境変数 LLAMA_CPP_BIN）","--work":"作業のフォルダ（既定は一時フォルダ）","--dtype":"GGUF の重みの型（f32 既定・q4_0。U471・q8_0。U622）"},
#  "戻り値":"終了コード（0 は一致、1 は不一致、2 は llama.cpp が無く「未確認」）",
#  "補足":["llama.cpp が無い時は検査を省略して成功扱いにせず、「未確認」と表示して終了コード 2 を返す","q4_0 は量子化で重みが変わるため、この MOD 側の値は量子化→復元した重みで出す"]}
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
    ap.add_argument("--llama-bin", default=os.environ.get("LLAMA_CPP_BIN"))
    ap.add_argument("--work", default=None)
    ap.add_argument("--dtype", default="f32", choices=["f32", "q4_0", "q8_0"])
    args = ap.parse_args()
    bin_dir = Path(args.llama_bin) if args.llama_bin else None
    tokenize = bin_dir / "llama-tokenize" if bin_dir else None
    perplexity = bin_dir / "llama-perplexity" if bin_dir else None
    if not (tokenize and tokenize.exists() and perplexity.exists()):
        # 成功扱いにしない: llama.cpp での読込みは確かめていない
        print(f"未確認: llama.cpp（llama-tokenize・llama-perplexity）が無いため、{args.dtype} の読込み検査をしていません", file=sys.stderr)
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
    trainer.export_gguf({"model_dir": str(out_dir), "out_path": str(gguf), "dtype": args.dtype})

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
    state = torch.load(out_dir / "model.pt", weights_only=True)
    if args.dtype == "q4_0":  # GGUF に書く重みと同じにする（2 次元以上を量子化→復元。1 次元は F32 のまま）
        import quantize
        state = {k: quantize.dequantize_q4_0(quantize.quantize_q4_0(t, k), tuple(t.shape)) if t.ndim >= 2 else t
                 for k, t in state.items()}
    if args.dtype == "q8_0":  # q8_0 も同じ規則（2 次元以上を量子化→復元。1 次元は F32 のまま。U622）
        state = {k: trainer.dequantize_q8_0(trainer.quantize_q8_0(t, k), tuple(t.shape)) if t.ndim >= 2 else t
                 for k, t in state.items()}
    model.load_state_dict(state)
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
    # 対数尤度は 2 通りで照らす。--no-repack は参照の演算（この MOD の書き出しの判定）、既定は利用者の実行経路。
    # 既定の経路は、llama.cpp 自身が作った q4_0 でも同じずれが出る（上流の既定経路の差、U620・U622 で確認）。
    def ppl_of(extra):
        out = run([str(perplexity), "-m", str(gguf), "-f", str(prompt), "-c", str(ctx)] + extra)
        for line in out.splitlines():
            if "PPL =" in line:
                return float(line.split("PPL =")[1].split("+")[0].strip())
        return None

    theirs_ref = ppl_of(["--no-repack"])
    ppl_ok = theirs_ref is not None and abs(theirs_ref - ours_ppl) / ours_ppl < 0.01
    print(f"対数尤度の一致（--no-repack・判定に使う）: {ppl_ok}（この MOD {ours_ppl:.4f} / llama.cpp {theirs_ref}）")
    if args.dtype != "f32":
        theirs_def = ppl_of([])
        def_ok = theirs_def is not None and abs(theirs_def - ours_ppl) / ours_ppl < 0.01
        print(f"既定の経路（repack あり・参考）: {def_ok}（llama.cpp {theirs_def}）。不一致でも書き出しの誤りではない（上流の既定経路の差）")
    return 0 if tok_ok and ppl_ok else 1


if __name__ == "__main__":
    sys.exit(main())
