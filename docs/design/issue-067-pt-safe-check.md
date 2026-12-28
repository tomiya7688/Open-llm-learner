# PyTorch .pt の安全な検査（Issue #67）

> 状態: 規則と入口を実装済み（純粋な判定のみ）。実ファイルの読み込みと pickle 解析は未対応です。

## 要約

既存の PyTorch checkpoint（.pt/.pth）を互換入力として扱いつつ、pickle 由来の危険を通常経路へ持ち込まないための判定規則を定めます。
本設計の実装は、命令名の列（ops）と zip の名前の列（names）を受け取り、安全かどうかを返す純粋な関数です。
ファイルは開かず、unpickle もしません。実際の pickle の解析と、読み込み経路への組み込みは別の作業に残します。

## 目的

既存の PyTorch checkpoint を取り込めるようにしつつ、任意のコードが実行される恐れのある pickle を通常の読み込みで扱わないことを目的とします。
安全側の既定値は `torch.load(weights_only=true)` 相当の考え方です。state_dict と tensor だけを正常な入力とみなします。

## 対象（Issue #67）

Issue #67 の本文に従い、次を対象とします。

- 依存: Model Artifact Format / Importer 共通 API の Issue、Safetensors Import / Export の MOD Issue、#15 Self-contained Python Runner
- default（通常経路）: `torch.load(weights_only=true)`、`map_location=cpu`、state_dict と tensor を主体とする、import 後に Safetensors へ変換可能
- legacy trusted mode: 明示的な利用者操作のみ、隔離された変換プロセス、警告と権限の確認、`weights_only=false` を自動では選ばない
- export: .pt/.pth の出力は state_dict と tensor だけを標準にする
- 完了条件: 一般的な state_dict の checkpoint を安全側の設定で import できる、unsafe な object の checkpoint を通常経路で実行しない、Safetensors の canonical artifact へ変換できる

このうち、本作業が扱うのは「危険な命令・名前の検出」と「zip 形式の名前の妥当性」だけです。
legacy trusted mode、隔離プロセス、Safetensors 変換は対象外です。

## 仕様

### 1. 危険なグローバル名の集合

`pt_safe_rules.DANGEROUS_GLOBALS` に固定の集合を置きます。読み込ませてはいけない `module.name` の文字列です。

- `os.system`、`os.popen`
- `subprocess.Popen`、`subprocess.call`、`subprocess.run`
- `builtins.eval`、`builtins.exec`、`builtins.__import__`
- `posix.system`、`nt.system`、`pty.spawn`

集合は実行時に変えられない `frozenset` です。追加や削除は設計の変更として、この文書と試験を同じ作業で更新します。

### 2. 命令の検査 `check_ops`

入力は `[{"op": 文字列, "arg": 文字列か None}, ...]` の list です。判定は次の順で行います。

1. `op` が `GLOBAL` または `STACK_GLOBAL` で、`arg` が危険な名前なら指摘する。`GLOBAL` の引数は `"module name"` の形なので、最初の空白を `.` に直してから照合する。
2. `op` が `REDUCE`、`INST`、`OBJ`、`NEWOBJ_EX` のいずれかなら、名前によらず「code-executing opcode」として指摘する。
3. それ以外の命令名（未知の命令名を含む）は指摘せず、そのまま通す。

戻り値は `{"safe": 真偽値, "findings": [{"index": 整数, "reason": 文字列}]}` です。
`safe` は指摘が一つも無い時だけ真になります。指摘は命令の位置（index）の昇順に並びます。

`NEWOBJ_EX` を指摘に含めるのは、任意のクラスの生成を伴うため、通常経路では安全側に倒すためです。

### 3. zip の名前の検査 `check_zip_names`

torch の zip 形式の checkpoint は、単一の最上位フォルダの下に `data.pkl` と `version` を持つ想定です。判定は次の順で行います。

1. 名前の列が空なら、「zip の中身がありません」を問題とする。
2. 各名前について、空の名前、`/` や `\` で始まる絶対パス、ドライブ文字（`C:`）で始まる名前、`/` または `\` で分けた部品に `..` を含む名前を「危険な名前です」として問題とする。
3. 危険でない名前だけで最上位フォルダの数を数える。1つでなければ問題とし、ここで終える。
4. 最上位フォルダを `top` として、`top/data.pkl` と `top/version` が名前の中に無ければ、それぞれ「必要なファイルがありません」を問題とする。

戻り値は `{"ok": 真偽値, "problems": [日本語の文字列]}` です。`ok` は問題が空の時だけ真です。
zip は開きません。名前の文字列だけで判定します。

### 4. 型の検査

- `check_ops` の `ops` が list でない、要素が dict でない、`op` が文字列でない、`arg` が文字列か None でない時は `ValueError`（日本語）を送出します。
- `check_zip_names` の `names` が list でない、要素が文字列でない時は `ValueError`（日本語）を送出します。

### 5. 入口 `assist_ops_issue_bk`

`assist_ops_issue_bk.OPS` は `{"utility_pt_safe_check": run_pt_safe_check}` です。
`run_pt_safe_check(params)` は次の形の要求を受けます。

- `params` が dict でない時は `TypeError`
- `ops` が無い時は「要求に ops がありません」の `ValueError`
- `names` が無い時は「要求に names がありません」の `ValueError`
- 戻り値は `{"ops_result": check_ops(ops), "zip_result": check_zip_names(names)}`

型の誤りは `pt_safe_rules` の `ValueError` をそのまま返します。

### 6. 実装の場所

- `core/cmd/mods/train/pt_safe_rules.py`: 規則（純粋な関数）
- `core/cmd/mods/train/assist_ops_issue_bk.py`: 要求の入口
- `core/cmd/mods/train/test_pt_safe_rules.py`、`core/cmd/mods/train/test_assist_ops_issue_bk.py`: 試験

コメントは `.claude/cloud-rules/COMMENT_RULES.md` の規則に従い、宣言の直前に日本語の JSON 風コメントを置きます。

## 試験

試験は標準ライブラリの `unittest` で書きます。実行は `core/cmd/mods/train` で行います。

```
cd core/cmd/mods/train && python3 -m unittest test_pt_safe_rules test_assist_ops_issue_bk -q
python3 -m py_compile pt_safe_rules.py assist_ops_issue_bk.py
```

### 試験の内容

`test_pt_safe_rules.py`（22件）:

- 通常の state_dict 相当の命令列（PROTO、GLOBAL の collections.OrderedDict など）が安全と判定される
- 空の命令列が安全と判定される
- `GLOBAL` の `os system` が `os.system` として指摘され、位置（index）と理由が正しい
- 引数の無い `STACK_GLOBAL` は指摘されない
- `STACK_GLOBAL` の `subprocess.Popen` が指摘される
- `REDUCE`、`INST`、`OBJ`、`NEWOBJ_EX` が code-executing として指摘される
- 未知の命令名が指摘されない
- 複数の指摘が位置の昇順に並ぶ
- `check_ops` の型の誤り（list でない、要素の型が違う）が `ValueError` になる
- 正しい zip の名前の並びが ok になる
- `version` の欠落、`data.pkl` の欠落が問題になる
- 最上位フォルダが二つあると問題になる
- `..` を含む名前、絶対パス（`/etc/passwd`、`C:\x\y`）が危険な名前として問題になる
- 空の名前の列が問題になる
- `check_zip_names` の型の誤りが `ValueError` になる
- 危険な名前の集合に代表的な名前が入っている

`test_assist_ops_issue_bk.py`（8件）:

- 正常な要求で `ops_result` と `zip_result` が返る
- 危険な命令が `ops_result` に出る
- 不正な zip が `zip_result` に出る
- `params` が dict でない時に `TypeError` になる
- `ops` や `names` が無い時に日本語の `ValueError` になる
- ops の型の誤りが `pt_safe_rules` の `ValueError` として返る
- `OPS` に `utility_pt_safe_check` が登録されている

### 試験の結果

実行結果は、実装の作業の最後に次のように記録します。

- 単体の試験: `python3 -m unittest test_pt_safe_rules test_assist_ops_issue_bk -q` の結果
- 構文の確認: `python3 -m py_compile` の結果

実機の試験（実際の .pt ファイルの読み込み）は行っていません。したがって実機に関する結果は「未検証」です。

## 未対応

次の事項は本作業の対象外です。

- **ファイルは開かれず、unpickle もされません。** 規則は、呼び出し側が取り出した命令名の列と zip の名前の列だけを受け取ります。ファイルのバイト列を読む処理は持ちません。
- **実際の pickle 解析は対象外です。** 命令列をファイルから取り出す処理（pickle の opcode の読み取り）は別の作業に残します。このため、本規則は実ファイルの安全性を保証しません。
- 通常経路の `torch.load(weights_only=true)` の呼び出しは実装していません。
- legacy trusted mode（明示的な利用者操作、隔離された変換プロセス、警告と権限の確認）は実装していません。`weights_only=false` を自動で選ぶ経路は作りません。
- export（.pt/.pth の出力を state_dict と tensor だけにする処理）は実装していません。
- Safetensors の canonical artifact への変換は実装していません。
- Model Artifact Format / Importer 共通 API、Safetensors Import / Export、#15 Self-contained Python Runner への接続は行っていません。
- 危険な名前の集合は、網羅的な一覧ではありません。新しい危険な名前が見つかれば、この文書と試験を同じ作業で更新します。
- 実機の検証（実際の PyTorch checkpoint、GPU、実行環境）は行っていません。

## 次の作業

1. pickle の opcode を読み取る処理を作り、その結果を `check_ops` の入力の形に合わせる。
2. zip の名前の一覧を、実際の zip ファイルから取り出す処理を作る（ファイルは隔離された読み取り専用の経路で扱う）。
3. 通常経路の import で、この判定が通った時だけ `torch.load(weights_only=true)` を呼ぶ接続を作る。
4. 実機の checkpoint で試験し、結果をこの文書に「未検証」を外して記録する。
