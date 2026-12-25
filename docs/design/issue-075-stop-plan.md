# エージェントの緊急停止計画（Issue #75）

## 要約

本書は、process tree を停止するときの「停止する順番」を決める純粋な計画の仕様を定めます。計画は子プロセスを先に、根のプロセスを最後に並べた pid の列を返します。計画そのものは信号を送らず、OS のプロセス表も読みません。木は呼び出し側が辞書として渡します。実装は標準ライブラリだけで書き、op `utility_stop_plan` から要求の辞書で呼べるようにします。

> 状態: 実装済み（計画と入口と試験）。信号の送出、プロセス表の読取り、停止の実行は本書の対象外です。

## 目的

自律 Agent を実行している間、いつでも停止を要求でき、応答しない MOD や command も最終的に process tree ごと止められるようにします（Issue #75）。その第一歩として、停止の順番を安全に決める部分を、副作用のない純粋な関数に切り出します。

停止の順番を誤ると、親が先に止まって子が孤立したり、親が子の終了を待ったまま止まらなかったりします。そこで、子を先・根を最後にする後順を、試験で固定します。

## 対象（Issue #75）

Issue #75 の停止手順は次のとおりです。

1. Run を cancelling へ移す
2. 新規の Node の scheduling を止める
3. active な invocation へ cancel を送る
4. child process group に terminate を要求する
5. grace period を置く
6. 応答しない process tree を強制終了する
7. resource を解放する
8. 安全な Task State を保存する
9. cancelled へ移す

本書の対象は、手順 4 と 6 で「どの pid をどの順に止めるか」を決める部分だけです。Run の状態遷移（手順 1・2・7・8・9）、invocation への cancel（手順 3）、実際の終了信号の送出と grace period の計時（手順 4・5・6）は対象外です。

完了条件のうち、「command.run の子や孫の process も停止対象になる」を満たすため、木の全ての子孫を計画に含めます。ただし計画は呼び出し側が渡した木だけを扱います。

## 仕様

### 入力の木

木は pid（文字列）から節への辞書です。節は次の 2 つの項目を持ちます。

- `parent`: 親の pid（文字列）。根なら `None`
- `children`: 子の pid（文字列）の列

例は次のとおりです。

```
{"1": {"parent": None, "children": ["2", "3"]},
 "2": {"parent": "1", "children": ["4"]},
 "3": {"parent": "1", "children": []},
 "4": {"parent": "2", "children": []}}
```

### plan_stop(tree, root)

`root` から子をたどり、停止すべき pid を次の順で返します。

- 子を先に、根を最後に並べる（後順）
- 兄弟の順は `children` に書かれた順に従う
- 根から到達できない節は含めない

上の例では `["4", "2", "3", "1"]` を返します。

### 検査

計画の前に、次の検査を行います。違反があれば `ValueError`（日本語のメッセージ）を送出します。

- `tree` が辞書であること。`root` が文字列であること
- `root` が `tree` にあること
- 各節が `parent` と `children` を持つ辞書であり、`children` が列であること
- `parent` が `None` か、木にある文字列であること
- `children` の各要素が木にある文字列であること
- 子の `parent` が、その子を持つ節の pid と一致すること

このあと、たどりの途中で次を検出します。

- 循環（自分の祖先を子に持つ場合を含む）
- 同じ子が複数の親から参照される場合

### 反復でたどる理由

再帰で後順を作ると、非常に深い鎖で再帰の上限に当たります。そのため `(pid, 次に見る子の添字)` を積んで反復でたどります。3000 段の鎖の試験で、この性質を確かめます。

### stop_summary(order)

停止順から、件数と手順の文を作ります。

- 戻り値は `{"count": 件数, "steps": [手順の文]}`
- 先頭から順に `"子プロセス N を止める"` とし、最後の要素だけ `"根のプロセス N を止める"` とします
- 空の列なら件数 0 と空の手順を返します
- 列でない、要素が文字列でない、重複がある、の場合は `ValueError` を送出します

### op: utility_stop_plan

`OPS = {"utility_stop_plan": run_stop_plan}` として登録します。

- 入力は `{"tree": ..., "root": ...}` の辞書です
- 出力は `{"summary": stop_summary(plan_stop(tree, root))}` です
- 辞書でない入力は `TypeError` です
- `tree` か `root` が無い時は、不足した項目名を含む `ValueError` です
- 木や根の不正は、`plan_stop` の `ValueError` がそのまま伝わります

### 副作用

計画は副作用を持ちません。信号を送らず、ファイルや通信も行わず、OS のプロセス表も読みません。木は呼び出し側が引数として渡します。したがって、同じ入力には常に同じ出力を返します。

## 試験

試験は標準ライブラリの `unittest` で書きます。実行は次のとおりです。

```
cd core/cmd/mods/train && python3 -m unittest test_stop_plan test_assist_ops_issue_ai -q
```

### test_stop_plan.py（22 件）

- 根だけの木は根の 1 件になる
- 一本道は深い順に並ぶ
- 兄弟は `children` の順に並ぶ
- 孫は親より先に並ぶ（後順）
- 根は必ず最後に来る
- 根から到達できない節は含まれない
- 存在しない根は `ValueError`
- 循環（祖先を子に持つ場合、自分を子に持つ場合）は `ValueError`
- 木にない子、木にない親は `ValueError`
- 親子の参照の食い違いは `ValueError`
- `tree` が辞書でない、`root` が文字列でない、節が辞書でない、`children` が列でない場合は `ValueError`
- 3000 段の鎖でも再帰の上限に当たらない
- 停止順の手順の文と件数が正しい
- 空の停止順の要約は件数 0
- 列でない、要素が文字列でない、重複がある停止順は `ValueError`

### test_assist_ops_issue_ai.py（7 件）

- op `utility_stop_plan` が登録されている
- 2 件の木で要約の件数と手順が正しい
- 根だけの木で件数 1 になる
- 辞書でない要求は `TypeError`
- `tree` の欠落は `ValueError`（項目名を含む）
- `root` の欠落は `ValueError`（項目名を含む）
- 木にない根の `ValueError` が入口まで伝わる

### 検査の方法

- `python3 -m py_compile` で 2 つのモジュールの構文を確かめる
- 上記の `unittest` 実行で全件が通ることを確かめる

## 未対応

本書の計画は次を扱いません。これらは後続の作業で扱います。

1. 信号は送らない。`SIGTERM` や `SIGKILL` の送出、process group への送信は行わない。送出は呼び出し側が、本書の停止順に従って別に行う。
2. OS のプロセス表は読まない。`ps` や `/proc` の読み取りは行わない。木は呼び出し側が辞書として渡す。木の作り方と、木が現在の状態と一致するかは扱わない。
3. grace period の計時は行わない。信号を送ったあとに待つ時間と、応答が無い時に強制終了へ進む判断は扱わない。
4. 停止の状態遷移（Run の cancelling・cancelled、新規 Node の停止、invocation への cancel）は扱わない。
5. resource の解放と、安全な Task State の保存は扱わない。Resume の可否も判定しない。
6. 木の途中で新しく生まれた子プロセスは扱わない。計画の時点で渡された木だけが対象になる。
7. 同じ pid が OS 上で再利用された場合の誤停止は防がない。pid の一意性は呼び出し側の責任とする。
8. UI（Stop の常時表示、Cancelling...、Force Stop）は扱わない。

これらの未対応は、Issue #75 の依存（#11 の cancel と timeout、#70 の Autonomous Agent Controller、#71 の Task State）と合わせて設計します。関連資料として `docs/resource-safety-draft.md` を参照してください。
