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

- W08（世代名の連番）は未完です。既存の世代名（checkpoint-step<8桁>.pt）は変えられないため、名前の検査だけを追加し（checkpoint_retention.check_generation_order）、読込みへの配線は後続の単位です。作業表に残しています。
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

### 5.11 翻訳の取り込みへの対訳の検査（W11）

- W11 は、D08 の check_pairs を、系列→系列の学習データの読込み（seq2seq.py の read_pairs）に配線します。
- 新しい関数 read_pairs_checked(path) は、read_pairs で読んだ対を check_pairs に渡し、「N 件目」の問題の組を除いて返します。全部が除かれた時は ValueError にします。read_pairs の関数の中身は変えていません。
- 学習の要求に pair_check（既定は偽）を足し、真の時だけ read_pairs_checked を使います。偽（既定）の時は従来の read_pairs のままで、parallel_pair_check は読み込みません（遅延 import）。pair_check が真偽値でない時は ValueError にします。
- 試験は test_pair_import_wiring.py の 6 件です（既定の経路・opt-in・除外・全除外、実物の check_pairs での除外）。test_seq2seq_limits と合わせて 11 件 OK です。
- 既定は無効のため、従来の学習は変わりません。画面（gui）からの指定は未接続で、後続の単位です。
