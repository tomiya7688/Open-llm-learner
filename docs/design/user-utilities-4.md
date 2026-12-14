# 関税の計算の確認（U2305）の設計

> 目的: 利用者が入力した課税価格と税率から、関税額と合計、消費税の確認用の額を求める部品を作ります。
> 状態: 実装済み（作業単位 U2305）
> 最終確認日: 2026-12-14

## 要約

- 実装は `core/cmd/mods/train/customs_tools.py`、試験は `core/cmd/mods/train/test_customs_tools.py` です。
- 標準ライブラリだけを使い、計算は `Decimal` で行います。
- 税率は利用者が入力する値です。税率の表は持ちません。
- 関税額と消費税の確認額は、円未満を切り捨てます（`ROUND_DOWN`）。

## 関数

- `customs_duty(taxable_value, duty_rate_percent)`: 課税価格（0 以上）と税率（％、0 以上 100 以下）から、次を返します。
  - `duty`: 関税額（課税価格 × 税率 ÷ 100 の円未満切り捨て）
  - `total`: 課税価格と関税額の合計
  - `display`: 日本語の1行の表示文
- `consumption_tax_on_total(taxable_value, duty, rate_percent)`: 税込み課税価格（課税価格と関税額の合計）に税率を掛けた、消費税の確認用の額を返します。申告の税額そのものではありません。

## 入力の検査

- 課税価格・関税額が負の値の場合は `ValueError` です。
- 税率が 0 未満、または 100 を超える場合は `ValueError` です。
- 数でない値（bool・文字・nan・inf）は `ValueError` です。
