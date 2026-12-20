# 利用者の補助機能の配線（第五十陣: チェックポイントと CLI）

> 目的: 想定利用者が、途中保存（チェックポイント）の数・容量・間隔を自分で制限し、CLI のオプションを正しく指定できるようにするため、未配線の検査を配信 op にする。
> 状態: 設計中（候補の表。実装は各 W 番号の単位で行う）
> 最終確認日: 2026-12-20

## 背景

利用者（一般の利用者、限られた VRAM・RAM・ストレージの利用者）は、長い学習を途中で止めて再開することが多い。チェックポイントは 1 件が大きいため、件数・容量・間隔の上限を検査してから保存する必要がある。CLI のフラグ名と安全な実行コマンドも、誤りを先に知らせる必要がある。

## 候補（W217〜W224）

| 番号 | 検査 | 配信 op | 利用者に必要な理由 |
| --- | --- | --- | --- |
| W217 | ckpt_count_check | utility_ckpt_count_check_op | 保存件数の上限（件数・1 以上）を超えないか確かめる |
| W218 | ckpt_disk_check | utility_ckpt_disk_check_op | 空き容量が足りるか確かめてから保存する |
| W219 | ckpt_file_check | utility_ckpt_file_check_op | 保存ファイル名の規則に合うか確かめる |
| W220 | ckpt_interval_check | utility_ckpt_interval_check_op | 保存の間隔（ステップ数）が有効か確かめる |
| W221 | checkpoint_every_check | utility_checkpoint_every_check_op | 「何ステップごとに保存するか」の入力を確かめる |
| W222 | checkpoint_size_check | utility_checkpoint_size_check_op | 1 件の大きさの見積もりが上限内か確かめる |
| W223 | cli_flag_name_check | utility_cli_flag_name_check_op | CLI のフラグ名（`--` で始まる）の誤りを先に知らせる |
| W224 | cmd_safety_check | utility_cmd_safety_check_op | 実行するコマンドが安全な範囲か確かめる |

## 扱い

- 各 wire は `wire_*.py` と試験で作り、登録は `assist_opsN.py` で行う。
- 検査の中身（neo_*）は変えない。配線だけを行う。
- 試験のための水増しはしない。
