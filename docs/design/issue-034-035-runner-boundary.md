# Luau・Ruby の実行器の境界（Issue #34・#35）

> 状態: 段階1（境界と既定の実行器）と段階2（実際の実行系を呼ぶ実行器）を実装済み。Ruby と Luau の実行はこの環境で確認済みです。Core 経由の試験と cancel は未実施です。

> 実機の試験は §25 の手順に従い、未実行の時は「未検証」と書きます。

## 要約

Luau と Ruby の Script MOD を実行するための「実行器の境界」を定めます。
段階1では、実行器を差し替え可能な形にし、既定の実行器は実行系の有無を確かめずに「未検出」を返すだけにします。
この段階では、どの外部プロセスも起動しません。
原文の検査（名前・空・長さ）と、その検査を操作（assist op）として呼べる入口を作ります。
実機で Luau や Ruby を実際に動かす試験は、利用者の計算機で行う段階3に回します。

## 目的

Issue #34（Luau Runner）と Issue #35（Ruby Runner）は、軽量な Script MOD を公式の実行器の上で動かすことを求めています。
段階1の目的は、その実行器を後から実装できるように、呼び出し側との境界を先に固定することです。

- 実行器を差し替え可能にし、呼び出し側が実行系の種類を知らなくてよいようにする。
- 実行系が無い環境でも、例外ではなく「未検出」の結果を返す。
- 原文を実行に渡す前に、名前・空かどうか・長さを検査する。
- 検査を Core の操作として呼べるようにし、他の操作と同じ入口に載せる。

## 対象（Issue #34・#35）

### Issue #34（Luau Runner）

Issue の要件のうち、段階1で扱うものは次のとおりです。

- Script MOD Protocol を隠蔽する: 呼び出し側は run(source, args) だけを見る。
- Capability call、log・result・error、cancellation: 段階1では実行しないため、戻り値の形（ok と reason）だけを決める。
- 不要な host 能力を直接露出しない: 既定の実行器は host の能力を一切持たない。
- 完了条件（小さな Luau Script MOD が動く、他 MOD を Core 経由で呼べる）は段階3で確かめる。

### Issue #35（Ruby Runner）

- Ruby Script MOD が Protocol を直接実装せず動く、Capability call・result・error・cancel が使える、の完了条件は段階3で確かめる。
- 優先度は Python・Luau より後でよいとされているため、段階1では名前と拡張子の対応だけを先に置く。

## 仕様

### 固定の対応表

実行系のコマンド名と拡張子は、`core/cmd/mods/train/script_runner.py` の `RUNNERS` で固定します。

| 名前 | コマンド名 | 拡張子 |
| --- | --- | --- |
| luau | luau | .luau |
| ruby | ruby | .rb |

この表にない名前は未知の実行器として扱い、検査で問題にします。
利用者の入力から実行系のコマンド名を組み立てることはしません。

### RunnerRegistry

名前と実行器の対応を保持する部品です。

- `register(name, runner)`: name は文字列でなければならない。runner は `run(source, args)` を持つオブジェクトでなければならない。同じ名前は上書きする。
- `get(name)`: 登録された実行器を返す。無い時は None を返す。name が文字列でない時は ValueError。

### 実行器の戻り値

`run(source, args)` は辞書を返します。段階1の既定の実行器は次の値を返します。

```
{"ok": False, "reason": "未検出: luau が見つかりません"}
```

段階3で実装する実行器も、同じ `ok` と `reason` の形を守ります。
呼び出し側は `ok` だけで成否を判定できます。

### 既定の実行器

`make_default_registry()` は、RUNNERS の全ての名前に `NotDetectedRunner` を登録した対応表を返します。
`NotDetectedRunner` は、実行系を探さず、起動もせず、未検出の結果を返すだけです。
実機の実行器を使う時は、同じ名前で `register` し直して差し替えます。

### 原文の検査（check_source）

`check_source(name, source)` は、次の順に検査し、問題を文字列の一覧にします。

1. name が RUNNERS にあるか。無ければ「未知の実行器です」の問題。
2. source が空白だけでないか。空なら「原文が空です。」の問題。
3. source の長さが 100000 文字以内か。超えれば「原文が長すぎます」の問題。

戻り値は `{"ok": bool, "problems": [str]}` です。problems が空の時だけ ok は True になります。
型の誤り（name や source が文字列でない）は問題の一覧には入れず、ValueError にします。
検査は RUNNERS の名前と拡張子の対応だけを使い、原文の中身（構文）は見ません。

### 操作の入口（assist_ops_issue_bl）

`OPS` に次の操作を登録します。

- 操作名 `utility_script_check`: `run_script_check(params)` を呼ぶ。
- params は dict でなければならない（違えば TypeError）。
- `name` と `source` の両方が必要（足りなければ ValueError。不足の項目名を文の中に示す）。
- 戻り値は `{"result": check_source(...)}`。

### 注釈の形式

新規の関数とクラスには、宣言の直前に日本語の JSON 風コメントを付けます（skill `json-like-comment` の規則）。
コメントは一行の有効な JSON です。

## 試験

試験は標準ライブラリの unittest で書き、次のコマンドで実行します。

```
cd core/cmd/mods/train && python3 -m unittest test_script_runner test_assist_ops_issue_bl -q
```

### test_script_runner.py（20件）

- RUNNERS の固定の対応と、原文の上限 100000 文字。
- RunnerRegistry の登録・取り出し・上書き・型の誤り（名前が文字列でない、run が無い）。
- NotDetectedRunner が ok False と未検出の理由を返し、外部を起動しないこと。
- 既定の対応表が既知の全ての名前を持つこと。
- check_source の正常・未知の名前・空・空白だけ・上限ちょうど・上限超え・複数の問題・型の誤り。

### test_assist_ops_issue_bl.py（9件）

- 正常な依頼が ok True の結果を返すこと。
- 未知の名前と空の原文が問題として返り、例外にならないこと。
- 戻り値が result キーだけを持つこと。
- params が dict でない時の TypeError。
- name や source が無い時の ValueError（不足の項目名を含む）。
- OPS の操作名が run_script_check に対応すること。

### 静的な確認

- `python3 -m py_compile script_runner.py assist_ops_issue_bl.py` が通ること。
- JSON 風コメントの各行が `json.loads` で読めること。

### 実行結果

段階1の実装時に、上の unittest は 29 件すべて OK でした。py_compile も通りました。

## 未対応

### 段階1で行わないこと

- どの外部プロセスも起動しない。`luau` や `ruby` の実行系の有無は確かめない。
- Capability call、log・result・error の流れ、cancellation の実装はしない。戻り値の形だけを決めた。
- 他の MOD を Core 経由で呼ぶ仕組みは作らない。
- サンドボックスや資源の上限（時間・メモリ）は作らない。
- Python の実行器は対象外。

### 実機の試験（§25 段階3）

Luau と Ruby の実機での実行は、利用者の計算機でしか行えません。この環境では実行系を入れず、実行もしていません。
そのため、次の項目の状態は「未検証」です。

- 小さな Luau Script MOD が公式の実行器で動くこと（Issue #34 の完了条件）。
- 他の MOD を Core 経由で呼べること（Issue #34）。
- Ruby Script MOD が Protocol を直接実装せず動くこと（Issue #35）。
- Capability call・result・error・cancel が動くこと（Issue #34・#35）。

### 段階3の手順（利用者の計算機で行う）

1. luau と ruby のコマンドを利用者の計算機に入れ、`luau --version` と `ruby --version` の出力を控える。
2. 段階1の `RunnerRegistry` に、`run(source, args)` を持つ実機の実行器を `register` する。既定の未検出の実行器は残したままにする。
3. 小さな Script MOD（例: 値を一つ返すだけの Luau の原文と、Ruby の原文）を用意し、`check_source` が ok True になることを確かめる。
4. 実行器の `run` を呼び、`ok` と結果が期待どおりかを確かめる。失敗した時は `reason` を記録する。
5. 他の MOD を Core 経由で呼ぶ試験、cancel の試験を行う。
6. 実行結果（コマンドの版、原文、戻り値）を、この文書の「実機の試験結果」の欄に追記する。未実行の項目は「未検証」のまま残す。

### 実機の試験結果

- 状態: 実行系を導入して確認済み（この環境。Ruby と Luau）。
- Ruby 3.3.6: `script_runner_real.SubprocessRunner("ruby", ".rb").run("puts 1 + 2")` の結果は `{ok: True, result: "3"}`。未検出・例外・時間切れも、例外にせず `ok: False` と理由で返ることを確認した。
- Luau: ソース（luau-lang/luau の shallow clone）を cmake で Release ビルドし、`luau` を作成した。`luau t.luau`（`print(1 + 2)`）の標準出力は `3`。`SubprocessRunner("luau", ".luau")` でも `{ok: True, result: "3"}`。
- 試験: `test_script_runner_real`（6 件。luau が無い時は 1 件を飛ばす）。PATH に luau を入れた状態で 6 件 OK。
- 未実施: 段階3の 5（他の MOD を Core 経由で呼ぶ試験、cancel の試験）。これは Core の実装を要するため、次の単位で行う。

## 関連

- 設計の全体: `docs/design/` の目次（`docs/README.md`）
- 実装: `core/cmd/mods/train/script_runner.py`、`core/cmd/mods/train/assist_ops_issue_bl.py`
- 試験: `core/cmd/mods/train/test_script_runner.py`、`core/cmd/mods/train/test_assist_ops_issue_bl.py`
