# Model Size / Resource Budget

> 目的: Parameter数だけでなく品質・成果物サイズ・資源量を含む予算の考え方を定める。
> 状態: ドラフト
> 最終確認日: 2026-12-11

Status: **draft**

## 1. Parameter countだけでModelを選ばない

Model Builderは「何Bか」だけでModelを評価しません。

重要な軸:

- Task quality;
- artifact size;
- RAM;
- VRAM;
- startup time;
- latency;
- throughput;
- disk;
- power/thermal constraints where measurable;
- target device.

## 2. User-facing target

利用者は必要なら:

- target artifact size;
- target RAM;
- target VRAM;
- target latency;
- target device class;

を指定できます。

例:

```text
Target
  RAM: <= 2 GB
  VRAM: none
  First response: <= 200 ms
```

Recipe Recommendationはこの条件を使います。

## 3. Architecture Resolution

Task + BudgetからRecipeが具体構成を解決します。

例:

```text
Task: help intent classification
Budget: CPU / 512 MB
        ↓
Tiny Encoder
4 layers
hidden 256
classification head
```

利用者はAdvancedでoverrideできます。

## 4. LLM

LLMでは:

- target parameter scale;
- context length;
- dense/MoE;
- total/active parameters;
- quantization target;
- memory mode;

を扱います。

## 5. MoE

MoEでは必ず:

- target_total_parameters;
- target_active_parameters;

を分けます。

Active Parametersはresident memoryの意味ではありません。

## 6. Budget Failure

指定Budgetに収まらない場合:

- smaller recipe;
- quantized runtime;
- distillation;
- lower context;
- streaming/offload;
- different architecture;

を候補として出します。

勝手にQualityを落とす設定へ変更せず、Resolved Planを表示します。

## 7. Measured vs Estimated

Resource表示は:

- Estimated;
- Measured;
- Guaranteed limit;

を区別します。

推定値を保証値として表示しません。

## 8. 機器判定（U398）

学習の前に、この PC の RAM・VRAM・コア数を読み、設定の規模が入るかを概算で見積もります（`core/cmd/mods/train/hardware.py`）。値は実測ではなく概算です。

- `detect()` は RAM（`/proc/meminfo` の MemAvailable、無ければ MemTotal。取れない時は None）、コア数、VRAM（GPU が使える時だけ。使えなければ 0）を返します。
- `estimate_train_bytes(cfg)` は、重み（float32 で 4 バイト）、Adam の状態（重みの 2 倍）、勾配（重みと同じ）、活性化（batch × context × d_model × n_layer × 16 バイト）を足します。
- `check_fits(cfg, hw, margin=0.8, target=None)` は、必要量が利用可能量の margin 倍以内なら入ると判定します。
  - `target` を省略した時は従来どおりです。VRAM が 0 より大きく device が cpu でなければ VRAM、それ以外は RAM で判定します。
  - `target` が `"gpu"` の時は、空き VRAM で判定します（cfg の device は見ません）。VRAM が 0（読めない）の時は止めません。
  - `target` が `"cpu"` の時は、空き RAM で判定します。
  - `target` が cpu・gpu・省略以外の時は InputError で拒否します。
  - 資源が読めない時は止めません。
- op `hardware_check` は学習を始めず、`fits`・`reason`・`hardware`・`estimate_bytes` と、入る小さいプリセットの候補 `alternatives` を返します。
- `train` は先頭で判定し、入らなければ InputError で拒否します。`skip_hardware_check: true` を明示した時だけ通します（既定は検査します）。

### 仕様と試験の対応

| 仕様 | 試験 |
| --- | --- |
| detect の形 | `test_detect_returns_dict_shape` |
| 概算が d_model で増える | `test_estimate_grows_with_d_model` |
| 小さければ入り、巨大なら理由つきで入らない | `test_check_fits_small_and_huge` |
| margin の境界 | `test_check_fits_margin_boundary` |
| VRAM が 0 なら RAM で判定 | `test_zero_vram_uses_ram` |
| op は学習を始めない | `test_hardware_check_op_does_not_train` |
| train の拒否と上書き | `test_train_rejects_unless_skipped` |
| 小さいプリセットの候補 | `test_alternatives_lists_smaller_presets` |
| 対象 cpu は RAM、gpu は VRAM を見る（同じ機器で結果が変わる） | `test_cpu_target_looks_at_ram`・`test_gpu_target_looks_at_vram`・`test_same_hardware_differs_by_target` |
| target が cfg の device より優先される | `test_target_overrides_device_in_cfg` |
| gpu で VRAM が読めなければ止めない | `test_unreadable_gpu_does_not_stop` |
| target 省略は従来の判定と同じ | `test_omitted_target_matches_old_rule`・`test_omitted_equals_explicit_none` |
| 不正な target は拒否 | `test_invalid_target_is_rejected` |

## 9. 時間の見積もり（U399）

本格的な学習の前に、同じ設定で数ステップだけ走らせ、この PC での 1 ステップの時間を測ります（`core/cmd/mods/train/timing.py`）。そこから指定したステップ数の総時間を出しますが、これは見積もりであり、実測の全体ではありません。

- `measure_step_seconds(cfg, steps=5)` は、ウォームアップの 1 回を除いて `steps` 回の 1 ステップを実行し、平均の秒数を返します。モデル・最適化・学習率・バッチの取り出し・損失・勾配クリップは、`trainer.py` の `make_model`・`make_optimizer`・`lr_at`・`batch` と同じ部品を使い、新しい学習ループは作りません。
- 学習の本体（`train`）は呼びません。そのため、データの読込・統合規則の学習・検証・保存・早期終了・チェックポイントは含みません。入力は実データではなくランダムなトークン列です。この差があるので、実際の時間は変わることがあります。
- `estimate_total(seconds_per_step, total_steps, load_seconds=None, save_seconds=None)` は、総時間の秒数と「概算」の注記を返します。
  - 学習の秒数は `1 ステップの秒数 × ステップ数` です。データの読込と保存の秒数は、引数で受けた時だけ合計に足します。
  - 引数が無い項は、既定の秒数を作らず `load_seconds`・`save_seconds` に「未測定」と返します。その項は合計に入らず、`unmeasured` に名前が入り、注記にも書かれます。
  - 読込・保存の秒数が負の時は InputError で拒否します。0 は測れた値として扱い、「未測定」にはしません。
- op `time_estimate` は `cfg` と `total_steps` を受け、`seconds_per_step`・`total_seconds`・`note`・`hardware`・`measured_steps` を返します。学習の結果も一時フォルダも作りません。

### 仕様と試験の対応

| 仕様 | 試験 |
| --- | --- |
| 1 ステップ 2 秒・10 ステップで 20 秒 | `test_estimate_total_multiplies` |
| 注記が必ず付く | `test_estimate_total_has_note` |
| 計測が正の数を返す | `test_measure_returns_positive` |
| op は成果物を書かない | `test_time_estimate_op_writes_nothing` |
| 読込と保存の項が合計に入る | `test_load_and_save_are_added_to_total` |
| 読込か保存の片方だけ渡すと、もう片方は「未測定」 | `test_missing_load_or_save_is_unmeasured` |
| 両方無い時は「未測定」を返し、値を作らない | `test_no_io_given_returns_unmeasured` |
| 0 秒は測れた値（「未測定」ではない） | `test_zero_io_is_measured_not_unmeasured` |
| 負の読込・保存は拒否 | `test_negative_io_is_rejected` |

## 10. 予算からの Resolved Plan（U528）

利用者の target（RAM・VRAM・最初の応答の遅延）から、Resolved Plan を作ります（`core/cmd/mods/train/budget_plan.py`）。設定は勝手に変えません。

- `resolve_plan(req)` は `target`（`ram_bytes`・`vram_bytes`・`first_response_ms`・`enforced`）、`settings`、`quant`（fp32・fp16・int8・q4_0、既定 fp32）、実測の `seconds_per_step`（省略可）を受けます。
- 推論の必要量は `inference_bytes` で、重み（パラメータ数 × 水準のバイト数）と KV Cache（fp16）の合計です。学習が入るかは既存の `hardware.check_fits` で判定します。上限は VRAM の指定があれば VRAM、無ければ RAM を見ます。
- 収まらない時だけ、代替案を並べます。小さい recipe（`hardware.alternatives`）、量子化の水準を下げる、文脈を短くする、の 3 種で、それぞれ収まるものだけを返します。変更内容だけを示し、品質への影響は評価で確かめる必要があります。
- 各値には種別を付けます。`estimated` は概算の式、`measured` は測った遅延（`timing.estimate_total` を使い、未測定なら「未測定」と返して値を作りません）、`guaranteed_limit` は利用者が `enforced` を宣言した上限だけです。推定値を保証値として返しません。
- 試験は `test_budget_plan.py` です。
