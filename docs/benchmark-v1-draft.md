# Benchmark v1 Draft

> 目的: ベンチマークの定義（問題と採点）の形式、実行の流れ、結果の保存先を定める。
> 状態: ドラフト（最小版を実装済み）
> 最終確認日: 2026-12-05

Status: **draft**

## 要約

ベンチマークは、問題（会話）と期待する答えを JSON で定義し、能力（例 `llm.chat`）を通して解かせ、機械的に採点する仕組みです。採点は、答えに語句が含まれるか（contains）、前後の空白を除いて一致するか（equals）、正規表現に合うか（regex）で行います。結果は Project の `results/benchmarks/` に JSON で残します。Core は能力名の呼出しと採点だけを担い、モデルの推論は MOD（例 `official.llm`）が行います。

## 1. 位置づけ

- 評価（[Evaluation](design/evaluation.md)）の契約のうち、問題を機械的に採点する最小の部分です。
- 学習結果の確認に使います。対象のモデルは、Project の `llm.chat` 能力を束縛した MOD で決まります。
- 採点は Core が行います。MOD が採点を兼ねることはしません。

## 2. 定義の形式

```json
{
  "format": "open-llm-learner.benchmark",
  "format_version": "1",
  "id": "arith-smoke",
  "name": "四則演算の確認",
  "params": { "temperature": 0, "max_tokens": 2048 },
  "cases": [
    {
      "id": "add",
      "messages": [{ "role": "user", "content": "1+1は？" }],
      "expect": { "type": "contains", "value": "2" }
    }
  ]
}
```

| 欄 | 必須 | 内容 |
| --- | --- | --- |
| `format` | はい | 必ず `open-llm-learner.benchmark` |
| `format_version` | はい | 必ず `"1"` |
| `id` | はい | 定義のid。結果のファイル名に使う（記号は `_` に置き換える） |
| `name` | いいえ | 表示名 |
| `params` | いいえ | 全問題に共通の生成パラメータ（能力の入力へ入る。`messages` は会話が優先） |
| `cases` | はい | 問題の一覧（1件以上） |
| `cases[].id` | はい | 問題のid（定義の中で一意） |
| `cases[].messages` | はい | 会話（`role` と `content` の配列、1件以上） |
| `cases[].expect` | はい | 採点の方法（下）。`value` は空にできない |

### 採点の種類

| type | 合格の条件 |
| --- | --- |
| `contains` | 答えが `value` を部分文字列として含む |
| `not_contains` | 答えが `value` を部分文字列として含まない（禁止語句の確認に使う） |
| `judge` | 判定用のモデル（判定の能力、既定 `llm.judge`）に、答えが `value`（採点の基準の文）を満たすかを判定させる。判定の出力の1行目が「判定: 合格」なら合格、「判定: 不合格」なら不合格。どちらでもなければ不合格（理由に「読めませんでした」と残す） |
| `equals` | 答えの前後の空白を除いたものが `value` と一致する |
| `regex` | 答えが `value` の正規表現に一致する（成り立たない正規表現は検査で拒否） |

## 3. 実行の流れ

1. 定義を読み、検査する（形式・版・問題のid の一意性・採点の種類と基準）。
2. Project を開き、MOD を準備する（[Project Format v1](project-format-v1.md) と同じ手順）。
3. 能力（既定 `llm.chat`）が束縛されているかを確かめる。束縛が無ければ、解かせる前に止まる。
4. 問題ごとに、`params` と会話を入力にして能力を呼ぶ。呼出しが失敗した問題は不合格として記録し、次の問題へ進む。
5. 出力の `text` を採点し、結果を `results/benchmarks/<id>-<開始時刻>.json` へ新しく保存する（既存のファイルは上書きしない）。
6. 合格数と保存先を表示する。個々の問題の不合格は、実行の失敗にしない。

## 4. 結果の形式

```json
{
  "suite": "arith-smoke",
  "capability": "llm.chat",
  "started_at": "2026-12-05T10:00:00Z",
  "finished_at": "2026-12-05T10:00:07Z",
  "total": 2,
  "passed": 1,
  "cases": [
    { "id": "add", "passed": true, "output": "答えは2です", "reason": "基準の語句を含みます" },
    { "id": "mul", "passed": false, "output": "5", "reason": "基準と一致しません" }
  ]
}
```

呼出しに失敗した問題は、`error` 欄に理由を入れ、`passed` は false にします。

実行は、実行記録（`runs/`、`kind: bench`）にも残ります（`oll runs` で一覧に出る）。`--suite` を繰り返すと定義を順に実行し、定義ごとに結果と実行記録を残して、最後に全体の合計を出します。どれか1つでも読めない時は、1つも解かせずに止まります。制限時間（`--timeout`）は全定義で共有します。過ぎた時点で解かせるのを止め、途中で止まった定義の結果は `results/benchmarks/partial/` に途中結果として残し、残りの定義も解かせません。途中結果は `results/benchmarks/` の結果と混ぜません（`oll bench-compare --latest` や `oll bench-table` の対象にならない）。問題ごとの合否と理由、イベントもそこに入ります（形式は project-format-v1 の「実行記録」を参照）。

各問題には `duration_ms`（所要時間・判定を含む）を記録し、結果の概要に「平均応答 N ms」を出します。
プリセットを指定した時は、結果に `artifact`（プリセットの id）と `artifact_digest`（基底モデルの sha256。配列の時は + でつないだもの）を記録します。成果物の違う途中結果は、再開を止めます。

各問題の `events`（届いた順）と `events_dropped`（上限200件を超えて捨てた件数）には、その問題の呼出しの間に MOD が送ったイベントが入ります。`official.llm` は、要求の前後に `status` イベント（`phase` が `request` と `response`）を送ります。

## 5. 利用方法

```text
oll bench --suite 定義.json [--suite 別の定義.json ...] [--capability llm.chat] [--judge-capability llm.judge] [--user-mods DIR] [--official-mods DIR] [--timeout 30m] <projectフォルダ>
oll bench --resume <途中結果.json> --suite 定義.json [--timeout 30m] <projectフォルダ>
oll bench ... [--preset 基底モデルのプリセット.model-preset.json] [--parallel N]（N は 1〜16、既定 1）
oll bench-compare <基準の結果ファイル> <比べる結果ファイル>
oll bench-compare --latest <projectフォルダ> <問題集id>
oll bench-table <結果ファイル> <結果ファイル> [...]
```

`oll bench-table` は、結果ファイルを2つ以上並べ、問題ごとの合否（○合格・×不合格・-その結果に無い）と合計を Markdown の表にして出します。列の名前は結果ファイルの名前です。同じ名前の結果ファイルが並ぶ時は、指定の順に #1・#2 を付けて区別します。フォルダの名前や絶対パスは出しません。同じ結果ファイルを2回指定すると、エラーで止まります。MCP（`oll_bench_compare`）には、比較表は入れていません（CLI のみ）。

## 6. 実装状況（2026-12-06）

- `judge` 採点: 判定の能力（`--judge-capability`、既定 `llm.judge`）を project.json に束縛する必要がある。束縛が無い時は、解かせる前に止まる。判定の出力は結果の `judge` 欄に残す。判定の依頼文は、問題・答え・基準の順に並べ、判定の書式を指定する（`JudgePrompt`）。
- 結果に、答えたMOD（`mod`）と判定のMOD（`judge_mod`）を記録する。`oll bench-compare` と `oll bench-table` は、両方に記録があって MOD が違う時、注意を出す。

- `oll bench --resume <途中結果.json> --suite 定義.json <projectフォルダ>`: 途中結果の問題は解き直さず、残りの問題だけを解いて完成した結果を `results/benchmarks/` に保存する（開始時刻は途中結果のものを引き継ぐ）。途中結果の問題集・能力・問題が定義と違う時は、解かせる前に止まる。`--resume` は `--suite` を1つだけ指定する。途中結果は、その回の終わりの時刻を名前にして作るので、再開しても名前が重ならない。

- `oll bench-compare --latest <projectフォルダ> <問題集id>`: `results/benchmarks` の中から同じ問題集の結果を完了時刻で並べ、直近2件を基準（古い方）と比べる（前回との差分）。読めないJSON（結果でないもの）は飛ばし、飛ばしたファイル名を注意として出す。2件未満ならエラーで止まる。表示は絶対パスを出さず、ファイル名だけを出す。

- `core/internal/bench`: 定義の読込・検査（`Parse`・`Load`・`Validate`）、採点（`Evaluate`）、実行（`Run`）、結果の保存（`WriteReport`）。
- `core/internal/cli`: `oll bench` の引数（`ParseBenchArgs`）と実行（`RunBench`）。MOD の準備は `openHost` を `oll run` と共有する。
- 試験: 定義の検査、採点の種類、params の受け渡し、呼出し失敗の記録、保存の排他、束縛の無い能力の拒否、`official.llm` を通した1/2合格の実行（`-short` では飛ばす）、問題ごとのイベントの記録。
- 実モデルでの確認（2026-12-05、Qwen3.6-35B-A3B Q8_0、llama-server、CPU、max_tokens 2048）: 2問（「2+3」「日本の首都」）を `oll bench` で解かせ、2/2 合格。出力は「5」「東京」。全体で約3分40秒（生成は約2.5トークン/秒）。各問題に `status` の request・response が1件ずつ残り、捨てた件数は0。
  - 結果ファイルは `results/benchmarks/qwen-smoke-<時刻>.json`（この確認では作業フォルダの外に置いた）。
  - 問題の定義は `format_version` を文字列 `"1"` で書く必要がある（数字だと読めない）。
- 実モデルでの確認（2026-12-05、6問）: 加算・首都・12×12・りんご・英訳・富士山の標高。うち富士山の問題は、期待値を意図して「3000」（誤り）にしてある。結果は 5/6 合格。不合格の `fuji-wrong` は、モデルの答え「3776」が正しいことを、採点の失敗経路（`基準の語句 "3000" を含みません`）として確かめるためのもの。全体は約12分50秒。全6問に status イベント（request・response）が残った。英訳の問題は、長い説明文でも「おはよう」を含むため合格になる（採点は含むかどうか）。
- 途中結果の再開は、答えたMOD・判定のMODが今の束縛と違えば止まる（混ざった結果を作らないため）。
- 結果に、答えたMODの版と要約（`mod_version`・`mod_digest`）と判定のMODの要約（`judge_digest`）を記録する。同じ id でも要約が違えば、比べる時に注意を出し、途中結果の再開は止まる（中身が変わったMODで続けないため）。要約は project.json の `digest` の値を使う。比べる時は、両方に要約がある時だけ判定する。途中結果の再開は、要約が違う・project.json から消えた・途中結果の時点では要約が無かったのに今は有る、のいずれでも止まる（中身を確かめられないまま続けないため）。ただし、MOD の project.json に要約を宣言していない場合は、記録も今も空のため一致と扱い、中身の変化は確かめられない。この時は実行の前に「要約（digest）が宣言されていない」注意を出す（既存の定義を壊さないため、止めはしない。要約の宣言を推奨する）。project.json の mods に無い MOD は、要約の注意ではなく「mods に登録してください」の注意を出す。
- 成果物（基底モデル）との対応づけ: `oll bench --preset <*.model-preset.json>` で、結果に成果物の id と sha256 を記録する。成果物の違う途中結果は再開を止め、比べる時は注意を出す。
- 並列実行: `oll bench --parallel N`（1〜16、既定 1）。問題を同時に N 件まで解き、結果は定義の順に並べる。期限切れの時は、順番が揃う所までを途中結果に残す。ただし、今の MOD のプロセスは呼出しを直列にする（`core/internal/mod/process.go` の invokeMu）ため、N を上げても速くならない。N が 2 以上の時は注意を出し、所要時間は待ち時間を含む。実際に速くするには、MOD 側で同時の呼出しに対応させる必要がある（別の単位）。期限切れで捨てた答えは、再開の時にもう一度 LLM を呼ぶ費用になるため、並列は費用が増える点にも注意する。
- 所要時間: 問題ごとに `duration_ms` を記録し、概要に平均応答を出す。
- 答えの長さ: 概要に、答えが空でない問題の平均の長さを出す。長さはルーン数（Unicode のコードポイントの数）で、結合文字や絵文字は人が数える文字数と一致しない。平均は整数除算で小数を切り捨てる。結果の `output` から数えるため、記録の形式は増やさない（`output` が残っている古い結果にも使える）。
- 試験: 並列の順番・同じ結果になること・期限切れで飛び番にならないこと（`internal/bench/parallel_test.go`）。成果物の読込み・再開の拒否（id と要約の両方を比べる）・RunBench を通した記録（`cli/bench_artifact*_test.go`）。

## 7. 未実装（後の単位）

- 評価の指標のうち、トークン数。MOD の呼出しの結果にトークン数が入っていないため、数えるには MOD 側（プロトコル）の対応が要る。出力の長さは実装済み（§6）。
