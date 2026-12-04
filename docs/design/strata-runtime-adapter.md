# Strata連携Runtime MOD（導入機）

> 目的: 外部のローカル推論エンジンStrataを、本プロジェクトのRuntime MODとして連携する方法を定める。Strataは同梱しない。
> 状態: ドラフト
> 最終確認日: 2026-12-04
> 関連: [Runtime Capability Contract](runtime-capability-contracts.md)、[Runtime Export草案](../runtime-export-v1-draft.md)、[ADR-0008](decisions/0008-strata-as-external-runtime-mod.md)

Status: **draft**

## 1. 目的と範囲

本プロジェクトは、Strataで動かせる形のモデルを作り、Strataから利用できる状態にすることを目指します。そのために、Strataへ接続する本プロジェクト所有のRuntime MOD（以下「導入機」）を作ります。

対象範囲:

- 導入機が、利用者の環境にあるStrataを検出し、起動状態と接続先を確認する。
- 導入機が、Strataのローカル APIへ推論要求を送り、結果をFlowへ返す。
- 導入機が、利用者がStrataへ指定したモデルファイルを参照する。

対象外:

- Strataのバイナリ、ソース、モデルファイルを本プロジェクトに同梱・再配布すること。
- Strataの内部実装（内部関数、内部形式）へ依存すること。
- Strataの改変や、Strataのライセンス条件の変更。

## 2. 基本方針

| 項目 | 方針 |
| --- | --- |
| 同梱 | しない。導入機はStrataの公式手順を案内し、利用者が導入する。 |
| 接続方法 | `127.0.0.1` 上のローカルHTTP APIのみ。内部実装へは依存しない。 |
| 導入機のライセンス | 本プロジェクトのライセンス（Apache License 2.0）。導入機のコードは本プロジェクトが持つ。 |
| Strataのライセンス | Strataのライセンス（MIT）に従う。利用者がStrataを導入した時点で、その条件は利用者とStrataの間で適用される。 |
| モデルのライセンス | モデルごとのライセンスに従う。導入機は、モデルの配布条件を表示する。 |
| 公式QA | 導入機の接続部分は、Strataを使わないモックサーバーで試験する。実機の動作は利用者環境で確認する。 |

## 3. 導入機の能力

導入機は、次のCapabilityを提供します。

| Capability | 意味 | Strataの接続先（公開情報に基づく。実装前に確認する） |
| --- | --- | --- |
| `model.text.generate` | テキストを生成する | `POST /v1/chat/completions`（OpenAI互換） |
| `runtime.health` | 起動状態を返す | `GET /health` |
| `runtime.models` | 利用可能なモデル一覧を返す | `GET /v1/models` |

Strataが提供するAnthropic互換の `POST /v1/messages` は、第一版では使いません。接続先を一つに絞り、試験の範囲を小さくするためです。

## 4. 導入と起動の流れ

1. 導入機が、設定されたStrataの接続先（既定は `http://127.0.0.1:8080`）へ `GET /health` を送る。
2. 応答がない場合、導入機は「Strataが未起動、または未導入」と表示する。導入機はStrataを自動で取得・インストールしない。
3. 利用者が公式手順でStrataを導入し、起動する。
4. 導入機は `GET /v1/models` で利用可能なモデルを取得し、Projectの設定に登録する。
5. モデルファイルの配布条件（ライセンス）を表示し、利用者の確認を取ってから登録する。

## 5. 権限と安全

- 導入機は、ローカルの `127.0.0.1` への通信だけを求める。外部の通信先は求めない。
- 導入機は、接続先を `127.0.0.1` 以外に設定しようとした時、警告を表示する。外部公開は、利用者がStrataの `--host` と `api_key` を設定した場合だけ許す。
- APIキーは秘密情報として扱い、Projectファイルへ平文で保存しない（[権限モデル](../architecture-distribution-and-protocol.md)の秘密情報の扱いに従う）。
- 同時実行は既定で1件とする（Strataの既定と同じ）。
- コンテキスト超過の要求は、導入機が送る前に拒否する。

## 6. 試験

通信部分の実装は `tools/strata_adapter/strata_client.py`、試験は `tools/strata_adapter/test_strata_client.py` にあります。実行は `python3 -m unittest discover -s tools/strata_adapter -v` です。

| 試験 | 方法 | Strataが必要か |
| --- | --- | --- |
| 接続と応答の形式 | モックサーバーで `/health`、`/v1/models`、`/v1/chat/completions` を再現する | 不要 |
| 接続失敗時の表示 | 接続先を閉じた状態で要求する | 不要 |
| 権限の確認 | `127.0.0.1` 以外の設定で警告が出ることを確認する | 不要 |
| 実モデルでの生成 | 利用者環境でStrataを起動し、生成結果を確認する | 必要 |

## 7. 未解決事項

- Strataのバージョンを、導入機からどう確認し、どの範囲を動作保証するか。
- `.strata` 形式のモデルを扱うかどうか。第一版では扱わない。
- 画像入力（任意機能）を対象にするかどうか。第一版では対象外とする。
- 公開情報の一部は抽出要約に基づく。Strataの最新の仕様は、実装前に公式文書で確認する。
