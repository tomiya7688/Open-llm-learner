# Strata への接続口の仕様

> 目的: Strata へ送る要求の形と、Strata から受ける応答の読取りの約束を定める。実機への接続の方法は扱わない。
> 要約: 要求は OpenAI 互換の chat の形（`model` と `messages`）で作ります。応答は、最初の候補の本文（`choices[0].message.content`）を取り出します。欠けた鍵や形の違う応答は、成功扱いにせず `ValueError` で知らせます。通信は行わず、辞書の作成と読取りだけを純粋関数（`core/cmd/mods/train/strata_contract.py`）で行います。
> 状態: 設計中
> 最終確認日: 2026-12-16
> 関連: [Strata連携Runtime MOD（導入機）](strata-runtime-adapter.md)

## 1. 範囲

この文書は接続の約束だけを扱います。次は範囲外です。

- 実機の Strata への接続、ポートの開き方、認証の方法
- 応答の時間の測定（判断ラベルの秒数は [導入機の設計](strata-runtime-adapter.md) にあります）
- 接続できない時や時間切れの扱い（導入機の設計に従います）

## 2. 要求の形

`build_request(model_id, prompt)` は次の辞書を返します。

| 鍵 | 値 |
| --- | --- |
| `model` | 模型の名前（空でない文字列。既定は `strata`） |
| `messages` | 利用者の入力を一件だけ入れた列。役割は `user` |

- `model_id` と `prompt` は、前後の空白を落としてから使います。
- どちらかが文字列でない、または空（空白だけを含む）の時は `ValueError` を出します。

## 3. 応答の読取り

`parse_response(body)` は、Strata の応答の辞書を次の形に読み替えます。

| 戻り値の鍵 | 中身 |
| --- | --- |
| `text` | `choices[0].message.content` の本文（文字列） |
| `finish_reason` | `choices[0].finish_reason`。無ければ `None` |

次の時は `ValueError` を出します。

- 応答が辞書でない（`None`・文字列・列など）
- `choices` が無い、空の列、または列でない
- `choices[0]` に `message` が無い、または辞書でない
- `message.content` が文字列でない、または無い

## 4. 試験

試験は `core/cmd/mods/train/test_strata_contract.py` にあります。実行は次のとおりです。

```text
cd core/cmd/mods/train && python3 -m unittest test_strata_contract -v
```

試験は外部へ接続しません。入力の辞書だけを使い、正しい形と欠けた形の両方を確かめます。
