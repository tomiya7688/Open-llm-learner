# Capacity Recycling / Structural Reallocation

> 状態: ドラフト（容量の退避の最小実装は U420・U474 で `spill.py`、基本 Cycle の最小実装は U525 で `recycle.py` に実装済み）
> 最終確認日: 2026-12-04

Status: **draft**

## 1. 目的

Open LLM LearnerではPruningをModelを小さくするためだけに使いません。

もう一つの重要なTraining方式として、役に立っていないParameter Capacityを捨て、そのParameter予算を新しい学習余地として再利用します。

```text
3.0B Model
   ↓ Usage / Importance Profile
2.5B retained structure
+ 0.5B low-value structure removed
   ↓
0.5B fresh capacityを再配置
   ↓
3.0B Model
(new topology / refreshed capacity)
   ↓
重点学習
   ↓
統合学習
```

最終Modelを3Bのまま維持しても構いません。

目的はParameter数削減ではなく、限られたParameter Budgetの中身を入れ替えることです。

## 2. Compressionとの違い

### Compression Mode

```text
3.0B -> prune -> 2.5B -> retrain
```

目的はModel size、memory、latency、training costを下げることです。

### Recycling Mode

```text
3.0B -> prune 0.5B -> retained 2.5B
     -> allocate fresh 0.5B -> train -> 3.0B
```

目的はobsolete/redundant capacityを捨て、新しいTaskやDomainへcapacityを移し、総Parameter Budgetを増やさず新しい学習余地を作ることです。

## 3. 基本Cycle

```text
Current Model
    ↓
Profile old + current workloads
    ↓
Importance / Retention analysis
    ↓
Retain high-value structure
    ↓
Remove low-value capacity
    ↓
Capacity Budget = removed parameters
    ↓
Find where new capacity is needed
    ↓
Allocate fresh structure
    ↓
Focused Training
    ↓
Consolidation Training
    ↓
Regression / New-task Evaluation
   / \
accept rollback
  |
  v
Next Cycle
```

### 基本 Cycle の最小実装（U525）

要約: `core/cmd/mods/train/recycle.py` の `run_cycle` が基本 Cycle を一回まわします。構造化の枝刈り（`prune.structured_prune`）で空いたチャネルへ新しい重みを入れ、重点学習の後に `decide`（純関数）で accept か rollback を決めます。

- 再配分（`reinit_freed`）: 行がすべて 0 で、次の層の列も 0 のチャネルに、種を固定した正規乱数（標準偏差 0.02）を入れます。次の層の列は 0 のままなので、直後の出力は変わりません。
- 重点学習: 新データ（`new_dataset`、無ければ旧データ）で `focus_steps`（既定 20、上限 1000）だけ学習します。
- 判定（`decide`）: 旧データの損失の悪化が `max_regression`（既定 0.05）以内で、新データの損失の改善が `min_gain`（既定 0）以上なら accept、そうでなければ rollback です。
- rollback の時は派生（`out_dir`）を消し、正本だけを残します。accept の時だけ重みを `out_dir` に残します。
- 統合学習と、再配分の場所を選ぶ分析（重要度の比較）は U550 で実装しました。下の「実装状況（U550）」を参照してください。`prune_recover` の微調整は、重点学習が全体を更新する必要があるため使わず、同じ学習の骨組みを `recycle.py` に持ちます。

### 実装状況（U550）

要約: 統合学習の骨組み（`recycle.py`）と、再配分の場所を選ぶ重要度の分析（`importance.py`）を、どちらも純粋な関数として足しました。学習ループ（`trainer.py`）への接続は含めず、別の単位とします。

- 学習の骨組み: `train_steps` を重点学習と統合学習で共有します（`run_cycle` の重点学習もこれに置き換え、挙動は同じです）。`mix_plan(steps, old_ratio)` は各 step で旧データと新データのどちらを使うかを、乱数を使わず決めます（既定の旧データの割合は 0.5）。`consolidate` は混ぜて学習し、旧データと新データの損失を返します。
- 重要度: `importance.channel_importance` は FFN のチャネルごとに、行の L2 ノルムと次の層の列の L2 ノルムの積の平方根を求めます。0 は空きです。`layer_report` が層ごとの空き・残りの平均・合計を、`rank_layers` が残りの平均が高い順（同点は層の順）の順位を返します。
- 再配分の場所: `plan_allocation(state, budget)` が順位の高い層から、層の空きの数と残りの予算の小さい方を割り当てます。層ごとの割り当ては空きを、合計は予算を超えません。`reinit_freed(..., allocation=...)` がこの割り当てに従って入れます（指定が無ければ従来どおり空きの全部）。
- 比較: `compare_importance(before, after)` が二つの重みの層ごとの合計の差と、順位の入れ替わりを返します。
- 接続済み（U586）: `run_cycle` は枝刈り後の重みに `plan_allocation(state, req["budget"])` を呼び、その割り当てで `reinit_freed` します（`budget` 省略時は空きの全部）。重点学習の後、`consolidate_steps`（既定 4、0 で省略）が 1 以上なら `consolidate` を判定の前に入れ、その旧・新の損失を `decide` に渡します。`test_recycle_cycle_wiring.py` で確かめます。
- 操作としての接続（U907）: `recycle_cycle` を trainer の op 表（`OPS`）と Go の `main.go` の handler 表に登録しました。入力は `run_cycle` の形のままで、不正な入力（要求が辞書でない・dataset の欠落・範囲外の値）は `InputError` で拒否します。試験は `test_recycle_op.py` で確かめます。
- 学習ループからの呼び出し（U920）: 学習の要求に `recycle: {"every": N, "budget": M}` を明示した時だけ、反復が N の倍数になるたび（最後の反復を除く）に、その時のモデルを一時の成果物へ書いて `run_cycle` を一回まわします。既定は無効で、省略した学習の損失・重み・署名は従来と同じです。周期の入力は `recycle_cycle` 操作と同じ検査（`recycle.check_cycle_req`）で学習の開始前に拒否し、不正な `every` も `InputError` です。周期は学習中のモデルへ反映せず（重みも乱数の状態も変えません）、判定と理由を `train_log.json` の `recycle` と結果に記録し、周期が失敗しても学習は止めず `ok: false` と理由を残します。署名には `recycle` を含めないため再開の検査は変わらず、recycle が有効な学習を再開した時は、保存済みの step までの周期は再実行せず、続きの N の倍数の反復から呼び、再開前の記録は引き継ぎません。試験は `test_recycle_loop.py` です。
- 試験: `test_importance.py`（順位の決定性・再現性・不正入力の拒否・割り当ての上限）と、`test_recycle.py` の `mix_plan`・割り当て・統合学習の試験です。

## 学習の資源の設定（U400）

要約: 学習を、PCを使う人の作業を邪魔しないように走らせるための設定です。CPUスレッド数の上限、プロセス優先度の引き下げ、RAM上限の目安、一時停止と再開を選べます。実装は `core/cmd/mods/train/resources.py` で、`trainer.py` の `train()` から呼びます。

### 設定

| キー | 意味 | 既定 |
| --- | --- | --- |
| `threads` | CPUスレッド数の上限（`torch.set_num_threads`）。0は変えません。 | 0 |
| `nice` | `os.nice` で増やす量（0から19）。失敗しても学習は止めず、結果の `limits.warnings` に残します。 | 0 |
| `ram_limit_mb` | RAM上限の目安（MiB）。hardwareの見積もり（`check_fits`）が超える時は、開始前に拒否します。 | 0 |
| `pause_file` | このファイルが現れたら、その時点のチェックポイントを保存して停止します。空文字は使いません。 | 利用者の状態フォルダの `pause.flag`（`XDG_STATE_HOME` 優先。`oll pause` が立てる場所。U1324） |

### 一時停止と再開

各ステップの後に印のファイルを確かめ、あれば既存の `checkpoint.pt` に保存して `paused=True` で戻ります。最終ステップでは止めず、そのまま完走します。印を消して同じ設定に `resume: true` を付けると、続きから再開します。成果物の形式は新しく作りません。

### 仕様と試験の対応

| 仕様 | 試験 |
| --- | --- |
| threads 0 と nice 0 では何も適用しません。 | `test_threads_zero_does_nothing` |
| nice の失敗は例外にせず記録します。 | `test_nice_failure_is_recorded` |
| 印の有無で一時停止の要否が変わります。 | `test_pause_requested_follows_file` |
| RAM上限を超える見積もりは拒否します。 | `test_ram_limit_rejects_when_too_small` |
| pause_file や nice の型・範囲の誤りを拒否します。 | `test_settings_reject_bad_types` |
| 一時停止して保存し、印を消して再開できます。 | `test_pause_then_resume` |

## 子文書と章の対応

| 文書 | 何が分かるか | 対応する節 |
| --- | --- | --- |
| [予算・削る対象・成長の方法](capacity-recycling-budget-and-growth.md) | 容量の予算、何を削るか、どこへ新しい容量を足すか、容量需要と新規容量の扱いを定める。 | §4〜§9 |
| [学習方式・構造・継続学習](capacity-recycling-training.md) | 重点学習と統合学習、Teacher保持、容量配分、MoEとDenseへの適用、予算を固定した継続学習を定める。 | §10〜§19 |
| [成功条件・失敗時の扱い・Model Builderとの接続](capacity-recycling-operations.md) | 成功条件、失敗とロールバック、圧縮・Streamingとの組み合わせ、Model Builder UI、Artifact系統、設計上の位置づけを定める。 | §20〜§25 |

節番号は分割前と同じにしてあり、他文書からの参照を変えずに済むようにしている。

## 退避先と保存先の接続（U474）

`core/cmd/mods/train/spill.py` の `CapacityHook` は、保存（チェックポイント・成果物）の直前に退避先の空きと上限を確かめ、書く先を返します。上限か空きを超える時・退避先が無い時・書けない時は、学習を止めず既存の保存先を返し、その旨を警告に入れます。試験は `test_capacity_hook.py`（一時フォルダ）です。

### 定期保存への接続（U481）

`train()` は、リクエストに `spill_dir`（と `spill_limit_bytes`）がある時だけ `CapacityHook` を作り、`save_periodic_checkpoint(..., hook=...)` へ渡します。指定が無い従来の呼び出しは、これまでと同じに動きます（既定は無効）。

- 保存の直前に `before_save("checkpoint", 見込みバイト数)` を呼びます。見込みはモデルと最適化器の状態の大きさです。
- 返った `warnings` は `checkpoint_warning` の EVENT として出します（同じ警告は繰り返しません）。
- `spilled` が真なら世代ファイルを退避先に書き、`checkpoint.pt` はその実体へのリンク（できなければコピー）にします。保持上限の整理は従来どおり保存先だけが対象で、退避先の世代は数えません。
- `SpillError` が出た時は学習を止めず、警告を出して、その回の保存だけを見送ります。それ以外の例外は握りつぶしません。
- 成果物（artifact）の保存への接続は、この単位では行いません。

試験は `test_capacity_wiring.py` です。

### 退避の順の適用と退避先からの再開（U503）

要約: 設計（`user-profiles.md` の「退避先（U410）」§1）の順を、純粋関数 `plan_spill_order` で決め、`train()` が開始前に `apply_order` で適用します。退避が要るのに行えない時は、`SpillError` で学習を始めません（黙って続けません）。

- 順: 最適化の状態、データ、重み・勾配の順に足し、前の項目で入れば後は足しません。活性化は退避せず、全部足しても入らない時は `recompute`（勾配チェックポイント）の印を付けます。資源が読めない時は、`check_fits` と同じく止めません。
- 適用（`apply_order`）: 退避先が無い・順の合計が上限を超える・全部でも入らない・重み・勾配の退避が要る（未実装）時は `SpillError` です。通った時は最適化の状態の分を `reserved` に見込み、`spill_plan` の EVENT を出します。
- 再開: 退避先に書いた世代は `checkpoint.pt` から読め、既存の `resume: true` でそのまま再開できます。
- 最適化の状態を実行中に層ごとに退避・読み戻しする処理: 接続済み（U602）。重み・勾配の退避も接続済み（U722。下の「重み・勾配の退避の接続（U722）」）です。この単位（U503）は、順の決定・容量の見込み・失敗の扱いまでです。

### 実装状況（U584）

最適化の状態（Adam の運動量・分散など）を、層ごとに退避先へ書き、読み戻す部品を `core/cmd/mods/train/optim_offload.py` に足しました。退避先は既存の `spill.SpillArea` をそのまま使います。

- 層は `layers_from_model` でモデルの直接の親モジュール単位に分けます。層 1 つが退避ファイル 1 つ（`optim-<層名>`）です。
- `OptimOffloader.offload` は、全層を書き終えてから初めてメモリの状態を外します。1 層でも書けなければ、元の状態はそのまま残ります。
- `OptimOffloader.restore` は、全層を読んで検査してから初めて状態を戻します。読めなければ状態も退避ファイルも変えません。
- 状態が空なら何も書かず、不正な入力（型・層名・管理外や重複の引数）は `OptimOffloadError`（`SpillError` の派生）で拒否します。
- 試験は `test_optim_offload.py` です（一致・更新結果の一致・書き込み失敗・上限超過・読み戻し失敗・空・不正入力）。
- 接続済み（U602）: 学習の実行中に `apply_order` の順で層ごとに退避する接続を `trainer.py` に足しました。設定 `optim_offload: true`（既定は無効）の時だけ、`optim_offload.make_offloader` が作った退避器を使い、反復の最後に `offload_by_order` が層ごとに `offload` を 1 回ずつ呼び、次の更新の前に `restore` します。保存（チェックポイント・停止・一時停止）は反復の途中で行うため、状態は常にメモリにあります。試験は `test_apply_order_wiring.py` です。
- 接続済み（U841）: 設定 `spill_data: true`（既定は無効）の時だけ、`data_offload.make_data_store` が学習データ（トークン列）を `spill.SpillArea` へ区間ごとに書き、反復ごとに `batch_from_store` が必要な区間だけを読み戻します。`apply_order` で最適化の状態を予約した後の残りの上限へ書き、退避先が無い・収まらない時は理由付きの `DataOffloadError` で学習を始めません。試験は `test_data_offload.py`（有効と無効の結果の一致・拒否の文言・区間の読み戻し・途中失敗の後始末）です。

### 重み・勾配の退避の接続（U722）

要約: 要求に `weights_offload: true`（既定は無効）と `spill_dir`・`spill_limit_bytes` を指定した時だけ、反復の最後にモデルの重みと勾配を既存の `spill.SpillArea` へ書いてメモリから外し、次の反復の最初に読み戻します。実機の VRAM・RAM での効果は未確認で、試験は CPU 上の小さなモデルだけです。

- 部品は `core/cmd/mods/train/weights_offload.py` の `WeightsOffloader` です。全部書けてから外し、全部読めてから戻すため、失敗時はメモリの値が残ります。最後の反復の後は退避しません。
- 退避先が使えない・上限に収まらない時は、理由付きの `WeightsOffloadError`（`SpillError` の派生）で学習を始めません。指定が無い従来の呼び出しは変わりません。
- `spill.apply_order` は引数 `weights_ok`（既定 False）を持ち、`weights_offload` を指定した時だけ重み・勾配の退避を順に含めることを許します。
- 掃除: 退避のサブフォルダ名は `spill-<owner>-<run>` で、owner は保存先から決まる学習の印（`spill.owner_of`）です。学習の開始時に `spill.cleanup_stale` が、同じ owner で run が違う古いサブフォルダだけを消します。他の owner の退避・今回の run・目印の無いフォルダは消しません。
- 試験は `test_recycle_weights.py` です（既定の動作・有効時と無効時の検証損失の一致・退避先なしと容量不足の拒否・往復の一致・掃除の範囲）。
- 再開の試験は `test_recycle_weights_resume.py`（U723）です。退避ありで 3 反復の途中保存から再開した結果が、退避ありの通しの結果とも退避なしの通しの結果とも一致すること、再開後の反復でも退避が行われる（最後の反復を除く）ことを、小さな CPU モデルで確かめます。
- 拒否の試験は `test_recycle_weights_reject.py`（U724）です。有効で退避先が無い時は `WeightsOffloadError`（文言に退避先と `spill_dir`）、退避先の上限を超える時は `SpillError` 系でメモリの値を残して拒否し、無効なら `None` を返すこと、`spill.apply_order` の既定の拒否（`SpillError`、`weights_offload: true` を案内）とは型と文言が別であることを確かめます。

| 仕様 | 試験（`test_spill_order.py`） |
| --- | --- |
| 入る時は退避しない・資源が読めない時は止めない | `test_fits_means_no_spill`・`test_unreadable_resource_does_not_stop` |
| 最適化の状態、データ、重み・勾配の順で、入れば止める | `test_optimizer_first_then_stop`・`test_data_second`・`test_weights_last_and_recompute` |
| 純粋で、対象の合計が概算と一致する | `test_pure_same_input_same_result`・`test_parts_sum_matches_estimate` |
| 退避先が無い・上限超過・重み退避は SpillError | `test_no_spill_dir_raises`・`test_over_limit_raises`・`test_weights_needed_raises` |
| 順を適用して見込む | `test_applies_optimizer` |
| 退避先の世代から読み戻せる | `test_resume_from_spilled_checkpoint` |
