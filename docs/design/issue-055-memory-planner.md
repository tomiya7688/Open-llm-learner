# 実行時のメモリ計画（Issue #55）

> 状態: 実装済み（純粋な計画部分のみ）。実際の重みの読み込み・移動・計測は未対応です。

## 要約

メモリ計画器（`memory_planner.py`）は、モデルの各層のサイズ（MB）と、Resource Governor から与えられる容量（VRAM・RAM・保存先と予備量）を受け取り、層をどの置き場に置くかと、その方式（`vram_only`・`ram_offload`・`storage_stream`）を決めます。計画は数値だけで行い、重みには触れません。標準ライブラリのみで動き、試験は `test_memory_planner.py` と `test_assist_ops_issue_ag.py` にあります。

## 目的

RuntimeがResource Governorから与えられたRAM/VRAM budget内に収まる実行方式を自動で選べるようにします。Issue #55 の完了条件のうち、「#51 の budget を超える resident plan を選ばない」「小型モデルでは不要な disk streaming を避ける」を、計画の段階で数値として確かめられることが目的です。

## 対象（Issue #55）

Issue #55 は次の要素を対象とします。

- 入力: model/checkpoint size、Resource Governor の制約（max VRAM、max RAM、required headroom）、disk/cache の容量、architecture support、runtime settings、sequence/runtime settings
- mode: `auto`、`resident`、`cpu_offload`、`layer_stream`、`expert_stream`
- Auto policy: 利用可能 memory の 100% を target にしない。budget と headroom の内側で最も低コストな方式を選ぶ。順序は resident、cpu_offload、layer_stream、expert_stream（対応する sparse MoE のみ）

本書の計画器は、このうち **層ごとのサイズを VRAM・RAM・保存先へ割り当てる部分** と、**モデル全体のサイズから方式名を決める部分** を扱います。mode の名前は、計画器では次の対応で表します。

| 計画器の mode | Issue #55 の mode に近い意味 |
| --- | --- |
| `vram_only` | resident（すべて VRAM に収まる） |
| `ram_offload` | cpu_offload（一部を RAM に置く） |
| `storage_stream` | layer_stream（一部を保存先から流す） |

`expert_stream` と `auto` の選択（architecture support の判定を含む）は、本計画器の対象外です。

## 仕様（式）

### 使用可能量

容量の辞書は `vram_mb`、`ram_mb`、`storage_mb`、`reserve_vram_mb`、`reserve_ram_mb` の5つの整数（0以上）を持ちます。使用可能量は次の式で求めます。

- 使用可能 VRAM = max(0, `vram_mb` − `reserve_vram_mb`)
- 使用可能 RAM = max(0, `ram_mb` − `reserve_ram_mb`)
- 使用可能 保存先 = `storage_mb`（予備は引かない）

予備（reserve）は required headroom に当たります。使用可能量の 100% を target にしないという Issue の方針は、この予備で守ります。

### 層の配置（plan_placement）

層は実行順（先頭が最初）の列として与えます。配置は次の規則で行います。

1. 先頭の層から順に、累計が使用可能 VRAM 以下である間は VRAM に入れる。
2. VRAM に入らなくなった層から、残りを順に RAM へ入れる。累計が使用可能 RAM 以下である間だけ入れる。
3. RAM にも入らなくなった層以降の全部を保存先へ回す。

式で書くと、層 i の累計を S_i = Σ mb(j) (j ≤ i) とし、VRAM の段は S_i ≤ 使用可能 VRAM を満たす最長の先頭列、RAM の段はその続きで「その段の累計 ≤ 使用可能 RAM」を満たす最長の続き、残りが保存先です。順序は保ち、後ろの小さな層を先に VRAM へ入れる並べ替えはしません（順序は前から切る prefix 規則）。

保存先に回された層の合計が `storage_mb` を超える場合は、不足量を添えて `ValueError` にします。

### 方式（mode）の決定

- 保存先に層がある → `storage_stream`
- 保存先が空で RAM に層がある → `ram_offload`
- それ以外（層がない場合を含む） → `vram_only`

### 残量

- `left_mb.vram` = 使用可能 VRAM − VRAM に入れた合計
- `left_mb.ram` = 使用可能 RAM − RAM に入れた合計

### 方式の自動判定（auto_memory_mode）

モデル全体の大きさ T（MB）から方式を決めます。層を分割できる前提で、使用可能量を VRAM → RAM → 保存先の順に足し上げて判定します。

- T ≤ 使用可能 VRAM → `vram_only`
- T ≤ 使用可能 VRAM + 使用可能 RAM → `ram_offload`
- T ≤ 使用可能 VRAM + 使用可能 RAM + 保存先 → `storage_stream`
- それ以外 → `ValueError`（どの保存先にも収まらない）

注意: 層が粗い（分割できない）場合は、`auto_memory_mode` の結果と `plan_placement` の mode が一致しないことがあります。例えば VRAM 10、RAM 5、層が 6 と 6 の時、合計 12 は VRAM と RAM の合計 15 に収まりますが、層の境界により `plan_placement` は保存先を使います。`auto_memory_mode` は「層を細かく分けられる時の下限の判定」であり、実配置の判定は `plan_placement` を使います。

### 入出力の形

- `plan_placement(layers, capacity)` → `{"vram": [名前], "ram": [名前], "storage": [名前], "mode": 文字列, "left_mb": {"vram": 整数, "ram": 整数}}`
- `auto_memory_mode(total_mb, capacity)` → 文字列（`vram_only`、`ram_offload`、`storage_stream` のいずれか）
- `run_memory_plan(params)`（op `utility_memory_plan`）→ `{"plan": 上記の辞書, "mode": 方式}`

### エラー

- 型が不正（list でない、dict でない、int でない、bool、小数、負の値）→ `ValueError`（日本語）
- 層の名前が重複 → `ValueError`
- 必要な項目の不足 → `ValueError`（不足の項目名を含む）
- 保存先の容量不足 → `ValueError`
- `run_memory_plan` の引数が dict でない → `TypeError`

## 試験

試験は標準ライブラリの `unittest` で行い、次のコマンドで確かめます。

```
cd core/cmd/mods/train && python3 -m unittest test_memory_planner test_assist_ops_issue_ag -q
```

### test_memory_planner.py（22件）

- 配置: 全部が VRAM に収まる場合（vram_only と残量）
- 配置: VRAM から溢れた層が RAM へ順序どおり入る場合（ram_offload と残量）
- 配置: RAM にも入らない残りが保存先へ回る場合（storage_stream）
- 配置: 順序は prefix であり、先頭が入らなければ後ろの小さな層も VRAM に入らない
- 予備: reserve が使用可能量から引かれる場合、reserve が容量より大きい場合（残量が負にならない）
- 異常: 保存先の容量不足、層が空、名前の重複、層が list でない、層が dict でない、name や mb が無い、name が不正、mb が不正（負・bool・小数・文字列）、容量の項目不足、容量の型・負の値
- auto_memory_mode: vram_only、ram_offload、storage_stream、どれにも収まらない場合、total の型が不正、予備を引いた判定

### test_assist_ops_issue_ag.py（9件）

- 要求から計画と方式が返る
- 辞書でない要求は TypeError
- layers や capacity が無い時は ValueError（不足の項目名を含む）、両方無い時は両方の名前を含む
- 層や容量の不正、保存先の不足は memory_planner の ValueError がそのまま出る
- OPS は `utility_memory_plan` だけを `run_memory_plan` に対応づける

## 未対応

本計画器は次のものを扱いません。これらは後続の作業で扱います。

- 実際のモデル重みの読み込みと、VRAM・RAM・保存先の間の移動（計画は数値の割り当てだけです）
- 実行時の計測（実際の使用量、ピーク、速度の測定）。計測による補正は行いません
- サイズの取得。checkpoint のサイズや層の MB は、呼び出し側が data として与えます。ファイルを読んでサイズを求めることはしません
- architecture support の判定。`expert_stream`（sparse MoE）と `auto` mode の選択は未対応です
- Resource Governor（#51）からの budget の取得。容量は辞書として受け取ります
- resource.replan と resource.trim による実行中の切り替え（cache evict、prefetch 縮小、unused model role unload）。計画は実行前の一回の判定です
- 保存先（disk/cache）の I/O 性能の評価。容量だけを扱います
- UI への表示と、Advanced からの manual override。override が安全 budget を超える場合の警告・拒否の方針は、呼び出し側の仕様として別に定めます
- 計画器の複数の入力（seq 長、KV cache、activation）の見積もり。入力の層サイズは、呼び出し側が合計して与えます

## 関連

- docs/low-memory-streaming-draft.md
- docs/resource-safety-draft.md
- 実装: `core/cmd/mods/train/memory_planner.py`、`core/cmd/mods/train/assist_ops_issue_ag.py`
- 試験: `core/cmd/mods/train/test_memory_planner.py`、`core/cmd/mods/train/test_assist_ops_issue_ag.py`
