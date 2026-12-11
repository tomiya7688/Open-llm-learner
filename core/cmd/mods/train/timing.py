# 短い計測で時間を見積もる（U399）。本格的な学習の前に数ステップだけ走らせ、1 ステップの時間から残り時間を概算する。
# {"責務":{"module":"学習の 1 ステップを数回だけ実行して秒数を測り、指定ステップ数の総時間を概算する。見積もりであり、実測の全体ではない"},
#  "処理":["measure_step_seconds: trainer の make_model・make_optimizer・lr_at と同じ部品で数ステップ走らせる","estimate_total: 総時間の秒数と注記を返す。データの読込・保存の秒数は引数で受け、無い項は既定値を作らず「未測定」とする"],
#  "補足":"学習の本体（train）は呼ばない。データの読込・語彙の学習・検証・保存は行わず、入力はランダムなトークン列で代用する（実データの並びや長さの影響は測れない）。早期終了・チェックポイントも含まない",
#  "副作用":{"ファイル":"なし"}}
import math
import time

NOTE = "概算（数ステップの計測から出した。実際の時間は変わることがある）"
UNMEASURED = "未測定"  # 測っていない項の値。既定の秒数の代わりに使い、値を勝手に作らない


# {"責務":{"measure_step_seconds":"学習の 1 ステップを steps 回だけ実行し、1 ステップの平均の秒数を返す（最初の 1 回はウォームアップとして除く）"},
#  "処理":["trainer.settings で設定を補う","trainer の make_model・make_optimizer と同じ順（zero_grad・順伝播・損失・逆伝播・勾配クリップ・opt.step）で動かす","入力はランダムなトークン列（データを読まない）"],
#  "引数":{"cfg":"学習設定（settings と同じ形。steps はここでは計測回数ではない）","steps":"計測する回数（1 以上。ウォームアップの 1 回は別に走らせる）"},
#  "戻り値":{"seconds":"1 ステップの平均の秒数（正の float）"},
#  "副作用":{"ファイル":"なし","状態":"torch の乱数を seed で固定し、スレッド数を設定する"},
#  "エラー":{"InputError":"steps が 1 未満、または損失が有限にならない時"}}
def measure_step_seconds(cfg, steps=5):
    import torch
    import torch.nn.functional as F
    import trainer  # 循環 import を避けるため、使う時に読む
    if not isinstance(steps, int) or isinstance(steps, bool) or steps < 1:
        trainer.fail("steps は 1 以上の整数にしてください")
    cfg = trainer.settings(cfg)
    torch.manual_seed(cfg["seed"])
    if cfg["threads"]:
        torch.set_num_threads(cfg["threads"])
    device = trainer.pick_device(cfg["device"])
    vocab = cfg["vocab_size"] if cfg.get("tokenizer") == "ids" else trainer.VOCAB + cfg["vocab_merges"]
    gen = torch.Generator().manual_seed(cfg["seed"])
    # 実データの代わりに、context+2 以上の長さのランダムなトークン列を使う（batch の関数をそのまま使うため）
    tokens = torch.randint(0, vocab, (cfg["context"] * 4 + 2,), generator=gen)
    model = trainer.make_model(cfg).to(device)
    if cfg["lora_rank"] > 0:
        trainer.apply_lora(model, cfg["lora_rank"], cfg["lora_target"])
    opt = trainer.make_optimizer([p for p in model.parameters() if p.requires_grad], cfg)

    # {"責務":{"one_step":"学習の 1 ステップ分（grad_accum を含む）を実行する"},"引数":{"n":"何ステップ目か（学習率の計算に使う）"}}
    def one_step(n):
        for group in opt.param_groups:
            group["lr"] = trainer.lr_at(cfg, n)
        opt.zero_grad(set_to_none=True)
        for _ in range(cfg["grad_accum"]):
            x, y = trainer.batch(tokens, cfg["context"], cfg["batch_size"], gen)
            with torch.autocast(device_type=device.type, dtype=torch.bfloat16, enabled=cfg["precision"] == "bf16"):
                logits = model(x.to(device))
            logits = logits.float()
            loss = F.cross_entropy(logits.reshape(-1, logits.shape[-1]), y.to(device).reshape(-1))
            if not math.isfinite(loss.item()):
                trainer.fail("損失が有限になりません。lr を下げてください")
            (loss / cfg["grad_accum"]).backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()

    one_step(1)  # ウォームアップ（初回は初期化などで遅いため、平均に入れない）
    started = time.perf_counter()
    for n in range(2, steps + 2):
        one_step(n)
    return max((time.perf_counter() - started) / steps, 1e-9)


# {"責務":{"estimate_total":"1 ステップの秒数とステップ数、データの読込・保存の秒数から、総時間の秒数と概算の注記を返す。測っていない項は既定値を作らず「未測定」と返す"},
#  "処理":["学習の秒数 = 1 ステップの秒数 × ステップ数","読込・保存の秒数が与えられた項だけ合計に足す","与えられなかった項は load_seconds・save_seconds に「未測定」を入れ、unmeasured に名前を入れる（合計には入れない）"],
#  "引数":{"seconds_per_step":"1 ステップの秒数","total_steps":"全体のステップ数","load_seconds":"データの読込の秒数（省略時 None＝未測定）","save_seconds":"保存の秒数（省略時 None＝未測定）"},
#  "戻り値":{"total_seconds":"測れた項の合計の秒数（float）。未測定の項は含まない","note":"概算であることの注記（未測定の項がある時はその旨も付く）","load_seconds":"読込の秒数、または「未測定」","save_seconds":"保存の秒数、または「未測定」","unmeasured":"未測定の項の名前の一覧"},
#  "エラー":{"InputError":"読込・保存の秒数が負の時"}}
def estimate_total(seconds_per_step, total_steps, load_seconds=None, save_seconds=None):
    import trainer  # 循環 import を避けるため、使う時に読む
    total = float(seconds_per_step) * int(total_steps)
    parts = {"load_seconds": load_seconds, "save_seconds": save_seconds}
    out = {}
    unmeasured = []
    # 読込・保存の項を順に見る。与えられた値は合計に足し、無い値は「未測定」と返す（値を作らない）
    for name, value in parts.items():
        if value is None:
            out[name] = UNMEASURED
            unmeasured.append(name)
            continue
        if float(value) < 0:
            trainer.fail(f"{name} は 0 以上にしてください")
        out[name] = float(value)
        total += float(value)
    note = NOTE
    if unmeasured:
        note += "。未測定の項（" + "、".join(unmeasured) + "）は合計に含まれていません"
    return {"total_seconds": total, "note": note, "load_seconds": out["load_seconds"],
            "save_seconds": out["save_seconds"], "unmeasured": unmeasured}
