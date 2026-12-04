# ADR-0006: CoreはGoで実装し、MODとはstdio・JSONで通信する

> 目的: Coreの実装言語とMODとの通信方式を記録する。
> 状態: 採用
> 最終確認日: 2026-12-04

- 状態: 採用
- 日付: 2026-12-04（記録日。元の合意日は未記録）
- 関連: [Architecture §11](../../architecture-distribution-and-protocol.md)、[MOD Protocol v1](../../mod-protocol-v1.md)

## 背景

Coreは軽量で、どのOSでも扱いやすい必要がある。MODは任意の言語で実装できる必要がある。

## 決定

アプリケーション・CoreはGoで実装する。CoreとローカルMODの通信は、標準入出力とJSONメッセージで行う（NDJSON）。

## 検討した選択肢

1. 採用案: Go Core + stdio・JSON。利点は、MODの言語を選ばず、Coreを単一の実行ファイルにしやすいこと。欠点は、通信の型を自前で保つ必要があること。
2. 却下案: Core内でPythonを埋め込む。利点は、学習系との統合が簡単なこと。欠点は、Coreに配布・依存関係の問題を持ち込むこと（[ADR-0005](0005-self-contained-official-distribution.md)に反する）。

## 結果

- MODプロトコルの仕様は [MOD Protocol v1](../../mod-protocol-v1.md) に定める。
