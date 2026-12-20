# 利用者の補助機能の配線（第四十五陣）

> 目的: 学習の資源（バッチの大きさ・空きメモリ）、文書（空行・ASCII 比）、語彙（BPE の結合数）、評価（課題の数）、エージェントの記録（行）の検査を、配信 op として学習画面と補助機能から呼べるようにする。
> 状態: 設計中

## 方針

- 各 op は `wire_<name>.py` の `run(params)` が、既存の `neo_*` 検査関数を呼ぶ。検査関数の中身は変えない。
- 入力の誤り（TypeError・ValueError）は `assist_ops34.py` の `_wrap` で `trainer.InputError` に変える。
- 学習の状態には触れない。読むだけの検査。
- 登録は `serve_main.py` の `LEARN_OPS` と `trainer.OPS.setdefault` で行う。

## 候補（8 件）

| ID | 利用者の要望 | 検査関数（モジュール） | 入力 | 配信 op 名 |
| --- | --- | --- | --- | --- |
| W161 | バッチが空きメモリに収まるか | `batch_mem_check`（neo_batch_mem_check） | batches・per_batch_mb・free_mb | utility_batch_mem_check_op |
| W162 | 空きメモリに合うバッチ幅 | `batch_size_fit_check`（neo_batch_size_fit_check） | batch_width・free_gb | utility_batch_size_fit_check_op |
| W163 | バッチ幅の妥当性 | `batch_size_check`（neo_batch_size_check） | width | utility_batch_size_check_op |
| W164 | 文書の ASCII 比 | `ascii_ratio_check`（neo_ascii_ratio_check） | text | utility_ascii_ratio_check_op |
| W165 | BPE の結合数の上限 | `neo_bpe_merge_count_check`（neo_bpe_merge_count_check） | merge_count・vocab_limit | utility_bpe_merge_count_check_op |
| W166 | 評価の課題名の一覧 | `neo_bench_tasks_check`（neo_bench_tasks_check） | tasks | utility_bench_tasks_check_op |
| W167 | 代替文の長さ | `neo_alt_text_len_check`（neo_alt_text_len_check） | alt_text | utility_alt_text_len_check_op |
| W168 | エージェントの記録の一行 | `neo_agent_trace_line_check`（neo_agent_trace_line_check） | line | utility_agent_trace_line_check_op |

## 完了条件

- 8 件の `wire_*.py` と `test_wire_*.py` が試験を通す。
- `assist_ops34.py` と `test_assist_ops34.py` が 8 件の op 名を登録し、非辞書の入力を InputError にする。
- `serve_main.py` に登録ブロックと `LEARN_OPS` 行が入る。
