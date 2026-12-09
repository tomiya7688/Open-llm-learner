# 学習の速さと軽さの設定（スレッド数・途中結果の再計算）を、同じ条件で測る計測スクリプト（U276）。
# 各設定を別プロセスで走らせ、一ステップの時間と最大の常駐メモリ（RSS）を JSON で出す。
# {"責務":{"module":"スレッド数と grad_checkpoint の組を別プロセスで学習し、時間とメモリを並べる"},
#  "使い方":"python3 tools/cloud/measure_train_options.py <データ.txt> [steps]"}
import json
import os
import subprocess
import sys
import tempfile

# 測る設定の組。threads は 0 が既定、grad_checkpoint は途中結果の再計算の有無。
CONFIGS = [
    {"name": "threads1", "threads": 1, "grad_checkpoint": False},
    {"name": "threads2", "threads": 2, "grad_checkpoint": False},
    {"name": "threads4", "threads": 4, "grad_checkpoint": False},
    {"name": "checkpoint", "threads": 4, "grad_checkpoint": True},
]

# 子プロセスで走らせる学習。時間と最大 RSS（KB）を標準出力の最後の 1 行に JSON で出す。
CHILD = r'''
import json, resource, sys, time
sys.path.insert(0, sys.argv[1])
import trainer
req = json.loads(sys.argv[2])
trainer.emit = lambda name, data: None
t0 = time.monotonic()
res = trainer.OPS["train"](req)
elapsed = time.monotonic() - t0
rss_kb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
print(json.dumps({"seconds": round(elapsed, 3), "max_rss_mb": round(rss_kb / 1024, 1),
                  "loss": res["final_train_loss"]}))
'''


# {"責務":{"main":"設定ごとに子プロセスで学習し、一ステップの時間と最大 RSS を表にする"},
#  "引数":{"argv":"データのパスと、任意の step 数"}}
def main(argv):
    if not argv:
        print("使い方: measure_train_options.py <データ.txt> [steps]", file=sys.stderr)
        return 2
    data = os.path.abspath(argv[0])
    steps = int(argv[1]) if len(argv) > 1 else 10
    here = os.path.dirname(os.path.abspath(__file__))
    train_dir = os.path.join(here, "..", "..", "core", "cmd", "mods", "train")
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for cfg in CONFIGS:
            req = {"dataset": data, "out_dir": os.path.join(tmp, cfg["name"]), "arch": "transformer",
                   "d_model": 256, "n_layer": 4, "n_head": 4, "context": 128, "steps": steps,
                   "batch_size": 8, "log_every": steps, "device": "cpu", "threads": cfg["threads"],
                   "grad_checkpoint": cfg["grad_checkpoint"]}
            out = subprocess.run([sys.executable, "-c", CHILD, os.path.abspath(train_dir), json.dumps(req)],
                                 capture_output=True, text=True, timeout=3600)
            if out.returncode != 0:
                print(f"{cfg['name']}: 失敗\n{out.stderr[-800:]}", file=sys.stderr)
                return 1
            result = json.loads(out.stdout.strip().splitlines()[-1])
            rows.append({"name": cfg["name"], "sec_per_step": round(result["seconds"] / steps, 4),
                         "max_rss_mb": result["max_rss_mb"]})
    print(json.dumps(rows, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
