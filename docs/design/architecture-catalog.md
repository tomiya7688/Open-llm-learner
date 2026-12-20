# 言語処理の構造の一覧（2017〜2025）

> 目的: Transformer の代替になりうる構造を、発表年と特徴つきで一覧にし、学習の arch として使えるようにする。
> 状態: 設計（一覧の定数と探索は実装済み。S4・Hyena・RWKV・RetNet・Mamba・xLSTM・Mamba-2・TTT・Gated DeltaNet・Titans・RWKV-7・H-Net は学習の arch として実装済み。残りは未実装）
> 最終確認日: 2026-12-20

## 1. 一覧

| 名前 | 発表年 | 特徴 | 学習の arch |
| --- | --- | --- | --- |
| Transformer | 2017 | Attention による文脈処理 | 実装済み（transformer） |
| S4 | 2021 | 状態空間モデルによる長文処理 | 実装済み（s4） |
| Hyena | 2023 | 長距離畳み込み演算 | 実装済み（hyena） |
| RWKV | 2023 | RNN と線形 Attention の融合 | 実装済み（rwkv） |
| RetNet | 2023 | 並列処理と再帰処理の両立 | 実装済み（retnet） |
| Mamba | 2023 | 選択的状態空間モデル | 実装済み（mamba） |
| xLSTM | 2024 | LSTM の抜本的な改良 | 実装済み（xlstm） |
| Mamba-2 | 2024 | 状態空間モデルの演算効率改善 | 実装済み（mamba2） |
| TTT | 2024 | 推論中に内部記憶を学習 | 実装済み（ttt） |
| Gated DeltaNet | 2024 | ゲート付きの記憶更新 | 実装済み（gated_deltanet） |
| Titans | 2025 | ニューラル長期記憶 | 実装済み（titans） |
| RWKV-7 | 2025 | 高度な動的状態更新 | 実装済み（rwkv7） |
| H-Net | 2025 | 動的な文字列分割と階層処理 | 実装済み（hnet） |

補足: GRU と N-gram は、この一覧の外の既存の学習の構造（gru・ngram）として別に実装済みです。

## 2. 実装の方針

- 一覧の参照は core/cmd/mods/train/arch_catalog.py の ARCHS と find_arch を使う（試験は test_arch_catalog.py）。
- 未実装の構造は、学習の arch に指定された時に「未実装」のエラーを返す。黙って別の構造に変えない。
- 各構造は、同じ学習の入口（train）と生成の入口を通す。構造ごとに、小さな設定で学習・保存・生成の試験を持つ。

## 3. 作業の分け方

未実装の 12 構造は、1 構造を 1 単位（約 400 行）として作業表に登録する（AR01〜AR12）。実装の順番は、利用者の使い方の優先度（長文・低資源・推論の速さ）で決める。
