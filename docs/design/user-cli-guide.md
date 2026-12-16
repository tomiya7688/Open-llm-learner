# 利用者向けの CLI の使い方（補助機能と取得の手順）

> 目的: 画面を使わない利用者が、いま実際に動くコマンドだけで、Hugging Face の取得に使う引数を確かめられるようにする。
> 状態: 設計中
> 最終確認日: 2026-12-15

## 要約

- 載せるコマンドは、この設計書を書いた時点で実際に実行して出力を確かめたものだけです。作っていないコマンドは書いていません。
- 実行できるのは `core/cmd/mods/train/hf_cli_args.py` です。引数の `--repo`・`--revision`・`--out-dir` を読み、結果を四行で表示します。通信とファイルの読み書きはしません。
- トークンは `HF_TOKEN` の環境変数だけで受け付けます。コマンドライン引数の `--token` は拒否します。表示は「トークンが設定されているか」の真偽値だけで、値は表示しません。
- `--help` は対応していません。指定すると「不明な引数です」と出て、終了コードは 2 になります。
- 補助機能（勝敗・風・出席など、U3701・U3702 の op）は、学習画面から呼ぶ形です。CLI のコマンドは、今のところありません。

## 前提

- 作業の場所は、リポジトリのルート（`Open-llm-learner`）です。
- `python3` が必要です。

## 実行できるコマンド

### 引数の読み方を確かめる（配布元を指定する）

```
python3 core/cmd/mods/train/hf_cli_args.py --repo org/model
```

出力（実際に実行した結果）:

```
repo=org/model
revision=main
out_dir=hf_out
token_set=False
```

- `--repo` は必須です。`組織名/モデル名` の形で指定します。
- `--revision` を省略すると `main` になります。
- `--out-dir` を省略すると `hf_out` になります。

### 出力先と版を指定する

```
python3 core/cmd/mods/train/hf_cli_args.py --repo=org/model --out-dir=out1
```

出力（実際に実行した結果）:

```
repo=org/model
revision=main
out_dir=out1
token_set=False
```

`--name=値` と `--name 値` の両方の形を受け付けます。

### トークンの有無を確かめる

```
HF_TOKEN=dummy-value python3 core/cmd/mods/train/hf_cli_args.py --repo org/model
```

出力（実際に実行した結果。`token_set` が `True` になり、トークンの値は出ません）:

```
repo=org/model
revision=main
out_dir=hf_out
token_set=True
```

`dummy-value` は説明用の値です。実際のトークンを、コマンドの履歴に残る形で書かないでください。

## 誤った引数の場合

誤りは標準エラーに出て、終了コードは 2 です。

| 実行したコマンド | 出力（実際に実行した結果） |
| --- | --- |
| `python3 core/cmd/mods/train/hf_cli_args.py` | `--repo は必須です` |
| `python3 core/cmd/mods/train/hf_cli_args.py --repo org/model --token x` | `不明な引数です（--repo・--revision・--out-dir のみ指定できます）` |
| `python3 core/cmd/mods/train/hf_cli_args.py --help` | `不明な引数です（--repo・--revision・--out-dir のみ指定できます）` |

`--help` の表示は、まだ用意していません。使い方は、この文書の例を見てください。

## 補足

- 引数の読み方は `hf_cli_args.py` の `parse_args` の関数で、`main` はその結果を表示するだけです。`main` は `argv` と `environ` を引数で受け取れるため、別のプログラムから同じ関数を呼べます。
- 補助機能の入力（U3701・U3702 の表）は、CLI のコマンドとしては呼べません。学習画面の op として呼ばれます。

## 関連

- [利用者の補助機能の配線（第十二陣）](user-utilities-12.md)
- [Hugging Face 取得の CLI（利用者のトークン入力）](user-utilities-12.md)（U3724 の節）

## この単位で実際に動かしたコマンド（第二・V4110）

画面を使わない利用者や確認する人が、同じコマンドを自分の環境で動かせるようにしました。下の出力は、この単位で実際に動かした結果を切り詰めたものです。作業フォルダはリポジトリの最上位です（`core/cmd/mods/train` の試験だけ、その中で動かします）。

### 1. GPU の空き容量を読む試験

```text
cd core/cmd/mods/train && python3 -m unittest test_gpu_yield_read -q
```

出力（末尾 3 行）:

```text
Ran 7 tests in 0.000s

OK
```

### 2. Strata の接続口の試験

```text
cd core/cmd/mods/train && python3 -m unittest test_strata_contract -q
```

出力（末尾 3 行）:

```text
Ran 7 tests in 0.000s

OK
```

### 3. 人物像の足りない要素と年齢の照合

```text
python3 tools/cloud/check_persona_gaps.py
```

出力（末尾 3 行）:

```text
user-personas-24.md M26: OK
合計 92 件: OK 92、要確認 0、リンク切れ 0
年齢の照合: 1800 人中、一致 1800 人（要確認は上の一覧に含む）
```

### 4. 作業表・設計書・人物像・リンクの一括検査

```text
bash tools/cloud/run_all_checks.sh
```

出力（末尾 3 行）:

```text
PASS 人物像（check_persona_gaps.py）
PASS リンク（変更した設計書 4 件）
合計: PASS 4 件、FAIL 0 件
```

### 5. 接続口の文書のリンク検査

```text
python3 tools/check_links.py docs/design/strata-connection.md
```

出力（先頭 3 行）:

```text
[
  {
    "document": "docs/design/strata-connection.md",
```

### 6. 学習率の比較の表の試験（JavaScript）

```text
cd tools/gui && node --test test_lr_result_table.js
```

出力（抜粋: 結果の行）:

```text
# pass 8
# fail 0
```
