# 配線の実装（第十四陣）

> 目的: 純粋関数として既にあるが、画面や操作から呼べない部品を、学習の操作（LEARN_OPS）と画面の入力に配線する。
> 状態: 設計
> 最終確認日: 2026-12-20

## 1. 対象

| ID | 内容 | 試験 |
| --- | --- | --- |
| Z141 | 既存の neo_*_text 関数を、名前を許可リストで指定して呼ぶ学習操作（neo_call）を追加する | core/cmd/mods/train/test_neo_call_op.py |
| Z142 | チャットの添付画像の大きさと種類を、送信前に検査する関数を追加し、段階応答の要求の前に使う | core/cmd/mods/train/test_chat_attach_limits.py |
| Z143 | 雛形と表の画面の試験（U4132） | tools/gui/test_template_table.js |
| Z144 | 第十陣の設計書の状態更新（U10109） | docs/design/wiring-round-10.md |

## 2. 受け入れ条件

- Z141: 許可リストにない名前は拒否する。引数の型が違う時はエラーを返し、例外を外へ出さない。
- Z142: 大きさが上限を超える時と、種類が許可外の時は、送信しない。
- Z143・Z144: 既存の試験が通り、文書検査が通る。

## 3. 実装の結果

| 項目 | 結果 | 試験 |
| --- | --- | --- |
| Z141 neo_call | 実装済み（許可リスト 261 件を定義から生成し、LEARN_OPS と trainer.OPS に登録）。HTTP の実機呼び出しは未確認 | core/cmd/mods/train/test_neo_call_op.py・test_neo_call_serve.py（OK） |
| Z142 添付画像の検査 | 実装済み。上限は画面と同じ 5,000,000 バイトに揃えた（画面の既存試験が値を固定しているため） | core/cmd/mods/train/test_chat_attach_limits.py（OK） |
| Z143 雛形と表の試験 | 実装済み（画面は gui/learn/utility_panel.js） | tools/gui/test_template_table.js（4 件 OK） |
| Z144 第十陣の状態更新 | 実装済み（wiring-round-10.md の 3 節） | 文書検査 |
| Z145 段階応答の上限 | 純粋な上限の関数まで実装（gen_limits.py）。serve_package の生成への配線は未実施 | core/cmd/mods/train/test_serve_gen_limits.py（OK） |
| Z146 学習の保存先 | 実装済み（run_dir.py と train_all_op の run_dir キー） | core/cmd/mods/train/test_run_dir_setting.py（8 件 OK） |

未実施: Z147（neo_call の一覧）、Z148（neo_call の結果の一覧）、Z149（HF の表示の配線）は次の単位の候補。Z145 の生成への配線。

## 4. 追加の対象（第十四陣の後半）

| ID | 内容 | 試験 |
| --- | --- | --- |
| Z145 | 段階応答の上限（最大の文字数と時間）を設定から受け、serve_package の生成に配線する。既にある上限は使い、無いものだけ足す | core/cmd/mods/train/test_serve_gen_limits.py |
| Z146 | 学習の保存先（永続フォルダ）の設定を、学習の要求に配線する。保存先が無い時は既定の場所を使い、存在しない時は作る | core/cmd/mods/train/test_run_dir_setting.py |

受け入れ条件: Z145 は上限を超える要求を途中で止め、done 行を返す。Z146 は保存先を変えても既存の成果物を消さない。

| Z147 | neo_call の許可リストを CLI から一覧で出す（Z141 の後に続けて配線する） | core/cmd/mods/train/test_neo_call_list.py |

| Z148 | neo_call の結果を学習画面の一覧に出す（Z141 の後） | tools/gui/test_neo_call_result.js |
| Z149 | 既存の neo_hf_token_mask_text を、Hugging Face の入力欄の表示に配線する（トークンは全文を出さない） | tools/gui/test_hf_token_mask_wiring.js |
