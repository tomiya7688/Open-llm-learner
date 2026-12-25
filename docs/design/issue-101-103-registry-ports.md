# 手法の登録簿と端子の型検査（Issue #101・#103）

> 状態: 実装済み（標準ライブラリのみ・純粋な関数）

## 要約

この文書は、Issue #101（手法の登録簿）と Issue #103（Composition の端子接続の型検査）の最初の段階を定めます。手法（Method Provider）を「名前と契約（入力端子・出力端子・それぞれの型）」の組として登録し、二つの手法の間の接続が型で合うかを、Flow を作る前に調べられるようにします。

実装は `core/cmd/mods/train/method_registry.py` の純粋な関数だけです。標準ライブラリのみを使い、ファイルの読み書き、手法の読み込み、手法の実行は行いません。契約は値（データ）として扱います。補助機能の入口は `core/cmd/mods/train/assist_ops_issue_ak.py` の op `utility_registry_check` です。

この段階で確かめられることは次のとおりです。

- 手法を名前付きで登録でき、同じ名前の二重登録は拒否される
- 登録は元の登録簿を変えず、新しい登録簿を返す
- 端子の型は決められた五つ（`text`・`tokens`・`vector`・`score`・`file`）に限られる
- 接続は送り元の出力端子と受け手の入力端子の型が完全に一致する時だけ認める
- 接続の列（flow）の問題を、具体的な日本語の理由つきで一覧にできる

## 目的

Issue #101 は、Task を実現する方式を LLM や Transformer に限定せず、Rule・Search・古典的な機械学習・RNN・SSM・Transformer などを同じ境界で発見し、比較できるようにすることを求めています。そのためには、方式ごとに「何を入力として受け取り、何を出力するか」を機械的に検査できる登録簿が要ります。Method と Model は別物です。正規表現や BM25 も Method Provider になれます。

Issue #103 は、Step 間を名前付きの端子（named port）単位で接続し、型の不一致を Flow の生成前に検出することを求めています。曖昧な「前 Step の結果すべて」や、暗黙の文字列化には頼りません。

この二つの Issue は、登録（#101）と接続の検査（#103）が同じ契約の形を使うため、一つの設計書にまとめます。

## 対象（Issue #101・#103）

対象は次の範囲です。

- Issue #101: 手法の登録簿。名前と契約の対応を持ち、新しい手法の追加を純粋に行う
- Issue #103: 端子の型検査。送り元の出力と受け手の入力の型を比べ、接続の列の問題を集める

対象外は次のとおりです。

- 公式 MOD やコミュニティ MOD からの手法の読み込み（#101 の完了条件のうち、読み込みは後続の段階）
- 手法の実行、学習、推論
- Task ID からの候補の列挙、Provider の版の識別（後続の段階）
- GUI や Shell での JSON の共有（後続の段階）。この段階では Python の関数だけを提供する
- Converter や Transform Step の自動推薦（後続の段階）
- control dependency と data binding の区別（後続の段階。ここでは data の接続だけを扱う）

## 仕様

### 契約（contract）の形

契約は次の形の辞書です。

```
{"inputs": {"端子名": "型"}, "outputs": {"端子名": "型"}}
```

- `inputs` と `outputs` は必ず両方を持つ必要があります。どちらかが無い時は ValueError になります。
- 端子名は空でない文字列です。
- 型は `text`・`tokens`・`vector`・`score`・`file` のどれかです。それ以外の値（例: `json`、数値、空文字）は ValueError になります。
- 契約は値として扱います。登録時に端子の辞書を新しくコピーするため、呼び出し側が元の辞書を後から書き換えても登録簿の中身は変わりません。

### 登録簿（registry）の形

登録簿は手法名から契約への辞書です。空の登録簿は `{}` です。

```
{"tokenizer": {"inputs": {"text": "text"}, "outputs": {"tokens": "tokens"}}}
```

### 登録の仕様（register）

`register(registry, name, contract)` は、名前を追加した新しい登録簿を返します。

- 名前は空でない文字列でなければなりません。空や非文字列は ValueError です。
- 名前が既に登録簿にある時は ValueError です（重複の拒否）。
- 引数の登録簿は変更しません。これにより、登録の途中の状態を比べたり、失敗時に元へ戻したりする処理が単純になります。
- 登録簿が辞書でない時も ValueError です。

### 接続の仕様（check_connection）

`check_connection(registry, src, src_port, dst, dst_port)` は、一つの接続を調べ、次の辞書を返します。

```
{"ok": 真偽値, "reason": "日本語の理由"}
```

判定は次の順に行います。

1. 送り元（src）と受け手（dst）が登録簿にあるかを確かめます。無ければ ok は False です。
2. 送り元の出力端子（src_port）が送り元の `outputs` にあるかを確かめます。無ければ ok は False です。
3. 受け手の入力端子（dst_port）が受け手の `inputs` にあるかを確かめます。無ければ ok は False です。
4. 出力の型と入力の型が完全に同じかを比べます。違えば ok は False です。

型の一致は文字列の完全一致だけで判定します。`text` と `tokens` を暗黙に変換して繋ぐことはしません。変換が必要な時は、後続の段階で変換 Step を推薦する形にします。

未登録や端子の不一致は例外ではなく ok が False の結果として返します。利用者が GUI などで一つずつ接続を試す時に、例外で処理を止めないためです。

### 接続の列の仕様（check_flow）

`check_flow(registry, flow)` は、接続の列を一つずつ `check_connection` で調べ、次の辞書を返します。

```
{"ok": 問題が無ければ真, "problems": ["日本語の理由", ...]}
```

- flow は列（list）で、各要素は `from`・`from_port`・`to`・`to_port` の四つの項目を持つ辞書です。
- 項目が不足する要素や、辞書でない要素は ValueError です。
- 問題のある接続は、その理由を `problems` に順に入れます。途中で止めず、すべての接続を調べます。
- 空の flow は問題が無いので ok が True です。

### 補助機能の入口（op）

`assist_ops_issue_ak.py` は、要求の辞書を受け取る op を一つ持ちます。

- op 名: `utility_registry_check`
- 要求: `{"providers": [{"name": 名前, "contract": 契約}, ...], "flow": [接続, ...]}`
- 処理: providers を `register` で一つずつ登録して登録簿を作り、flow を `check_flow` で調べます。
- 戻り値: `{"result": {"ok": ..., "problems": [...]}}`
- 要求が辞書でない時は TypeError、項目の不足や不正は ValueError（日本語）です。

### 純粋性の方針

この段階の関数は、次を行いません。

- 標準ライブラリ以外の import
- ファイル、ネットワーク、環境変数への接触
- 手法のモジュールの読み込みや、手法の関数の呼び出し
- 引数の変更

契約はデータとして読むだけで、中身を実行しません。これにより、コミュニティ MOD の契約を読んでも、そのコードは動きません。

### コメントの規則

定義の直前には、日本語の JSON 風コメントを一行で付けます。内部の通常コメントも日本語です。書式は `.claude/cloud-rules/COMMENT_RULES.md` と skill `json-like-comment` に従います。

## 試験

試験は `core/cmd/mods/train/test_method_registry.py` と `core/cmd/mods/train/test_assist_ops_issue_ak.py` にあります。実行は次のとおりです。

```
cd core/cmd/mods/train && python3 -m unittest test_method_registry test_assist_ops_issue_ak -q
```

### method_registry の試験（21 件）

- 登録は新しい登録簿を返し、元の登録簿を変えない
- 契約の端子の辞書が複製され、後から変えても登録簿が変わらない
- 同じ名前の二重登録は ValueError
- 未知の型（`json`）と、型が文字列でない値は ValueError
- `outputs` が無い契約は ValueError
- 空の名前は ValueError
- 五つの許された型はすべて登録できる
- 型が一致する接続は ok が True
- 型が違う接続は ok が False で、理由に「型が一致しません」を含む
- 未登録の送り元、未登録の受け手は ok が False
- 存在しない出力端子、存在しない入力端子は ok が False
- check_connection は登録簿を変えない
- 正しい flow は ok が True で problems が空
- 問題のある接続は、すべての理由が problems に入る
- 空の flow は ok が True
- flow が列でない、項目が不足する、要素が辞書でない時は ValueError

### assist_ops_issue_ak の試験（6 件）

- op `utility_registry_check` が `run_registry_check` に対応づいている
- 正しい要求は `{"result": {"ok": True, "problems": []}}` を返す
- 型が違う要求は problems に一件の理由を返す
- 辞書でない要求は TypeError
- flow が無い要求は ValueError で、項目名 `flow` を含む
- providers が列でない、または contract が無い手法は ValueError
- 契約に未知の型があれば ValueError

合計は 27 件です。

### 検査

- `python3 -m py_compile` で二つのモジュールが構文的に正しいことを確かめます。
- JSON 風コメントは、`# ` の後ろが一行の正しい JSON であることを確かめます。

## 未対応

次は、この段階では対応しません。

- 実在する手法（Method Provider）の読み込み。公式 MOD やコミュニティ MOD からの登録は後続の段階です。契約は値として与えられるだけです。
- 手法の実行。登録簿の中の手法は呼び出しません。契約はデータであり、動くコードではありません。
- Task ID からの候補の列挙、Provider の版の識別、スキーマ `schemas/method-provider.schema.json` との突き合わせ。
- 変換（converter）や Transform Step の推薦。型が違う時は、理由を返すだけで、変換を提案しません。
- control dependency と data binding の区別。ここでは data の接続だけを扱い、flow の要素はすべて data の接続として扱います。
- 曖昧な参照（「前 Step の結果すべて」）の拒否。ここでは from と from_port の両方を必須にすることで、曖昧さを作らない形だけを扱います。
- 必須入力の欠落の検出（missing required input detection）。接続の列の検査だけで、Step が持つ必須入力の一覧とは突き合わせません。
- Composition の JSON（`schemas/task-composition.schema.json`）からの展開、Flow への変換。
- GUI と Shell での同一 JSON の共有。
- 型の追加（今の五つ以外）。追加する時は、この文書と試験を同時に直します。

## 関連

- Issue #101（手法の登録簿）
- Issue #103（端子の型検査）
- `core/cmd/mods/train/method_registry.py`
- `core/cmd/mods/train/assist_ops_issue_ak.py`
- `core/cmd/mods/train/test_method_registry.py`
- `core/cmd/mods/train/test_assist_ops_issue_ak.py`
- `docs/design/issue-096-method-recommend.md`（手法の推薦。登録簿を使う側の設計）
