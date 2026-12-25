# Issue #141 推論時学習・動的メモリ・重み生成（純粋関数の部分）

## 要約

本書は Issue #141（推論時学習、動的メモリ、重み生成の研究）のうち、副作用を持たない純粋関数の部分を定めます。対象は、指数移動平均（EMA）による状態更新、容量制限付きの辞書メモリ、種ベクトルからの決定的な重み生成、損失履歴からの適応ステップ数の決定です。実装は標準ライブラリ（math）のみで行い、`core/cmd/mods/train/issue141_inftime.py` に置きます。assist_ops からは `core/cmd/mods/train/assist_ops_issue_aa.py` の2操作（`utility_ema`、`utility_memory_write`）として呼び出せます。

実際のモデルの推論時の重み更新や、学習への接続は本書の対象外です。ここで扱うのは数式と状態遷移の正しさだけです。

## 目的

Issue #141 では、推論の途中で少量の情報を取り込み、状態や重みを変えられるかを研究します。その検討の前に、次の性質を単体で確かめられる部品を用意します。

- 観測値を滑らかに取り込む更新則が、入力の範囲で仕様どおりに動くこと。
- 容量を超えた時に、古い情報から順に忘れる記憶の振る舞いが明確であること。
- 同じ種からは常に同じ重みが得られ、再現性があること。
- 損失の変化が小さくなった時点で適応を止める判定が、上限付きで決まること。

これらを純粋関数にすることで、実験の再現や差分の検証を容易にします。

## 対象（Issue #141）

対象は次の5関数です。いずれも `issue141_inftime.py` に定義します。

| 関数 | 役割 |
| --- | --- |
| `ema_update` | EMA の1ステップ更新 |
| `write_memory` | 容量制限付き辞書への書き込み（新しい辞書を返す） |
| `read_memory` | 辞書からの読み出し（無ければ既定値） |
| `generate_weights` | 種ベクトルと係数からの決定的な重み生成 |
| `adapt_steps` | 損失履歴に基づく適応ステップ数の決定 |

加えて、assist_ops への接続用に `assist_ops_issue_aa.py` を置きます。対象外の機能は「未対応」の節に記します。

## 仕様（式）

### EMA 更新 `ema_update(state, x, rate)`

状態 `state`、観測値 `x`、更新率 `rate` に対して、次の式で更新します。

    state' = state + rate * (x - state)

- `rate` は (0, 1] の範囲でなければなりません。0 は更新しないため不可、1 を超えると発散するため不可です。
- `state`、`x`、`rate` は有限の数値（int または float、bool は除く）でなければなりません。
- 違反した場合は `ValueError` を送出します。
- `rate = 1` の時は `x` そのものを返します。

### 辞書メモリ `write_memory(memory, key, value, capacity)`

- 元の辞書は変更せず、書き込み後の新しい辞書を返します。
- 既存キーへの再書き込みは、古い位置から削除し、末尾（最新）へ移します。
- 件数が `capacity` を超えた時は、挿入順で先頭（最古）のキーから削除します。
- `capacity` は 1 以上の int でなければなりません。違反時は `ValueError` を送出します。
- `memory` が dict でない時は `TypeError` を送出します。

挿入順は Python の dict の仕様（挿入順の保持）に依存します。

### 辞書メモリの読み出し `read_memory(memory, key, default=None)`

- キーがあればその値を返し、無ければ `default` を返します。
- `memory` が dict でない時は `TypeError` を送出します。

### 重み生成 `generate_weights(seed_vec, scale)`

種ベクトル `seed_vec` の長さを `n` とし、`i = 0, ..., n-1` について次の式で成分を求めます。

    w_i = scale * sin(seed_vec[i] * (i + 1))

- `seed_vec` は非空のリストで、各要素は有限の数値でなければなりません。
- `scale` は有限の数値でなければなりません。
- 乱数を使わないため、同じ入力からは常に同じ出力が得られます。
- 違反した場合は `ValueError` を送出します。

### 適応ステップ数 `adapt_steps(loss_history, max_steps)`

`max_steps` は 1 以上の int、`loss_history` は有限の数値のリストです。判定は次の順で行います。

1. `max_steps` が不正なら `ValueError`。
2. `loss_history` が 2 件未満なら、比較できないため 1 を返します。
3. 直近 2 件の損失の差の絶対値が `1e-4` 未満なら、収束とみなします。この時は実行済みステップ数 `len(loss_history) - 1` を、1 以上かつ `max_steps` 以下に丸めて返します。
4. 収束しなければ `max_steps` を返します。

`1e-4` との比較は厳密な不等号（未満）です。浮動小数点の誤差を避けるため、試験では閾値のちょうど上の差を用います。

### assist_ops 操作

| 操作名 | 入力（dict） | 出力（dict） |
| --- | --- | --- |
| `utility_ema` | `state`、`x`、`rate` | `state`（更新後の値） |
| `utility_memory_write` | `memory`、`key`、`value`、`capacity` | `memory`（書き込み後の辞書） |

- `params` が dict でない時は `TypeError` を送出します。
- 必要なキーが無い時は、日本語のメッセージ「必要なキーがありません」を含む `ValueError` を送出します。
- 値の検証は下位の純粋関数に任せ、その `ValueError` をそのまま伝えます。

## 試験

試験は `test_issue141_inftime.py` と `test_assist_ops_issue_aa.py` に置きます。実行は次のとおりです。

    cd core/cmd/mods/train && python3 -m unittest test_issue141_inftime test_assist_ops_issue_aa -q

試験の観点は次のとおりです。

- EMA：基本式、`rate = 1` での観測値への一致、`state = x` での不変、`rate` の境界外（0、1 超）の拒否、非有限値の拒否、bool の拒否。
- 辞書メモリ：元の辞書が変わらないこと、容量超過時に最古から消えること、再書き込みで最新位置へ移り件数が増えないこと、容量 1 の動作、容量 0 の拒否、dict 以外の拒否。
- 読み出し：既存キー、無いキーの既定値、dict 以外の拒否。
- 重み生成：式どおりの値、決定性、長さの一致、scale = 0 の時の零ベクトル、空リストと非有限 scale の拒否。
- 適応ステップ数：空と 1 件の履歴、収束時の戻り値、非収束時の `max_steps`、閾値のちょうど上の判定、収束時の上限、`max_steps = 0` の拒否、非有限損失の拒否。
- assist_ops：操作表の名前と関数の対応、入力 dict の非変更、容量超過の反映、dict 以外・キー不足の拒否、日本語メッセージ。

試験の実行結果は、`Ran 42 tests` で `OK` となることを確認しています。

構文の確認は次のコマンドで行います。

    cd core/cmd/mods/train && python3 -m py_compile issue141_inftime.py assist_ops_issue_aa.py

## 設計上の判断

- 純粋関数のみとし、外部状態、時刻、乱数を使いません。これにより、同じ入力から同じ出力が得られ、試験が安定します。
- 検証は関数の入口で行い、不正な値を計算に流しません。エラーの種類は、型の誤りは `TypeError`、値の範囲の誤りは `ValueError` に分けます。ただし、重み生成と EMA の入力の型誤りは、仕様どおり `ValueError` としています。
- `write_memory` は元の辞書を変更せず、新しい辞書を返します。これにより、呼び出し側が履歴を保持しやすくなります。
- `adapt_steps` の収束時の戻り値は、実行済みステップ数を上限 `max_steps` で丸めた値です。Issue の記述は「停止する」ことを示すのみで戻り値の数え方を定めていないため、この解釈を採用しました。

## 未対応

次の項目は本書の対象外であり、実装も試験もしていません。

- 実際のモデルの推論時の重み更新は行いません。`generate_weights` の出力を実モデルの重みに適用することはありません。
- 学習への接続は行いません。EMA の状態や辞書メモリを学習の損失や勾配に結び付けることはありません。
- 動的メモリを推論の文脈（トークン列や注意機構）へ組み込むことはありません。
- 適応ステップ数の判定を、実際の推論ループの早期停止に使うことはありません。
- 閾値 `1e-4`、`rate` の範囲、既定値などは固定値です。実験に応じた設定化は今後の課題です。
- 重み生成の式は研究用の一例であり、初期化としての妥当性や分布の性質は検証していません。

これらを扱う場合は、別の設計書で仕様、試験、評価方法を定めてから実装します。

## 関連ファイル

- `core/cmd/mods/train/issue141_inftime.py`：純粋関数の本体。
- `core/cmd/mods/train/test_issue141_inftime.py`：単体試験。
- `core/cmd/mods/train/assist_ops_issue_aa.py`：assist_ops への接続（`OPS` 表）。
- `core/cmd/mods/train/test_assist_ops_issue_aa.py`：接続部の単体試験。
- `docs/design/issue-141-inftime.md`：本書。
