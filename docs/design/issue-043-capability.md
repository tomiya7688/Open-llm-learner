# モデルの能力の抽象化と照合（Issue #43）

> 状態: 実装済み（純粋な標準ライブラリの照合部品と、配信 op の登録）

## 要約

モデルを「Transformer」や「テキスト生成器」として扱わず、能力（capability）の提供者として扱います。
モデルは能力ごとに 0〜5 の水準を宣言し、タスクは必要な能力と最低水準を宣言します。
照合部品は、タスクに対してどの能力が足りないかを示し、要求を満たすモデルを水準の合計の多い順に並べます。
宣言はただのデータであり、この設計はモデルの読み込みも推論の実行も行いません。

## 目的

Issue #43 の目的は、Core と Flow から特定のアーキテクチャ名への依存を外すことです。
製品はテキスト中心ですが、LLM を前提にせず、タスク（Task）を先に考えます。
そのため、モデルの宣言に Transformer 固有の必須項目を置かず、能力の名前と水準だけで接続できるようにします。

この段階では、最も小さい部品を作ります。
能力の名前の固定一覧、宣言の検査と作成、タスクの要求との照合、要求を満たすモデルの並べ替えです。
後続の Runtime MOD や Training MOD は、この部品を使って自分の能力を宣言できます。

## 対象（Issue #43）

Issue #43 の「初期 Capability」は次の十個です。

- model.text.generate
- model.text.transform
- model.code.transform
- model.text.classify
- model.text.extract
- model.text.fill
- model.rank
- model.decision.evaluate
- model.embedding.create
- model.score

この部品が持つ能力の名前は、画面の選択欄と日本語の表示に合わせた八個です（翻訳、要約、校正、チャット、検索、分類、コード、長文）。
Issue の英語名との対応づけは、後続の作業で決めます。
この設計で作るのは、名前の一覧と照合の仕組みだけです。
Issue の完了条件のうち、Model Builder の表示や Core からの接続は、この作業の対象外です。

## 仕様

### 能力の名前

能力の名前は `CAPABILITY_NAMES` という固定の組です。
宣言と要求は、この一覧にある名前だけを使えます。
一覧にない名前は ValueError になります。
名前の追加は、この一覧を更新する作業として扱います。

### 水準

水準は整数で、0 から 5 までです。
0 は能力がないことを表します。
bool は整数として扱わず、拒否します。
範囲外の値と整数でない値は ValueError になります。

### 宣言（record）

`make_record(model, capabilities)` は、次の形の辞書を返します。

- `model`: モデルの名前（文字列）
- `capabilities`: 能力の名前から水準への辞書（入力の複製）

モデルの名前が文字列でない時、能力が辞書でない時、名前や水準が誤る時は ValueError になります。
入力の辞書は変更しません。

### 照合

`match(record, required)` は、宣言が要求を満たすかを調べます。
要求は、能力の名前から必要な最低水準への辞書です。
宣言にない能力は水準 0 として扱います。
戻り値は `{"ok": bool, "missing": [...]}` です。
`missing` の各要素は `{"name", "have", "need"}` で、名前の昇順に並びます。
要求が空なら、常に `ok` が True になります。

### 候補の並べ替え

`best_models(records, required)` は、要求を満たすモデルの名前の一覧を返します。
並べ方は、宣言の水準の合計の降順です。
合計が同じ時は、名前の昇順にします。
`records` は、モデルの宣言の一覧です。
一覧でない時や、各要素が `model` と `capabilities` を持たない時は ValueError になります。

### 配信 op

`assist_ops_issue_bf.OPS` は、`utility_capability_match` という op 名を一つ持ちます。
この op は `run_capability_match(params)` を呼びます。

- 入力: `{"records": [...], "required": {...}}`
- 出力: `{"best": [モデルの名前, ...]}`

入力が辞書でない時は TypeError です。
`records` や `required` の鍵がない時、各宣言が誤る時は ValueError です。
各宣言は `make_record` で検査してから照合します。

### 宣言は データ

モデルの宣言は、コードの実行を伴わない辞書のデータです。
照合は、宣言の値を読むだけです。
宣言の中身によって、読み込みや外部の呼び出しが起きることはありません。

### コメントの書式

新規の関数には、日本語の JSON 風コメント（責務・処理・引数・戻り値・副作用・エラー）を宣言の直前に付けます。
内部の説明は日本語の通常コメントで書きます。

## 試験

試験は標準ライブラリの `unittest` で行います。
実行は `core/cmd/mods/train` の中で行います。

- `test_capability_match.py`: 名前の一覧、宣言の作成と複製、誤った名前・水準・型の拒否、照合の結果と並び、候補の並べ替え、要求の辞書を変えないことを確かめます（十八件）。
- `test_assist_ops_issue_bf.py`: 配信 op の登録、正常な入力での結果、TypeError と ValueError の扱いを確かめます（八件）。

確認の手順は次のとおりです。

1. `cd core/cmd/mods/train && python3 -m unittest test_capability_match test_assist_ops_issue_bf -q` を実行し、OK を確かめます。
2. `python3 -m py_compile capability_match.py assist_ops_issue_bf.py` を実行し、構文の誤りがないことを確かめます。

## 未対応

- モデルは読み込みません。この部品は、宣言の辞書を比べるだけです。
- ベンチマークは実行しません。水準の値は、宣言者が与えたデータをそのまま使います。水準が実際の性能と合うかは検証しません。
- 宣言の水準を、測定値から自動で決める仕組みはありません。
- Issue #43 の英語の能力名（model.text.generate など）との対応づけは決めていません。
- Runtime MOD や Training MOD による能力の宣言は、まだ接続していません。
- Project や Flow が能力で接続する仕組みは作っていません。
- Model Builder で、生成以外のタスクを一級の表示として出す作業は含みません。
- 非テキストから非テキストへの仕様は、この部品の対象外です。Core には入れません。
- 同じ能力を複数の Runtime が公開する場合の優先順位は決めていません。並べ替えは合計と名前だけを使います。
- 水準の単位や、能力ごとの意味づけ（何を満たせばどの水準か）は定めていません。
- 画面の表示や選択欄の見た目は、この作業の対象外です。
