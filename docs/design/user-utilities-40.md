# 検査の配線（第四十陣）

> 目的: 既に用意された neo 検査（`neo_*_check.py`）を、利用者が呼べる配信 op として配線する。学習画面・補助画面からの入力を、検査の誤りは利用者向けの InputError で返す。
> 状態: 設計中（作業表 W470〜W493 の 24 件を 3 陣に分けて実装する）

## 方針

- 配線の形は既存の wire（`wire_<name>_check.py`）と同じにする。`OP_NAME` は `utility_<name>_check_op`、`run(params)` は辞書の入力を受け取る。
- 省略は空の入力、辞書以外は TypeError、キーの欠落と型違い（bool を含む）は ValueError にする。
- 検査の結果が辞書でない時は `{"result": 値}` に包む。入力は変更しない。
- 配信の登録は `assist_opsN.py` にまとめ、`serve_main.py` の LEARN_OPS に並べる。

## 対象

- 第四十陣（1 batch 目）: dataset_long_row・dataset_name・gpu_percent・gpu_share・gpu_util・grad_clip・grad_clip_status・grad_norm
- 以後の陣: 作業表 W478〜W493 の残り 16 件。

## 受け入れ条件

- 各 wire の試験（`test_wire_<name>_check.py`）が通る。
- `assist_opsN` の試験が、登録された op の一覧と非辞書入力の InputError を確かめる。
- `python3 -c "import serve_main"` が通る。
