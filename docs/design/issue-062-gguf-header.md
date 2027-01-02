# GGUF のヘッダ検査（Issue #62）

> 状態: 実装済み（純粋関数としての検査のみ。ファイル読込・テンソル読込・llama.cpp 実行は未対応）

## 要約

本書は、Canonical model を llama.cpp で直接利用できる Runtime Export として出力する前段の検査を定めます。対象は GGUF ファイルの先頭 24 バイト（マジック・版・テンソル件数・metadata 件数）です。検査は `core/cmd/mods/train/gguf_header.py` の `check_header` が行い、バイト列だけを受け取って dict を返します。学習画面からは `assist_ops_issue_bj.py` の `utility_gguf_header` 操作として呼び出します。形式の問題は例外にせず `problems` に日本語で並べます。ファイルの読込、テンソルの読込、llama.cpp の実行は本書の範囲に含めず、§6 の未対応に記します。

> 実機の試験（llama.cpp でのロードと推論）の結果:
> - 確認済み: 公開の GGUF モデル（ggml-org/models の stories260K.gguf、1.1MB）を、この環境の llama.cpp（CPU ビルド、llama-cli）で読み込み、本文を生成した（終了コード 0）。`utility_gguf_header` の検査は、その先頭 24 バイトで問題なし（版 3・テンソル 48・メタデータ 19）。壊れた版（0）は問題として検出した。
> - 未検証: アプリ自身の書き出し（`trainer.write_gguf` / `export_gguf`）の出力。この処理は torch を要し、この環境の空き（約 2.5GB）では torch を入れられないため、動かせなかった。完了条件（アプリの出力を llama.cpp でロード・推論）は、まだ満たしていない。

## 1. 目的

Issue #62 の目的は、Canonical model を llama.cpp が読める GGUF として Runtime Export することです。Runtime Export は Weight 原本から独立した成果物であり、出力前に GGUF の形式が正しいかを機械的に確かめる必要があります。

本書の対象は、その中の最も小さな一歩である「GGUF 先頭のヘッダが規格どおりかを判定する関数」です。ヘッダが正しくないファイルを後段（metadata の書出し、量子化、llama.cpp への読込）へ渡さないための入口として使います。

本書は次の二点を満たすために作ります。

- 外部ランタイムに依存せず、標準ライブラリだけで試験できること。
- 判定結果を dict で返し、学習画面の操作として既存の `assist_ops_*` と同じ形で呼べること。

## 2. 依存と位置づけ

Issue #62 の依存は次の二つです。

- Runtime Exporter MOD 共通 API Issue
- 共通 GGUF Conversion / Quantization MOD Issue

本書の検査関数は、これらの共通 API に依存しません。共通 API が整う前でも、バイト列さえあれば単独で動きます。後段の exporter は、出力した GGUF を読み戻して `check_header` を通す使い方を想定します。

Runtime Export と Weight 原本の独立は、本書の検査では直接扱いません。検査関数は入力を読むだけで、原本を書き換えません。

## 3. 対象（Issue #62）

Issue #62 の出力は次のとおりです。

- GGUF
- metadata
- optional quantization variants
- runtime-export metadata

このうち本書が扱うのは、GGUF の先頭ヘッダの検査だけです。metadata の本体、量子化の変種、runtime-export metadata は後続の作業で扱います。

Issue #62 の完了条件は次のとおりです。

- exported artifact を llama.cpp でロード・推論できる。
- Runtime Export と Weight 原本が独立している。

本書はこの完了条件を満たしません。ヘッダの形式が正しいことを確かめる入口を作るだけです。完了条件の確認は実機の試験で行い、本書では未検証として扱います。

## 4. 仕様

### 4.1 ヘッダの配置

GGUF のヘッダは先頭 24 バイトに次の順で並びます。数値はすべてリトルエンディアンです。

| バイト位置 | 型 | 項目 | 規則 |
| --- | --- | --- | --- |
| 0〜3 | 4 バイト | マジック | `b"GGUF"` と一致すること |
| 4〜7 | uint32 LE | 版 | 2 か 3 であること |
| 8〜15 | uint64 LE | テンソル件数 | 0 以上 1,000,000 以下 |
| 16〜23 | uint64 LE | metadata の kv 件数 | 0 以上 1,000,000 以下 |

ヘッダの後ろに続く内容（metadata の本体やテンソルの情報）は、本書の検査の対象外です。

### 4.2 関数 `check_header`

関数の入出力は次のとおりです。

- 引数 `data`: bytes。GGUF ファイルの先頭部分。
- 戻り値: dict。キーは `magic_ok`（bool）、`version`（int）、`tensor_count`（int）、`metadata_count`（int）、`problems`（日本語の文字列の list）の五つです。

`data` が bytes でない時は、形式の問題ではなく呼び出しの誤りとして `ValueError`（日本語）を送出します。文字列や None を渡した時がこれに当たります。

### 4.3 判定の規則

判定は次の順に行い、問題はすべて `problems` に追加します。途中で打ち切らず、一度の呼び出しで全部の問題を返します。

1. 長さが 24 バイト未満なら「ヘッダが 24 バイト未満です」という問題を入れます。
2. 4 バイト以上あれば先頭 4 バイトを `GGUF` と照合します。一致しなければ `magic_ok` は False になり、「マジックが GGUF ではありません」を入れます。
3. 8 バイト以上あれば版を読みます。2 か 3 でなければ「未対応の版です」を入れます。
4. 24 バイトそろっている時だけ、テンソル件数と metadata 件数を読みます。各件数は 0 未満か 1,000,000 を超える時に問題にします。上限を超えた時も、読んだ値は戻り値に残します。

### 4.4 短い入力の扱い

24 バイト未満の入力は例外にせず、読めた範囲で判定します。

- 読めなかった件数（テンソル件数と metadata 件数）は 0 のままにします。
- 版は 8 バイト未満なら読めないので 0 のままにします。
- マジックは 4 バイト未満なら読めないので `magic_ok` は False のままにします。

空の入力は、長さの問題だけが入り、件数は 0 になります。

### 4.5 操作としての仕様

学習画面からは `assist_ops_issue_bj.py` の `OPS` を通して呼びます。

- 操作名は `utility_gguf_header` です。
- 引数は dict で、キー `data_hex` に 16 進文字列を入れます。
- 戻り値は `{"header": check_header の結果}` です。
- `params` が dict でなければ `TypeError` を送出します。
- `data_hex` の欠落、文字列でない値、16 進として読めない文字列（桁数が奇数の時を含む）は、`ValueError`（日本語）を送出します。

ヘッダの形式の問題は例外にせず、`header.problems` に入れて返します。例外になるのは、呼び出しの形式が誤っている時だけです。

### 4.6 純粋性

検査関数は次の副作用を持ちません。

- ファイルを開かず、読まず、書かない。
- ネットワークに接続しない。
- 外部のプロセスや llama.cpp を起動しない。
- 入力の bytes を変更しない。

このため、同じ入力には常に同じ結果を返し、標準ライブラリだけで試験できます。

## 5. 試験

試験は標準ライブラリの `unittest` で行います。実行は `core/cmd/mods/train` で次のコマンドを使います。

```
python3 -m unittest test_gguf_header test_assist_ops_issue_bj -q
```

文法の確認は次のコマンドで行います。

```
python3 -m py_compile gguf_header.py assist_ops_issue_bj.py
```

### 5.1 試験の内容

`test_gguf_header.py` は、次の観点で `check_header` を確かめます。

- 版 2 と版 3 が問題なく通ること。
- テンソル件数と metadata 件数が、リトルエンディアンの uint64 として読めること。
- ヘッダの後ろの余分なバイトが無視されること。
- 件数 0 が正しい値として扱われること。
- マジックの誤り、版 1 と版 4 の拒否、件数の上限超えが問題として報告されること。
- 件数が上限ちょうどの時は問題にならないこと。
- 複数の問題が一度に全部並ぶこと。
- 空の入力と 24 バイト未満の入力で、件数が 0 のままになること。
- 短くてもマジックが読めれば照合されること。
- str と None が `ValueError` になること。

`test_assist_ops_issue_bj.py` は、次の観点で操作を確かめます。

- `OPS` が操作名 `utility_gguf_header` を `run_gguf_header` に対応させること。
- 正しい 16 進でヘッダの結果が `header` に入ること。
- 大文字の 16 進も読めること。
- 問題のある版が例外にならず `problems` に入ること。
- dict 以外の `params` が `TypeError` になること。
- 欠落・型の誤り・16 進の誤りが `ValueError` になること。

### 5.2 試験の結果

試験の件数は、`test_gguf_header.py` が 14 件以上、`test_assist_ops_issue_bj.py` が 6 件以上です。実行結果の件数と合否は、実装の作業の完了報告に記します。

### 5.3 実機の試験

llama.cpp でのロードと推論は、本書の試験には含みません。実機で行う場合の手順は次のとおりです。

1. exporter が出力した GGUF を読み、先頭 24 バイトを 16 進で取り出します。
2. `utility_gguf_header` に渡し、`problems` が空であることを確かめます。
3. llama.cpp で同じファイルをロードし、推論が完了することを確かめます。

手順 3 は実機が必要なため、この環境では実行できません。実行していない時は「未検証」と書きます。

## 6. 未対応

本書は次の事項を扱いません。

- **ファイルの読込をしない。** `check_header` はバイト列だけを受けます。パスを受けて開く関数は作りません。ファイルから先頭を読む処理は、呼び出し側の責務とします。
- **テンソルの読込をしない。** テンソルの名前、型、形状、データ位置は読みません。テンソル件数は数としてだけ扱います。
- **llama.cpp を実行しない。** ロードや推論は行いません。完了条件の確認は実機の試験に任せ、本書では未検証とします。
- **metadata の本体を検査しない。** kv の並びや値の型は読みません。metadata 件数は数としてだけ扱います。
- **量子化の変種を扱わない。** Issue #62 の optional quantization variants は、共通の GGUF Conversion / Quantization MOD の範囲です。
- **runtime-export metadata を作らない。** 出力時の付随情報は後続の作業で定めます。
- **版 2 と版 3 以外を扱わない。** 将来の版が出た時は、対応を拡張する設計書の更新が必要です。
- **ヘッダの後続の整合性を確かめない。** テンソル件数と実際のテンソル情報の数の一致は確かめません。
- **Weight 原本との独立性は検査しない。** Runtime Export と Weight 原本が独立していることは、出力処理の設計で扱います。

## 7. 関連

- 共通の作業規則: `.claude/cloud-rules/WORKFLOW.md`
- コメント規則: `.claude/cloud-rules/COMMENT_RULES.md`
- 既存の GGUF 関連の設計: `docs/design/gguf-quantization-distribution.md`
- 目次: `docs/README.md`
