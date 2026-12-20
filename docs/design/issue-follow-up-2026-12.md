# Issue #136〜#145 の追跡（2026 年 12 月）

> 目的: 新しく届いた研究・品質の Issue を、実装できる単位に分けて作業表へ登録する。Issue の本文は外部から届いた内容として扱い、採否は一次資料と既存の設計で確かめてから決める。
> 状態: 設計（登録済み。実装は作業表の B01〜B10 で進める）
> 最終確認日: 2026-12-20

## 1. 対応の一覧

| Issue | 内容 | 作業 | 形 |
| --- | --- | --- | --- |
| #136 | 小型モデル共通ベンチマークの記録 | B01 | 記録の形式を作る純粋な関数 |
| #136 | bits per byte の換算 | B02 | 損失からの換算と検査 |
| #142 | 段階蒸留と層の省略 | B03・B04 | 段階の計画と、層の選択の計画 |
| #142 | カリキュラム（難易度の順） | B05 | 長さによる並べ替え |
| #145 | 学習データの汚染検出 | B06 | 正規化した重複の検出 |
| #145 | データ配分 | B07 | 種類ごとの重みの配分計算 |
| #143 | 選好学習の比較データ | B08 | chosen と rejected の形式検査 |
| #141 | 推論時学習の上限 | B09 | 更新回数の上限の検査 |
| #144 | 構造探索の候補 | B10 | 構造名と設定の組の列挙 |

## 2. 方針

- 各作業は、既存の設計と学習の入口（trainer・serve）に影響しない純粋な関数を先に作る。配線は後続の単位で行う。
- 性能の主張はしない。測定は GPU の環境で行い、本設計では形と検査を定める。
- #135（検証）は Q01・Q02 として別に扱う。

## 3. 残り

- 配線（画面と学習への組み込み）は後続の単位で行う。
- 研究の採否は、一次資料を確かめてから決める。

## 4. 実装の結果（この単位）

- #135（Q01）: hyena の位置を arange(L)/L から arange(L)/POS_SCALE（1024）に変えた。系列長に依らない位置になり、prefix 不変の試験（test_hyena_prefix）が通る。注意: POS_SCALE 導入前に保存した hyena の成果物は、位置の値が変わるため出力が変わる。既存の hyena の成果物は再学習が要る。
- #135（Q02）: RWKV・RetNet・Mamba は forward に状態の受け渡しが無いため、状態引継ぎの試験は skip になる。受け渡しの実装は Q03 で行う（未実施）。
- #136（B02）・#142（B06 の汚染検出）・#136（B01 の記録）・V01〜V03 は純粋な関数として追加。配線は後続の単位。

## 5. 追加の対応（第二の波）

| Issue | 内容 | 作業 | 形 |
| --- | --- | --- | --- |
| #137 | BitNet b1.58 の 3 値量子化 | C01 | 重みを -1・0・1 とスケールに量子化する純粋な関数 |
| #138 | 重み共有の層の計画 | C02 | n_layer を共有ブロックの列に割り付ける計画 |
| #138 | 適応計算量の停止判定 | C03 | 反復の変化量が閾値未満で止める判定 |
| #143 | 継続学習の経験再生 | C04 | 容量上限つきの reservoir 抽出 |
| #146 | 演算の中間表現（FPGA 向け） | C05 | 演算の列を辞書で表し、形と順序を検査 |
| #140 | 文字の区切り規則 | C06 | 空白と句読点で区切る位置の列 |

### 5.1 第二の波の実装結果（2026 年 12 月）

| ID | Issue | 実装 | 試験 |
| --- | --- | --- | --- |
| Q03 | #135 | RWKV・RetNet・Mamba に forward_with_state を追加し、前後に分けた入力が一括と一致することを確かめる | test_state_continuation ほか 37 件 OK（skip なし） |
| C01 | #137 | bitnet_quant.py の quantize_ternary（3 値量子化とスケール） | test_bitnet_quant OK |
| C02 | #138 | shared_layer_plan.py の plan_shared_layers（共有ブロックへの循環割付） | test_shared_layer_plan OK |
| C03 | #138 | adaptive_halt.py の should_halt（変化量が閾値未満で停止） | test_adaptive_halt OK |
| C04 | #143 | replay_reservoir.py の reservoir_sample（Algorithm R、seed で再現） | test_replay_reservoir OK |
| C05 | #146 | op_ir_check.py の check_ir（形・順序・重複の検査） | test_op_ir_check OK |
| C06 | #140 | boundary_positions.py の boundary_positions（空白と句読点の区切り） | test_boundary_positions OK |

- 上の純粋な関数は、学習画面・学習本体にはまだ配線していません。配線は後続の単位で行います。
- Q03 の状態の受け渡しは、RWKV・RetNet・Mamba の 3 つに限ります。ほかの arch への拡張は別の単位です。

### 5.2 利用者の補助機能の純粋な関数（第三の波）

| ID | 利用者の要望 | 実装 | 試験 |
| --- | --- | --- | --- |
| D02 | 他のタスクが GPU を使う時の退避 | vram_eviction_plan.py の plan_eviction（idle 時間の長い順に退避） | test_vram_eviction_plan 9 件 OK |
| D03 | CPU の占有率の調整 | cpu_thread_budget.py の thread_count（最低 1、最大はコア数） | test_cpu_thread_budget 11 件 OK |
| D04 | 学習の優先度 | priority_nice.py の nice_for（低 10・標準 0・高 -5） | test_priority_nice 6 件 OK |

- 上の関数は、学習画面・学習本体にはまだ配線していません（後続の単位）。
- 高の優先度（負の nice 値）は権限が要るため、関数は値だけを返し、権限の確認は呼び出し側で行います。
- D05（layer_shard_names）: 層ファイルの連番名（layer_0001 形式）と、名前の列の連番・重複・欠番の検査。test_layer_shard_names 14 件 OK。学習本体への配線は後続の単位。

### 5.3 チャットと文書の検査（第四の波）

| ID | 利用者の要望 | 実装 | 試験 |
| --- | --- | --- | --- |
| E01 | チャットの Markdown 表示 | markdown_check.py の check_markdown（コードブロックの未閉・表の列数） | test_markdown_check 6 件 OK |
| E02 | 翻訳の用語の統一 | glossary_check.py の check_glossary（用語集の訳語の欠落） | test_glossary_check 7 件 OK |
| E03 | 文章校正の差分 | proofread_diff.py の proofread_diff（文字単位の挿入・削除・置換） | test_proofread_diff 12 件 OK |
| E05 | 文書ルールの規則表 | rule_table_check.py の check_rule_table（id・例文・反例・矛盾） | test_rule_table_check 8 件 OK |
| E06 | 学習の再開の状態 | resume_state_check.py の check_resume_state（必須キー・版・bool の拒否） | test_resume_state_check 9 件 OK |

- 上の関数は、チャット・翻訳・学習画面にはまだ配線していません（後続の単位）。

### 5.4 補足説明の位置と文脈の予算（第五の波）

| ID | 利用者の要望 | 実装 | 試験 |
| --- | --- | --- | --- |
| E04 | 補足説明の挿入位置 | annotation_position.py の pick_annotation_positions（語の直後・昇順・同位置はまとめる） | test_annotation_position 12 件 OK |
| D06 | チャットの文脈の上限 | chat_context_budget.py の trim_context（古い順に落とす・最新 1 件は保護） | test_chat_context_budget 8 件 OK |

- 上の関数は、チャット・補足の画面にはまだ配線していません（後続の単位）。

### 5.5 エージェントのツール呼出しの検査（第六の波）

- D07（tool_args_check.py の check_tool_args）: ツールの定義（必須・任意のキーと型）に照らし、必須の欠落・余計なキー・型違い・bool の拒否を検査する。test_tool_args_check 8 件 OK。エージェントの実行部分への配線は後続の単位。

### 5.6 チェックポイントの保持上限（第七の波）

- D01（checkpoint_retention.py の plan_retention）: 保持件数と合計バイトの上限を、最新 1 件を必ず残す規則で計画する純粋な関数。既存の enforce_retention（U441）とは別の関数で、既存の動作は変えていない。test_checkpoint_retention 27 件（既存 19 + 新規 8）OK。学習本体への配線は後続の単位。

### 5.7 純粋な関数の配線（第八の波）

| ID | 配線先 | 内容 | 判断 |
| --- | --- | --- | --- |
| W01 | 学習の保存経路（trainer.py） | 既存の保存削除（enforce_retention）と併用する plan_retention の opt-in（既定は何もしない） | 既存の削除を変えない。明示指定時は最良が消えうるため注意 |
| W02 | OpenAI 互換 API（serve_openai.py） | 文脈の列を trim_context で予算内に収める（既定は無効） | gui のチャットは最新 1 件のみ送るため、配線は API 側 |
| W03 | 学習の起動（resources.py・trainer.py） | CPU 占有率と優先度を、指定がある時だけ適用。高は権限が無い時 0 に戻し警告 | 指定なしは従来どおり |
| W04 | GPU 退避（vram_eviction_record.py） | 退避計画を状態へ記録する（実際の移動はしない） | enough=False でも止めない |
| W05 | 補助機能の op（assist_ops8.py・serve_main.py） | 用語集の検査と校正の差分を LEARN_OPS に登録 | 既存の登録の形に合わせる |
| W06 | エージェントのツール呼出し（agent.py） | 定義がある道具だけ check_tool_args で検査 | 定義が無ければ従来どおり通す |
| W07 | 再開の経路（trainer.py） | 再開の直後に check_resume_state で検査し、不正なら拒否 | 現行の状態ファイルに version が無いため、版は 1 を固定で渡す（実際の状態ファイルは後続で導入） |

- W08（世代名の連番）は 5.12 節で配線しました（既定は無効）。世代名は変えず、読込み時の検査だけを足します。
- 上の配線のうち、画面（gui）からの操作は未接続です。

### 5.9 補助機能の画面への配線（G12）

- 用語集の検査（utility_glossary_check）と校正の差分（utility_proofread_diff）を、学習画面の補助機能の選択欄に加えた。
- 入力欄は二つずつ。用語集の検査は「対訳の列（JSON）」と「用語集（JSON のオブジェクト）」、校正の差分は「原文」と「修正文」。実行は既存の callOp（POST /ops/<名前>）を使い、結果は既存の JSON 表示に出す。
- 入力の検査は gui/learn/utility_panel.js の BUILDERS（validateUtility）で行い、誤りは画面の文言と欄の印で示して送らない。新しい依存・新しい CSS は追加していない。
- 試験は tools/gui/test_utility_g12.js（6 件 OK）。既存の補助機能の試験（86 件）は、二つの op を除外する一行の変更だけで通る。

### 5.8 注記の位置の op（W10）

- W10 の第一段として、annotation_position.py の pick_annotation_positions を assist_ops9.py の op（utility_annotation_position）にし、serve_main.py の LEARN_OPS と登録に加えた。要求は {text, terms}、結果は {items: [{term, position}]}。不正な型・空文字列の語は trainer.InputError（400）。
- 試験は test_assist_annotation_wiring（4 件）。既存の test_serve_main と test_annotation_position は同じ単位で通す。
- チャットの応答への適用（Markdown 表示の E01 と注記の配置を応答に当てる）は画面（gui）側の作業のため未接続です。W10 は作業表に残し、次の単位で扱います。

### 5.9 学習の状態の保存（W12）

- 一時停止のたびに、再開用の状態（version・step・arch・checkpoint）を状態ファイルへ書く関数 write_resume_state を、core/cmd/mods/train/resume_state_write.py に置きます。
- 書く前に E06 の check_resume_state で検査し、不正な state は ValueError にして何も書きません。
- 保存は既存の atomic_io.atomic_write_json（一時ファイルへ書いてから置き換え）を使うため、途中で失敗しても元の状態ファイルは壊れません。
- trainer.py の再開経路には配線しません（オプトイン）。既定の学習の動きは変えません。
- 試験は test_resume_state_write.py（往復・途中失敗・不正 state の拒否）と、既存の test_resume_state_check.py を合わせて実行します。

### 5.8 学習用テキストの作成（第九の波）

- X02（rule_table_corpus.py の build_rule_corpus）: 検査済みの文書ルールの規則表（E05）から、各規則の例文を規則の順に 1 行 1 文で並べた学習用テキストを作る純粋な関数。件数の上限（既定 3）ごとに先頭から取り出し、空白を除く。反例は使わない。出力は同じ入力なら同じ内容になる。規則表の検査は check_rule_table に任せ、問題があれば ValueError にする。test_rule_table_corpus 9 件、test_rule_table_check 8 件 OK。学習本体・画面への配線は後続の単位。

### 5.15 学習用テキストの重複除去（H02）

- corpus_dedupe.py の dedupe_lines は、X02 の build_rule_corpus が作った行の list から、重複する行と空白だけの行を除く純粋な関数です。出現順を保ち、先に出た行を残します。行の内容は変えず、比較は文字列の完全一致で行います。
- 入力が list か tuple でない場合、または要素が str でない場合は ValueError にします。引数は変更しません。
- 試験は test_corpus_dedupe.py（空・重複なし・重複あり・空白行・完全一致の比較・決定性・不正入力の 8 件）です。test_rule_table_corpus と合わせて実行します。
- 未接続: 学習本体・画面への配線は後続の単位です。

### 5.8 対訳データの検査（D08）

- D08（parallel_pair_check.py の check_pairs）: 翻訳の対訳データ（原文と訳文の組）について、空の文・長さ比の超過・重複を検出し、問題の文字列のリストを返す純粋な関数です。既定の長さ比の上限は 4.0 です。除外は行わず、呼び出し側が決めます。引数の型や値が不正な時は ValueError にします。
- 試験は test_parallel_pair_check の 14 件です。配線（翻訳の取り込み時に不正な組を除く処理）は W11 として作業表に残しています。

### 5.10 チャット応答の Markdown 警告（W09）

- W09 は、E01 の check_markdown（未閉のコードブロック・表の列数）を OpenAI 互換の応答経路（serve_openai.py）へ配線します。
- 新しい関数 add_markdown_warning(text, enabled=False) は、enabled が偽なら文を変えずに返します。真で問題があれば、末尾に空行と「[表示の注意] 」の行を足します。
- with_openai に引数 markdown_check（既定は偽）を足し、真の時だけ生成の直後に警告を添えます。非ストリームと SSE の両方に効きます。
- 既定は無効のため、従来の応答は変わりません。check_markdown 自体は変えていません。
- 試験は test_chat_markdown_wiring.py の 7 件です（無効・問題なし・問題あり、および HTTP 経路の非ストリームと SSE）。test_serve_openai と test_markdown_check を合わせて 20 件 OK です。
- gui のチャットへの配線と、警告を応答の本文に混ぜない表示方式は後続の単位です。

### 5.10a チャット応答への注記と警告の表示（W15）

- 応答の文（W09 の add_markdown_warning が付けた「[表示の注意] 」の行を含みうる）から、末尾の警告を分けて本文の下に小さく出します。本文は一字も変えません。注記の位置（W10 の utility_annotation_position の items）があれば、同じく本文の下に「注記の位置: 「語」の後ろ（先頭から N 字）」として出します。
- 純粋な関数は gui/chat/response_notes.js（splitMarkdownWarning・noteLines・buildResponseNotes）に置きます。通信や DOM には触れません。注記の位置は字数（コードポイント）で上限を検査し、不正な一件は除きます。
- 画面（app.js の renderMsg）は、返答の本文を Markdown で描いた後、注記の行を textContent で足します（HTML として解釈しません）。注記の位置は履歴の項目 positions があれば使います。既存の CSS には規則を足さず、行の文字を小さく薄く出す style だけを付けます。
- 試験は tools/gui/test_response_notes.js（10 件、node --test）です。
- 未接続: 位置を求める語の一覧の出どころと、履歴の positions へ入れる経路は未実装です。現在の画面は positions を受けるだけで、呼び出しはまだありません。

### 5.11 翻訳の取り込みへの対訳の検査（W11）

- W11 は、D08 の check_pairs を、系列→系列の学習データの読込み（seq2seq.py の read_pairs）に配線します。
- 新しい関数 read_pairs_checked(path) は、read_pairs で読んだ対を check_pairs に渡し、「N 件目」の問題の組を除いて返します。全部が除かれた時は ValueError にします。read_pairs の関数の中身は変えていません。
- 学習の要求に pair_check（既定は偽）を足し、真の時だけ read_pairs_checked を使います。偽（既定）の時は従来の read_pairs のままで、parallel_pair_check は読み込みません（遅延 import）。pair_check が真偽値でない時は ValueError にします。
- 試験は test_pair_import_wiring.py の 6 件です（既定の経路・opt-in・除外・全除外、実物の check_pairs での除外）。test_seq2seq_limits と合わせて 11 件 OK です。
- 既定は無効のため、従来の学習は変わりません。画面（gui）からの指定は未接続で、後続の単位です。

### 5.14 学習画面の資源の欄（G10）

- 学習画面（gui/learn）に、CPU 占有（cpu_percent・1〜100 の整数）と優先度（priority・低・標準・高）の欄を足し、学習の要求に入れます。値の検査は新しい純粋な関数 gui/learn/learn_limits_form.js の validateLimitsForm で行い、誤りは画面の欄の印と文言で示して送りません。
- 規則は backend の定義に合わせます。占有は cpu_thread_budget.thread_count（1〜100）、優先度は priority_nice.nice_for（低・標準・高）、要求の受け口は resources.budget_cfg（W03）です。空は指定なしとして要求に入れないため、従来の要求と同じになります。
- 保持上限（keep_checkpoints・checkpoint_max_bytes）と再開（resume）は、既存の欄と validateTrain の検査をそのまま使います（追加はしません）。
- 自動調整（validateAuto）には、この二つの項目を送りません（既存の ADV_KEYS と同じ扱い）。
- 優先度「高」は権限が無い時、backend が警告を出して標準で続けます。画面では説明文だけを添えます。
- 試験は tools/gui/test_learn_limits_form.js の 10 件です（検査・空の扱い・誤りの除外・規則の一致・画面の配線）。実行は `cd tools/gui && node --test test_learn_limits_form.js` です。
- 個人情報や外部への送信は含みません。新しい依存・新しい CSS は追加していません。

## 6. H03: 容量の見積もり

- 目的: 保存する世代の数と 1 件の大きさから、必要な容量を返す。保存計画 checkpoint_retention.plan_retention（max_count）と併用する。
- 実装: core/cmd/mods/train/checkpoint_budget_estimate.py の `estimate_budget(max_count, size_bytes)`。戻り値は `total_bytes`（max_count × size_bytes）と `total_gb`（10 の 9 乗バイトで割った値）の 2 キー。
- 検査: max_count と size_bytes は 0 以上の int。bool・float・文字列・負の値は ValueError。0 件・0 バイトは合計 0 を返す。
- 試験: core/cmd/mods/train/test_checkpoint_budget_estimate.py（0 件・通常・境界・不正入力の 10 件）。`test_retention_wiring` と合わせて 19 件 OK。
- 範囲: 純粋な関数だけを追加した。既存の関数は変えず、容量の上限との比較や画面・学習への配線は後続の単位で行う。

### 5.2 H01: 対訳データの統計

- 目的: 対訳データの件数・平均の長さ・空の組の件数を、純粋な関数で求める。学習の状態には触れない。
- 実装: `core/cmd/mods/train/pair_stats.py` の `pair_stats(pairs)`。戻り値は `count`・`avg_src_len`・`avg_tgt_len`・`empty_count` の辞書。
- 判断: 長さは文字数（前後の空白は除かない）。空とみなすのは strip 後に空の値。空の組は原文か訳文の少なくとも一方が空の組として一件に数える。組が 0 件のときの平均は 0.0。
- 不正入力: 列でない、組が 2 要素でない、要素が文字列でない場合は ValueError。
- op: `assist_ops9.py` の `utility_pair_stats`（要求は `pairs`）。`OPS` に登録する。許可リスト `LEARN_OPS` への追加は配線の単位で行う（未実施）。
- 試験: `test_pair_stats.py`（空・通常・空文字の件数・不正入力・op の呼び出しと登録）。`test_assist_annotation_wiring.py` の OPS の完全一致の検査は、二つの op の名前を並べる形に直した。

### 5.2a H06: 対訳データの統計の画面

- 目的: H01 の対訳データの統計（utility_pair_stats）を、学習画面の補助機能から呼べるようにし、件数・平均の長さ・空の件数を表で見せる。
- 実装: `gui/learn/utility_panel.js` に op を追加した（入力欄は `pairs` の JSON 一つ。各組は `[原文, 訳文]` の二つの文字列）。検査は `BUILDERS` で行い、空の欄・JSON として読めない・形が違う場合は画面で止めて送らない。空の列 `[]` は 0 件として通す。結果の表は `pairStatsRows`（件数・原文と訳文の平均の長さは小数第 2 位・空の件数）で作り、`gui/learn/index.html` の `util-pair-table` に出す。JSON の表示はそのまま残す。
- 配線: `serve_main.py` の許可リスト `LEARN_OPS` に `utility_pair_stats` を加えた（H01 で未実施だった配線）。新しい依存と新しい CSS は追加していない。
- 試験: `tools/gui/test_pair_stats_panel.js`（7 件 OK。`cd tools/gui && node --test test_pair_stats_panel.js`）。既存の `test_utility_panel.js` は、G12 と同じく H06 の op を除外する一行の変更だけで通る。

### 5.12 世代名の連番の読込時検査（W08）

- 目的: 既存の世代名（checkpoint-step<8桁>.pt）は変えず、保存先の世代名の形式と昇順を読込み時に検査する。既存の成果物を読めなくしない。
- 実装: `checkpoint_retention.check_generation_order`（既存）を使う。`checkpoint_status.py` に `generation_order_check`（名前を集めて昇順に検査）と `checkpoint_status_read`（`check_order` が真の時だけ結果に `order` を足す）を追加した。
- 配線: 読込み系の op `checkpoint_status`（`checkpoint_status_op`）が `checkpoint_status_read` を通る。`check_order` は既定で偽。省略時の結果は従来と同じで、キーを増やさない。
- 判断: 連番は保存間隔による欠番を許す。検査するのは形式と昇順・重複だけ。名前の変更はしない。
- 不正入力: `check_order` が bool でなければ ValueError（op では 400）。形式違いの名前は `order.errors` に警告を入れ、ファイルは消さない。
- 試験: `test_generation_read_check.py`（既定オフ・有効時の正常・形式違い・リンクとフォルダ・保存先なし・不正入力・op の 400）。
- 実行: `cd core/cmd/mods/train && python3 -m unittest test_generation_read_check test_generation_order test_retention_wiring -q`（17 件 OK）。

### 5.13 GPU 退避計画の記録の画面（G13）

- 目的: `vram_eviction_record.record_eviction_plan` が状態 JSON に書いた退避計画の記録（時刻・要求者・必要量・退避候補・解放量・足りたか）を、学習画面に読み取り専用で出す。
- 部品: `gui/learn/eviction_panel.js`（`EvictionPanel`）。`parse` で形の合わない記録を捨て、新しい順に最大 20 件へ絞る。`render` は `textContent` で描き、状態は書き換えない。
- 画面: 評価の履歴の下に「GPU 退避計画の記録（読み取りのみ）」の欄を置く。記録が無ければ「記録なし」と出す。
- 判断: 記録の取得元（読み取りの op や API）は、この単位では足さない。画面の欄は `renderEviction()` で空の記録から始まり、現状は常に「記録なし」になる。記録を読む経路は後続の単位で足す。
- 試験: `tools/gui/test_eviction_panel.js`（10 件 OK）。実行: `node --test tools/gui/test_eviction_panel.js`。

### 5.12 チャット画面の画像の添付と文脈の予算（G11）

- 画像の添付: 「画像を送る」で選んだ画像は、既存の検査（gui/chat/image_attach.js の checkImageAttach）を通したあと、一辺を縮小して画素の配列にし、既存の送信（`image_describe`）で送る。新しい依存と新しい送信の形式は足していない。
- 文脈の予算の表示: gui/chat/context_budget.js の contextUsage が、chat_context_budget.py の trim_context と同じ規則（新しい発言から予算内に収まる分を残し、収まらない発言より古いものは落とす。最新の 1 件は必ず残す）で残る範囲を求める。欄（`#context-budget`）には「使用 / 予算、残り」を一行で出す。
- 目安である理由: トークン数は文字数から求める目安である。正確な数は配信側の tokenizer にあり、画面は持たない。表示の文にも「目安・文字数で数えています」と書く。
- 既定の予算: 画面の既定は 4096 トークン（DEFAULT_BUDGET_TOKENS）。配信の CONTEXT_BUDGET_TOKENS（既定は None＝刈り込まない）とは別の表示用の値である。画面の要求は一文ずつ（kind が text）なので、表示は「会話を文脈に入れたら残る範囲」の目安になる。
- 試験: `tools/gui/test_chat_image_budget.js`（9 件 OK）。実行: `node --test tools/gui/test_chat_image_budget.js`。既存のチャット画面の試験（26 ファイル）も通る。
- 残り: 配信の予算の値を画面へ渡す経路（capabilities への追加など）は後続の単位で行う。

### 5.12a 配信の文脈の予算の値を画面へ渡す（W14）

- 目的: 配信の `serve_openai.CONTEXT_BUDGET_TOKENS`（既定は None＝刈り込まない）の値を、チャット画面の予算表示（G11）の上限に使えるようにする。
- 経路: 既存の `GET /v1/models` の応答に項目 `context_budget_tokens` を一つ足す（`budget_fields`）。既存の `object` と `data` は変えない。画面は同じ origin の `/v1/models` を読み、値が正の整数ならそれを、無ければ（null・取得の失敗を含む）既定の 4096 を上限にする。
- 画面: `context_budget.js` に純粋な `resolveBudget` を足す。`app.js` は `contextBudgetTokens` に値を入れて `updateBudget` で使う。
- 試験: `core/cmd/mods/train/test_context_budget_value.py`（設定なし＝null、設定あり＝2048、既存の項目の維持）と `tools/gui/test_context_budget_value.js`（既定 4096、上書き、app.js の配線）。
- 実行: `cd core/cmd/mods/train && python3 -m unittest test_context_budget_value test_serve_openai_context_budget -q`、`cd tools/gui && node --test test_context_budget_value.js test_chat_image_budget.js`。

### 5.12 中断した学習の再開ボタン（G14）

- 学習画面の成果物の欄の下に、「中断した学習のフォルダ」の欄と「再開の状態を調べる」「中断した学習を再開」の二つのボタンを足した。
- 「再開の状態を調べる」は新しい op `resume_state_check`（POST /ops/resume_state_check）を呼ぶ。op はフォルダ直下の resume_state.json を読み、E06 の check_resume_state で検査した結果 {ok, errors} を返す（core/cmd/mods/train/resume_state_op.py）。検査の基準は check_resume_state の一つだけで、画面では再実装しない。
- 画面の判定は gui/learn/resume_button.js の resumeButtonView が行う。検査が通り errors が空の時だけ押せ、不正・矛盾（ok が真で errors がある）・結果が無い時は押せず、理由を文に出す。
- 「中断した学習を再開」は検査が通った時だけ、既存の resumeFromList（学習の欄へ入れて「チェックポイントから再開」を選び、学習の入口を呼ぶ）に流す。欄を書き換えると押せなくなる。
- 状態ファイルが無い・読めない時は、再開せず理由を出す。新しい依存と新しい CSS は追加していない。
- 試験は tools/gui/test_resume_button.js（12 件）と core/cmd/mods/train/test_resume_state_op.py（8 件）。許可リストの試験（test_screen_ops_allowlist）も通る。
- 未接続: 学習の実行（trainer.py）が再開の状態ファイルを書く経路は W12 の方針どおり既定では呼ばない（オプトイン）。そのため、現状の学習が出すのは状態ファイルが無い場合で、再開ボタンは検査の結果を示す入口として働く。

## 7. H07: 学習画面の容量の見積もり

- 目的: 学習画面に、保存する世代の数と 1 件の大きさ（バイト）から必要な容量を見積もる欄を出す。見積もりは H03 の estimate_budget（core/cmd/mods/train/checkpoint_budget_estimate.py）と同じ式で、画面側の純粋な関数で計算する。
- 実装: gui/learn/budget_estimate.js の `estimateBudget(maxCount, sizeBytes)`（合計バイト = 世代数 × 1 件のバイト、GB = 合計バイト ÷ 10 の 9 乗）と、画面の一行にする `budgetText`。欄（`#bgt-count`・`#bgt-size`）と結果の欄（`#bgt-result`）は学習画面の GPU 退避計画の記録の下に置き、app.js が入力のたびに描く。
- 検査: 世代数と 1 件のバイトは 0 以上の整数だけ受け付ける。空・負・小数・符号・文字は理由の文を出して止まる。合計が安全な整数の範囲（2 の 53 乗未満）を超える時は、正確に出せないと止まる。
- 境界: サーバーの op は増やさない。通信はせず、画面だけで計算する。新しい依存と新しい CSS は追加していない。
- 試験: tools/gui/test_budget_estimate.js（9 件）。実行: `node --test tools/gui/test_budget_estimate.js`。式が estimate_budget と同じことを、同じ入力の結果で確かめる。
- 残り: 保存の上限との比較や、保存計画（checkpoint_retention）の世代数を画面の欄へ渡す経路は後続の単位で行う。

## 7. H04: 画像のクラス名の検査

- 目的: 画像のクラス名（ラベル）の一覧を、学習の前に検査する。空・重複・長すぎる名前を問題として返す。学習の状態や資源には触れない。
- 実装: `core/cmd/mods/train/vision_label_check.py` の `check_labels(labels, max_len=64)`。戻り値は問題の文の list（問題が無ければ空の list）。
- 判断: 空とみなすのは、空文字列と空白だけの名前。長さは文字数で、max_len を超えたものを問題にする（ちょうど max_len は可）。重複は二度目以降の出現を問題にし、空の名前は重複の対象にしない。前後の空白は除かず、そのまま比べる。
- 不正入力: labels が list でない・要素が str でない、max_len が 1 以上の int でない（bool を含む）場合は ValueError。
- op: `assist_ops9.py` の `utility_label_check`（要求は `labels` と任意の `max_len`、既定 64）。結果は `{"problems": [...]}`。`OPS` に登録する。許可リスト `LEARN_OPS` への追加は配線の単位で行う（未実施）。
- 試験: `test_vision_label_check.py`（問題なし・空・空白・重複・長さ（既定と指定）・不正な型と上限・op の結果と登録）。`test_assist_annotation_wiring.py` の OPS の完全一致の検査は、新しい名前を含めて更新した。
- 実行: `cd core/cmd/mods/train && python3 -m unittest test_vision_label_check test_assist_annotation_wiring -q`（15 件 OK）。
- 範囲: 純粋な関数と op の登録だけを追加した。画面や学習への配線は後続の単位で行う。

### 5.16 推論時学習の上限の op（H05）

- 目的: `time_train_limits.check_limits`（推論時学習の更新回数 steps と学習率 lr の上限の検査）を、補助機能の op として呼べるようにする。
- op 名: `utility_time_window_check`。`core/cmd/mods/train/assist_ops9.py` の `utility_time_window_check_op` が担当し、`OPS` に登録する。既存の op は変えない。
- 要求: `steps`（整数）と `lr`（数）は必須。`max_steps`（整数・既定 64）と `max_lr`（数・既定 1e-2）は省けば既定値を使う。
- 結果: 許可された時は `{ok: true, steps, lr}`。
- 不正入力: 型の誤り（steps が整数でない・bool、lr が数でない、上限の型が誤り、項目が無い）と範囲外（判定関数の ValueError）は、既存の op と同じく `trainer.InputError`（400）にする。
- 許可一覧: `serve_main.py` の `LEARN_OPS` に名前を足す。学習画面からの呼出しは、この単位では画面に配線しない（後続の単位で扱う）。
- 試験: `core/cmd/mods/train/test_time_window_op.py`（許可・既定値と境界・指定の上限・拒否・型の誤り・登録）。`test_assist_annotation_wiring.py` の OPS 完全一致の検査は新しい名前を含めて更新した。
- 実行: `cd core/cmd/mods/train && python3 -m unittest test_time_window_op test_assist_annotation_wiring test_time_train_limits -q`。

### 5.17 検索用の語句の正規化（S01）

- 目的: 検索に使う語句を、表記のゆれを減らして比べられる形にする。全角と半角、大文字と小文字、余分な空白の差を無くす。
- 実装: `core/cmd/mods/train/search_normalize.py` の `normalize_term(text)`。処理は NFKC（全角半角の統一）、小文字化、前後と連続の空白を半角空白 1 つにする順。空白だけの入力は空文字を返す。
- 不正入力: str 以外（bool・None・bytes・列を含む）は ValueError。
- op: `assist_ops9.py` の `utility_search_normalize`（要求は `text`）。結果は `{"text": ...}`。不正な型は trainer.InputError（400）。`OPS` に登録する。許可リスト `LEARN_OPS` への追加は配線の単位で行う（未実施）。
- 試験: `test_search_normalize.py`（全角半角・大小・空白・空・不正な型・op の結果と登録）。`test_assist_annotation_wiring.py` の OPS の完全一致の検査は、新しい名前を含めて更新した。
- 実行: `cd core/cmd/mods/train && python3 -m unittest test_search_normalize test_assist_annotation_wiring -q`。
- 範囲: 純粋な関数と op の登録だけを追加した。検索の画面や学習への配線、S02（重複の除去）は後続の単位で行う。

### 5.17 容量不足時の退避計画（E07）

- 目的: 容量が足りない時に、古い世代を退避先へ移す計画を返す。保存計画 `plan_retention` と併用できる形にする。
- 部品: `core/cmd/mods/train/evacuation_plan.py` の `plan_evacuation(generations, free_bytes, need_bytes)`。純粋な関数で、ファイルには触れない。
- 入力: `generations` は `{name, step, bytes}` の列（`plan_retention` の `checkpoints` と同じ形）。`free_bytes` と `need_bytes` は 0 以上の整数。
- 出力: `{"move": [名前（古い順）], "enough": 真偽}`。step の新しい 1 件は必ず `move` に入れない。空きと選んだ分の合計が `need_bytes` 以上になるまで古い順に選ぶ。足りなければ `enough` を偽にし、移せるものを全て選ぶ。
- 不正入力: 型・値の誤り、`name` の重複は `ValueError`。
- 判断: 既存の `plan_retention` と `checkpoint_retention.py` は変えない。op や画面への配線は、後続の K01 で扱う。
- 試験: `core/cmd/mods/train/test_evacuation_plan.py`（足りる・足りない・最新を残す・空・不正入力・入力順）。
- 実行: `cd core/cmd/mods/train && python3 -m unittest test_evacuation_plan test_retention_wiring -q`（18 件 OK）。

### 5.17 退避計画の記録の読取り op（W13）

- W13 は、W04 の vram_eviction_record.record_eviction_plan が状態ファイルに書いた退避計画の記録を読み取る op（utility_eviction_read）を追加します。読むだけで、状態ファイルは書き換えません。
- 要求は {state_path}（記録を置いた状態ファイルのパス。空でない文字列）、結果は {state_path, count, latest, note} です。記録が無い（ファイルが無い・記録が空）時は latest を null、note を「記録なし」にして返します（例外にしません）。記録がある時は件数と最後の記録を返し、note は「記録あり」です。
- 不正な入力（state_path の型や空、JSON の誤り、list でない形、辞書でない記録）は trainer.InputError（400）にします。
- 実装は core/cmd/mods/train/eviction_read_op.py、登録は serve_main.py の LEARN_OPS と trainer.OPS です。既存の関数は変えません。
- 学習画面の退避欄（G13）への接続は、この単位では行いません（後続の単位で扱います）。
- 試験: core/cmd/mods/train/test_eviction_read_op.py（記録あり・なし・空の列・壊れた JSON・形の誤り・読取りで中身が変わらないこと・登録）。
- 実行: `cd core/cmd/mods/train && python3 -m unittest test_eviction_read_op test_serve_main test_screen_ops_allowlist -q`

### 5.17 画像生成の指示文の整形（N01）

- 目的: 画像生成の指示文（プロンプト）を、主題・画風・寸法から整えて作る。用途（写真風・イラスト・図など）は画風の欄に書く。
- 実装: `core/cmd/mods/train/image_prompt_build.py` の `build_image_prompt(subject, style=None, size=None) -> str`。標準ライブラリだけを使う純粋な関数です。
- 出力: 主題の文を「。」で終え、画風があれば「画風: …。」、寸法があれば「寸法: 幅Wpx × 高さHpx。」の行を続けます。主題の改行や連続する空白は一つの空白にまとめます。同じ入力なら同じ文字列になります。
- 不正入力: subject が文字列でない・空白だけ、style が文字列でない・空白だけ、size が幅と高さの 1 以上の int（bool を除く）の組でない場合は ValueError です。省略（None）は行を出しません。
- op: `assist_ops9.py` の `utility_image_prompt`（要求は `subject` 必須、`style` と `size`（[幅, 高さ] の列）は任意）。結果は `{"prompt": ...}`。`OPS` に登録し、不正入力は trainer.InputError（400）にします。既存の op は変えません。
- 配線: `test_assist_annotation_wiring.py` の OPS の完全一致の検査に新しい名前を加えました。許可リスト `LEARN_OPS` への追加と学習画面からの呼出しは、この単位では行いません（後続の単位で扱います）。
- 試験: `core/cmd/mods/train/test_image_prompt_build.py`（正常・省略・主題の空白の整え・空の主題・画風の不正・寸法の不正・決定性）。
- 実行: `cd core/cmd/mods/train && python3 -m unittest test_image_prompt_build test_assist_annotation_wiring -q`

### 5.17 長文の段落での分割（P01）

- 目的: 長文を段落の境界（空行）で、指定の文字数以内の塊に分ける。要約・翻訳の入力用。
- 実装: `core/cmd/mods/train/paragraph_split.py` の `split_by_paragraph(text, max_chars)`。戻り値は塊の文字列の list。
- 判断: 空行で段落に分け、上限以内の段落は隣と空行で詰めて一つの塊にする。段落が上限を超える時だけ、文の区切り（。！？と改行）で分けて詰める。一つの文も上限を超えれば上限の文字数で切る。各塊は前後の空白を取り、空白だけの塊は出さない。
- 不正入力: text が str でない、max_chars が 1 以上の int でない（bool を含む）場合は ValueError。
- op: `assist_ops9.py` の `utility_paragraph_split`（要求は `text` と `max_chars`、いずれも必須）。結果は `{"chunks": [...]}`。`OPS` に登録し、許可一覧 `serve_main.py` の `LEARN_OPS` に名前を足す。不正な型と上限は `trainer.InputError`。
- 試験: `test_paragraph_split.py`（短い文・段落の境界・長い段落・文の区切り・文字数での切り・空と空白だけ・文字の欠落なし・不正な引数）。`test_assist_annotation_wiring.py` の OPS 完全一致の検査は新しい名前を含めて更新した。
- 実行: `cd core/cmd/mods/train && python3 -m unittest test_paragraph_split test_assist_annotation_wiring -q`。
- 範囲: 純粋な関数と op の登録だけを追加した。画面への配線は後続の単位で行う。
