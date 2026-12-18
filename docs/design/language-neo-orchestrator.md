# Tomiya Language Neo: 手法オーケストレーション

> 目的: Transformer に限らず、複数の言語モデル手法（TAH・状態空間・N-gram・未検証の新手法など）を、利用者の資源に応じて組み合わせて学習・配信できる基盤を定める。
> 状態: 草案
> 最終確認日: 2026-12-17
> 関連: [Method Provider Contract](method-provider-contract.md)、[手法選択マトリクス](method-selection-matrix.md)、[Method / Recipe Resolution](method-recipe-resolution.md)、[アプリ純正の言語モデルRuntime](runtime-native.md)、[TAH（Tomiya Adaptive Hybrid）](tah-adaptive-hybrid.md)

## 要約

Tomiya Language Neo は、単一の手法ではなく「手法を組み合わせる仕組み」である。手法は Method Provider として登録し、層の配置・予算・資源の階層（VRAM / RAM / ストレージ / CPU）に応じて、組み立て順と退避先を決める。利用者の大半は一般の PC（VRAM 8〜16GB 程度、RAM 不足の場合あり）を想定し、データセンター向けの構成も同じ契約で扱えるようにする。純正 Runtime は、選ばれた手法だけを速く動かすよう共同設計する。

未検証の手法（富士通 PHOTON など）は、一次情報を確かめるまで「候補」とし、本採用の条件を満たすまで既定の組み合わせに入れない。

## 1. 目的と利用者

| 利用者の資源 | 想定 | 必要な動き |
| --- | --- | --- |
| VRAM あり（16〜24GB）、RAM あり | 一般のゲーミング PC | GPU で学習、余りの時間帯に実行、VRAM 不足時は RAM へ退避 |
| VRAM 小（8GB 以下）、RAM 十分 | 一般の PC | 層単位で VRAM と RAM を往復（オフロード）、遅くても完走 |
| VRAM も RAM も少ない | 古い PC、ノート | ストレージを使い、層を 1 つずつ読む。学習は小規模手法に寄せる |
| GPU なし | CPU のみ | 小規模手法（N-gram・小さな TAH）。時間がかかっても止めずに再開 |
| データセンター | 大規模 | 同じ契約で大きな構成を指定。オフロードは補助 |

## 2. 構成要素

1. **手法の登録（Method Provider）**: 手法ごとに、入出力・必要な資源・層の種類・試験の基準を宣言する。既存の契約に従う。
2. **組み立て（Composition）**: 層の並びを「手法の列」として表す。例: `MMMW MMMG`（TAH）、`SSSA`（状態空間と注意の混成）。組み合わせは次の規則で検査する。
   - 隣り合う層の隠れ次元と形式が一致すること。
   - 手法ごとの KV 状態（固定長・可変長）の種類を層ごとに記録し、合計の状態量を予算と照らす。
   - 検査に通らない組み立ては、理由付きで拒否する（黙って縮めない）。
3. **資源計画（Resource Plan）**: 予算（VRAM・RAM・ストレージ・時間帯）と組み立てから、層の配置先（VRAM／RAM／ストレージ）、退避の順番、同時に動かす量を決める。
4. **退避（Offload）**: 層単位で退避する。優先順は「次に使う層を VRAM に残す」「使い終わった層を RAM へ」「RAM も不足ならストレージへ」。ストレージへの退避は層の連番シャードを使う（[層の連番シャード保存](layer-shards.md)）。
5. **実行枠（Time and Load Policy）**: 時間帯の枠と、CPU・GPU の使用上限（例: 応答中は CPU を 1 コアに絞る、GPU を全部使う）。学習は中断しても、チェックポイントから再開できること。
6. **純正 Runtime の共同設計**: 選ばれた手法ごとに、純正 Runtime の生成経路を用意する。手法の能力は [Runtime Capability Contract](runtime-capability-contracts.md) で宣言する。

## 3. 手法の組み合わせ方

- **層の混成**: TAH の M 層（線形メモリ）と G 層（全体注意）を混ぜる、既存の方式。
- **段階の混成**: 前段で軽い手法（N-gram など）が候補を出し、後段で重い手法が選ぶ。
- **草案と検証**: 小さい手法が候補を出し、大きい手法が検証する（投機的な生成）。検証の結果を、正しさの基準とする。
- **未検証の手法**: 候補の段階では、組み立ての規則だけを宣言する。実装は一次情報で仕様を確かめてから行う。

## 4. 評価

- 比較は同じパラメータ数、同じデータ、同じ学習量で行う（[TAH の評価方針](tah-adaptive-hybrid.md) に従う）。
- 資源の評価: 最大 VRAM・RAM、1 ステップの時間、応答の遅さ（トークン毎秒）、退避の回数。
- 判定は、反証の基準を先に決めてから測る。

## 5. 未決定の判断（作者が決めた値）

- 退避の単位は層。ワンステップの途中では退避しない。
- 組み立ての検査に通らない場合は拒否する（自動で縮めない）。
- 未検証の手法は既定の組み合わせに入れない。

## 6. 段階計画

| 段階 | 内容 | 完了の条件 |
| --- | --- | --- |
| 1 | 組み立ての検査、資源計画の純粋な関数 | 試験が通る。拒否の理由が返る |
| 2 | 退避の順番と実行枠の純粋な関数 | 予算ごとの配置が決まる。時間帯の枠が守られる |
| 3 | 実モデルへの接続（層の読み書き、チェックポイント） | 再開後の結果が一致する |
| 4 | 純正 Runtime の生成経路 | 生成と評価が動く |
| 5 | 未検証の手法の一次情報の確認、登録 | 仕様を確かめてから登録する |

## 7. 段階 2 と 3 の残り（第二単位）

段階 1 と 2 の純粋な関数（組み立て・配置・退避の順・実行枠）に続き、次を純粋な関数として作る。実モデルへの接続は、これらの関数の出力を使う。

- **計画の組み立て**: 資源の階層・組み立て・配置を一つの計画にまとめる（build_plan）。予算を超える計画は拒否する。
- **退避と先読み**: 層の使用順から、読込と退避の予定を作る（offload_schedule、prefetch_plan）。
- **実行枠の計画**: 一日の時間帯の枠から、使える時間と一回の実行の歩数を決める（run_window_plan、window_budget、step_schedule）。
- **チェックポイント**: 保存する数と容量の上限で、どれを残すか決める（checkpoint_keep）。容量を見積もる（checkpoint_size）。
- **再開の検査**: 組み立ての署名で、再開できるかを確かめる（signature、resume_check。層の並びは順序を保つ。層の順は構造に効くため）。
- **資源の余裕**: 余裕（既定 0.85）を残して収まるかを判定する（mem_fit）。CPU の使用、GPU の譲り（gpu_yield、cpu_pin）。
- **評価**: 平均と標準偏差、結果の表、基準との判定（stats、eval_gate、report_table）。
- **設定と説明**: 設定の検査と既定値（config_io）、モデルカードの材料（model_card）、ログで秘密を隠す（secret_mask）、CLI の引数（cli_args）、問題の説明文（error_text）。

## 8. 段階 3 の補助関数（U7301〜U7336）

> 目的: 手法オーケストレーションの入口（コマンド）と表示の部品を、純粋関数として揃える。外部接続・ファイル書き込み・GUI は含まない。

- 入口の名前と表示: `neo_cmd_dispatch`・`neo_cmd_text`・`neo_cmd_methods`・`neo_cmd_check`・`neo_cmd_plan`・`neo_cmd_eval`。
- 表示の部品: `neo_mem_text`・`neo_tier_text`・`neo_tier_help`・`neo_mode_text`・`neo_gpu_text`・`neo_cpu_text`・`neo_ratio_text`・`neo_minutes_text`・`neo_seconds_text`・`neo_flag_text`・`neo_unit_text`・`neo_resume_text`・`neo_prefetch_text`・`neo_machine_text`・`neo_exit_code`・`neo_config_text`・`neo_eval_order`。
- 値の検査と記録: `neo_checkpoint_name`・`neo_plan_hash`・`neo_run_log`・`neo_window_next`・`neo_step_budget_text`・`neo_offload_check`・`neo_series_check`・`neo_method_reason`・`neo_signature_parse`・`neo_plan_summary`・`neo_error_codes`・`neo_registry_check`。

各関数の仕様と「判断」の行は、それぞれのモジュール冒頭にあります。未確定の判断（例: `neo_seconds_text` の 3600 秒を「1時間0秒」とする）は、要望が出た時点で見直します。

## 9. 段階 3 の補助関数 第三陣（U7701〜U7710、U7811〜U7830）

> 目的: 第二陣の後に残った、利用者が学習と推論の設定で必要とする判定・表示の純粋関数を追加する。画面や学習ループへの配線は別単位で行う。外部接続・ファイル書き込み・実機の読取りは行わない。

- U7701〜U7710: 所要時間・速度比・GPU/CPU 名・RAM の収まり・退避の予算・アイドル率・再試行回数・タイムアウト・拡張子の判定と表示。
- U7811〜U7830: 空き容量・パラメータ数・量子化ビット・サンプル数・バッチ幅・系列長・温度・top-p・top-k・最大トークン・繰り返し罰則・乱数の種・パス安全性・名前の長さ・ラベル・割合・所要時間・日付・時刻・バイト表記・件数表記・列挙・警告・エラー見出し・ヘルプ行・状態バッジ・色・言語・テーマの検査と表示。

各関数は、引数の型が違う時は TypeError、値が範囲外の時は ValueError を返す。bool は数値として扱わない。

## 10. 段階 3 の補助関数 第四陣（U7901〜U7950）

> 目的: 利用者が学習・保存・推論・書き出しの設定を入力するときに必要な検査、表示、変換の純粋関数を 40 件追加する。画面や学習ループへの配線は別単位で行う。外部接続・ファイル書き込み・時刻取得・乱数は使わない。

- U7901〜U7910: 曜日・時刻の表示、時間帯の検査、冷却時間、保持数と保持容量、保存間隔の検査。
- U7911〜U7920: 検証割合、ウォームアップ割合、勾配クリップ、重み減衰、ドロップアウト、ラベル平滑化、エポック数、学習率の検査。
- U7921〜U7930: 色・言語・テーマの検査、状態バッジ、エラー見出し、警告の連結、UTC タイムスタンプ、汎用の範囲検査。
- U7931〜U7940: モデルカードの行、Markdown 表、CSV のセル、JSON キーの検査、スラッグ、セマンティックバージョンの検査、URL パスの検査、MIME 種別、拡張子を除いた名前、表示幅。
- U7941〜U7950: 量子化名の検査、モデルの大きさの区分、トークン毎秒の表示、VRAM の目安、GPU 番号・スレッド数の検査、JSONL 行の検査、学習と検証の比、書き出し形式、ライセンス ID の検査。

各関数は、引数の型が違う時は TypeError を返す。bool は数値として扱わない。範囲外の検査は `{"ok", "problems"}` の形で返す。

## 11. 段階 3 の補助関数 第五陣（U8001〜U8050）

> 目的: 学習の進み具合の表示、資源の状態の判定、保存物の検査、チャット画面の文言など、利用者が日々見る画面に必要な純粋関数を 50 件追加する。画面や学習ループへの配線は別単位で行う。外部接続・ファイル書き込み・時刻取得・乱数は使わない。

- U8001〜U8010: 行・文字の検査（行数、空行、空白の整理、改行の統一、文字コード名、文の数、ASCII の割合、重複数、最小長・最大長）。
- U8011〜U8020: 学習の表示（損失、パープレキシティ、正解率、最良のステップ、傾向の語、増減の符号、移動平均、改善の判定、停滞の判定）。
- U8021〜U8030: 資源の判定（CPU・GPU の使用率、スワップ、ディスク速度、電力上限、温度の段階、スロットルの表示、使用率のバー、メモリの圧迫の段階）。
- U8031〜U8040: 保存物の検査（容量の表示、シャード名、シャード数、SHA-256 の形式、マニフェストの欠落キー、版の表記、ファイル数、パスの結合、ZIP 名、ハッシュの一致）。
- U8041〜U8050: チャット画面の文言（役割、トークン数の表示、空の入力、停止理由、タイトルの省略、相対時刻、画像の拡張子、画像サイズ、キャプションの整形、制御文字の除去）。

各関数は、引数の型が違う時は TypeError。bool は数値として扱わない。範囲外は仕様に従い、ValueError または `{"ok", "problems"}` で返す。

## 12. 段階 3 の補助関数 第六陣（U8101〜U8130）

> 目的: 学習の進み具合・チャットの表示・保存物の検査に使う純粋関数を追加する。画面・学習ループへの組み込みは別単位で行う。
> 対象: 学習の表示（損失の差・傾き）、保存物の名前と検査、チャットの表示、入力の検査。

- 学習の表示: 損失の差、傾きの語、移動平均の表示。
- 保存物: 保存名、分割数、サイズの表示、版の文字列の検査。
- チャット: 発話の表示、停止理由の表示、画像の拡張子と大きさの検査。
- 入力: 改行と空白、文字種の検査、長さの検査。

## 13. 段階 3 の補助関数 第七陣（U8201〜U8260）
> 目的: 学習の進み具合・モデルカード・データ・CLI の表示と検査に使う純粋関数を追加する。画面・学習ループへの組み込みは別単位で行う。
> 共通: 型違い（bool を含む）は TypeError。範囲外は仕様どおり ValueError または {ok, problems}。本体は先頭に「# 判断:」行、公開関数の直前に JSON 風コメント。

| ID | モジュール | 仕様 |
| --- | --- | --- |
| U8201 | `neo_grad_norm_text` | 勾配ノルム（float, 0 以上）を「勾配 0.123」（小数第3位）にする。負は ValueError |
| U8202 | `neo_grad_clip_status_check` | 勾配ノルムと上限（ともに float, 上限は正）を受け、ノルムが上限を超えたら {ok:false, problems:["クリップ発動"]}、以下なら {ok:true, problems:[]} |
| U8203 | `neo_warmup_step_text` | 残りのウォームアップ（int, 0 以上）を「残り 120 ステップ」にする。0 は「ウォームアップ完了」 |
| U8204 | `neo_epoch_progress_text` | 現在のエポックと総数（int, 総数 1 以上, 現在 0 以上かつ総数以下）を「3/10 エポック」にする。範囲外は ValueError |
| U8205 | `neo_batch_progress_text` | 現在のバッチと総数（int, 総数 1 以上, 現在 0 以上かつ総数以下）を「120/500 バッチ」にする。範囲外は ValueError |
| U8206 | `neo_sample_rate_text` | 毎秒のサンプル数（float, 0 以上）を「12.5 サンプル/秒」（小数第1位）にする。負は ValueError |
| U8207 | `neo_loss_history_trim` | 損失のリスト（float の list）と保持件数（int, 1 以上）を受け、末尾の保持件数だけを返す新しい list を返す。型違いは TypeError |
| U8208 | `neo_best_ckpt_label` | チェックポイントが最良なら「最良」、そうでなければ「-」を返す。bool は TypeError |
| U8209 | `neo_resume_step_check` | 再開ステップ（int）と総ステップ（int, 1 以上）を受け、0 以上 総ステップ以下なら {ok:true, problems:[]}、外れていれば {ok:false, problems:["再開位置が範囲外"]} |
| U8210 | `neo_seed_text` | 乱数シード（int, 0 以上 2^32-1 以下）を「seed 42」にする。範囲外は ValueError |
| U8211 | `neo_dataset_split_sum_check` | 分割比（float のリスト, 要素 2 件以上, 各 0 以上）の合計が 1.0 から 1e-6 以内なら {ok:true, problems:[]}、外れていれば {ok:false, problems:["分割比の合計が 1 ではない"]} |
| U8212 | `neo_dataset_count_text` | データ件数（int, 0 以上）を「1,234 件」の 3 桁区切りにする。負は ValueError |
| U8213 | `neo_token_count_text` | トークン数（int, 0 以上）を「12,345 トークン」にする。負は ValueError |
| U8214 | `neo_vocab_size_check` | 語彙サイズ（int）が 256 以上 200000 以下なら {ok:true, problems:[]}、外れていれば {ok:false, problems:["語彙サイズが範囲外"]} |
| U8215 | `neo_context_len_text` | 文脈長（int, 1 以上）を「2,048 トークン」にする。0 以下は ValueError |
| U8216 | `neo_model_family_check` | 系統名（str）が "transformer" "gru" "ngram" "hybrid" のいずれかなら {ok:true, problems:[]}、他なら {ok:false, problems:["未知の系統"]}。str 以外は TypeError |
| U8217 | `neo_precision_label` | 精度名（"fp32" "fp16" "bf16" のいずれか）を表示名「32 ビット浮動小数」「16 ビット浮動小数」「bf16」にする。未知は ValueError |
| U8218 | `neo_device_label` | 実行先（"cpu" "gpu" のいずれか）を「CPU」「GPU」にする。未知は ValueError |
| U8219 | `neo_offload_mode_check` | 退避モード（"none" "cpu" "disk" のいずれか）なら {ok:true, problems:[]}、他なら {ok:false, problems:["未知の退避モード"]}。str 以外は TypeError |
| U8220 | `neo_time_window_label` | 開始時と終了時（int, 0〜23）を「02:00〜06:00」の文字列にする。範囲外は ValueError |
| U8221 | `neo_window_open_check` | 現在時（int 0〜23）と開始・終了（int 0〜23）を受け、開始 ≦ 現在 < 終了 なら True、開始 > 終了（日をまたぐ）なら 現在 ≧ 開始 または 現在 < 終了 のとき True。戻り値は bool。範囲外は ValueError |
| U8222 | `neo_idle_wait_text` | 待機秒（int, 0 以上）を「待機 1 分 30 秒」にする。負は ValueError |
| U8223 | `neo_retention_summary_text` | 保持件数（int, 0 以上）と合計バイト（int, 0 以上）を「3 件・1.25 GB」にする（単位は 1024 進）。負は ValueError |
| U8224 | `neo_checkpoint_age_text` | 作成からの経過分（int, 0 以上）を「12 分前」「3 時間前」「2 日前」にする（60 分未満は分、24 時間未満は時間、それ以外は日）。負は ValueError |
| U8225 | `neo_card_title_text` | モデル名（str, 空でない）を「モデルカード: 名前」にする。空は ValueError |
| U8226 | `neo_license_label` | ライセンス ID（"mit" "apache-2.0" "cc-by-4.0" "proprietary" のいずれか）を表示名にする。未知は ValueError |
| U8227 | `neo_tag_list_check` | タグ（str の list）が 1 件以上 20 件以下、各要素が 1 文字以上 32 文字以下なら {ok:true, problems:[]}、外れていれば {ok:false, problems:["タグの件数か長さが範囲外"]}。型違いは TypeError |
| U8228 | `neo_dataset_name_check` | データセット名（str）が 1 文字以上 64 文字以下で、英数字と「-」「_」「.」だけなら {ok:true, problems:[]}、他なら {ok:false, problems:["名前が不正"]} |
| U8229 | `neo_prompt_template_check` | テンプレート（str）に "{input}" が 1 回以上含まれていれば {ok:true, problems:[]}、なければ {ok:false, problems:["{input} がない"]} |
| U8230 | `neo_placeholder_fill_text` | テンプレート（str）中の "{name}" を値（str）で置換した結果を返す。値が含まれないキーは残す。型違いは TypeError |
| U8231 | `neo_json_indent_check` | インデント幅（int）が 1 以上 8 以下なら {ok:true, problems:[]}、外れていれば {ok:false, problems:["インデント幅が範囲外"]} |
| U8232 | `neo_yaml_key_check` | キー名（str）が英字で始まり英数字と「_」だけなら {ok:true, problems:[]}、他なら {ok:false, problems:["キー名が不正"]} |
| U8233 | `neo_csv_header_check` | ヘッダ（str の list）に重複がなければ {ok:true, problems:[]}、重複があれば {ok:false, problems:["重複した列名"]}。空の list は ValueError |
| U8234 | `neo_tsv_row_count_text` | 行数（int, 0 以上）を「3 行」にする（0 は「空」）。負は ValueError |
| U8235 | `neo_ratio_clamp` | 値（float）を 0.0 以上 1.0 以下に丸めた float を返す。bool は TypeError |
| U8236 | `neo_percent_round_text` | 割合（float, 0 以上 1 以下）を「73%」（整数に四捨五入）にする。範囲外は ValueError |
| U8237 | `neo_duration_seconds_text` | 秒（int, 0 以上）を「1 分 30 秒」「2 時間 5 分」のように表示する（秒は 60 未満にする）。負は ValueError |
| U8238 | `neo_bytes_per_token_text` | バイト数（int）とトークン数（int）を受け、トークン 1 件当たりのバイトを小数第1位の「4.2 バイト/トークン」にする。トークン数 0 は ValueError |
| U8239 | `neo_throughput_compare_text` | 基準値と比較値（float, 基準は正）を受け、差の割合を「+12%」「-5%」（整数、0 は「±0%」）にする。基準 0 以下は ValueError |
| U8240 | `neo_eval_metric_name_check` | 評価指標名（str）が "loss" "perplexity" "accuracy" のいずれかなら {ok:true, problems:[]}、他なら {ok:false, problems:["未知の指標"]} |
| U8241 | `neo_best_metric_mode_check` | 最良の向き（"min" "max"）なら {ok:true, problems:[]}、他なら {ok:false, problems:["向きは min か max"]} |
| U8242 | `neo_threshold_check` | 閾値（float）が 0.0 以上 1.0 以下なら {ok:true, problems:[]}、外れていれば {ok:false, problems:["閾値が範囲外"]} |
| U8243 | `neo_label_count_check` | ラベル件数（int）が 2 以上なら {ok:true, problems:[]}、未満なら {ok:false, problems:["ラベルが 2 件未満"]} |
| U8244 | `neo_confusion_cell_text` | 種類（"TP" "FP" "FN" "TN"）と件数（int, 0 以上）を「TP 12」にする。未知の種類は ValueError |
| U8245 | `neo_precision_text` | 適合率（float, 0〜1）を「適合率 0.875」（小数第3位）にする。範囲外は ValueError |
| U8246 | `neo_recall_text` | 再現率（float, 0〜1）を「再現率 0.800」（小数第3位）にする。範囲外は ValueError |
| U8247 | `neo_f1_text` | F1（float, 0〜1）を「F1 0.833」（小数第3位）にする。範囲外は ValueError |
| U8248 | `neo_rounding_digits_check` | 小数桁数（int）が 0 以上 6 以下なら {ok:true, problems:[]}、外れていれば {ok:false, problems:["桁数が範囲外"]} |
| U8249 | `neo_cli_flag_name_check` | CLI のフラグ名（str）が「--」で始まり、英小文字・数字・「-」だけなら {ok:true, problems:[]}、他なら {ok:false, problems:["フラグ名が不正"]} |
| U8250 | `neo_env_var_name_check` | 環境変数名（str）が英大文字で始まり英大文字・数字・「_」だけなら {ok:true, problems:[]}、他なら {ok:false, problems:["環境変数名が不正"]} |
| U8251 | `neo_help_line_text` | フラグ名（str）と説明（str）を「--name  説明」の 1 行にする。どちらかが空なら ValueError |
| U8252 | `neo_exit_code_text` | 終了コード（int）を "0" は「正常終了」、"1" は「一般エラー」、"2" は「使い方の誤り」、それ以外は「終了コード N」にする。負は ValueError |
| U8253 | `neo_log_level_check` | ログレベル（"debug" "info" "warn" "error" のいずれか）なら {ok:true, problems:[]}、他なら {ok:false, problems:["未知のログレベル"]} |
| U8254 | `neo_log_line_text` | 時刻（str, 空でない）・レベル（str）・文（str）を「[時刻] レベル 文」の 1 行にする。空の文は ValueError |
| U8255 | `neo_port_range_check` | ポート番号（int）が 1024 以上 65535 以下なら {ok:true, problems:[]}、外れていれば {ok:false, problems:["ポートが範囲外"]} |
| U8256 | `neo_url_scheme_check` | URL の先頭（str）が "http://" か "https://" で始まれば {ok:true, problems:[]}、他なら {ok:false, problems:["http か https のみ"]} |
| U8257 | `neo_secret_mask_text` | 秘密文字列（str）を先頭 4 文字だけ残して「abcd****」にする。4 文字以下は「****」にする。空は ValueError |
| U8258 | `neo_bearer_redact_text` | 文字列中の "Bearer " の後ろの英数字・記号の連続を "***" に置換する。含まなければそのまま返す。型違いは TypeError |
| U8259 | `neo_retry_delay_text` | 再試行回数（int, 0 以上）から待ち秒を 2 の累乗（1, 2, 4, ...）で求め、「5 秒後に再試行」の文字列にする。負は ValueError |
| U8260 | `neo_eta_hours_check` | 残り時間（float, 0 以上）が 240 時間以下なら {ok:true, problems:[]}、超えれば {ok:false, problems:["残り時間が長すぎる"]}。負は ValueError |

> 第七陣の注記: U8210 は既存の `neo_seed_text.py`（`seed=N` 形式）と衝突するため `neo_seed_text_u8210.py` として作った。U8212 は既存の `neo_dataset_count_text.py`（「データ 1,234 件」形式）と衝突するため `neo_dataset_count_plain_text.py` として作った。関数名は表の仕様どおり。U8209 の bool の扱いは仕様の TypeError と判定値の整数 1/0 が矛盾するため、判定値を整数にする判断を補った。

## 14. 段階 3 の補助関数 第八陣（U8301〜U8340）
> 目的: 学習の表示・チャット・書き出し・時間帯の表示と検査に使う純粋関数を追加する。画面・学習ループへの組み込みは別単位で行う。
> 共通: 型違い（bool を含む）は TypeError。範囲外は仕様どおり ValueError または {ok, problems}。

| ID | モジュール | 仕様 |
| --- | --- | --- |
| U8301 | `neo_avg_gain_text` | 直近の損失の平均の改善量（float のリスト 2 件以上）を「平均 -0.012/ステップ」にする（小数第3位）。要素 2 件未満は ValueError、型違いは TypeError |
| U8302 | `neo_batch_time_text` | 1 バッチの秒数（float, 0 より大きい）を「0.42 秒/バッチ」（小数第2位）にする。0 以下は ValueError |
| U8303 | `neo_gpu_mem_ratio_check` | GPU メモリの使用量と総量（int, バイト）を受け、使用量が総量以下かつ総量が正なら {ok:true, problems:[]}、外れていれば {ok:false, problems:["GPU メモリの値が不正"]} |
| U8304 | `neo_cpu_threads_check` | スレッド数（int）が 1 以上 128 以下なら {ok:true, problems:[]}、外れていれば {ok:false, problems:["スレッド数が範囲外"]} |
| U8305 | `neo_io_wait_text` | I/O 待ち割合（float, 0〜1）を「I/O 待ち 12%」（整数パーセント）にする。範囲外は ValueError |
| U8306 | `neo_model_size_gb_text` | パラメータ数（int, 1 以上）と精度のビット数（int: 4, 8, 16, 32 のいずれか）を受け、約のバイト数を「約 1.5 GB」（小数第1位、1024 進）にする。未知のビット数は ValueError |
| U8307 | `neo_context_fit_check` | 文脈長（int）と学習時の最大長（int）を受け、文脈長が 1 以上かつ最大長以下なら {ok:true, problems:[]}、外れていれば {ok:false, problems:["文脈長が範囲外"]} |
| U8308 | `neo_temp_label_text` | 温度（float, 0〜2）を「温度 0.70（慎重）」など、0 は「決定的」、0 より大きく 0.7 未満は「慎重」、0.7 以上 1.2 未満は「標準」、1.2 以上は「自由」の文字列にする。範囲外は ValueError |
| U8309 | `neo_stop_seq_count_check` | 停止列の件数（int）が 0 以上 8 以下なら {ok:true, problems:[]}、外れていれば {ok:false, problems:["停止列の件数が範囲外"]} |
| U8310 | `neo_reply_speed_text` | 応答の速さ（float, トークン/秒, 0 以上）を「速い」（50 以上）、「普通」（10 以上 50 未満）、「遅い」（10 未満）の文字列にする。負は ValueError |
| U8311 | `neo_msg_count_text` | 会話の発話数（int, 0 以上）を「12 件の発話」にする。0 は「発話なし」。負は ValueError |
| U8312 | `neo_session_title_check` | 会話の題名（str）が 1 文字以上 80 文字以下なら {ok:true, problems:[]}、外れていれば {ok:false, problems:["題名の長さが範囲外"]} |
| U8313 | `neo_image_attach_limit_check` | 添付画像の枚数（int）が 0 以上 10 以下なら {ok:true, problems:[]}、外れていれば {ok:false, problems:["画像の枚数が範囲外"]} |
| U8314 | `neo_file_size_mb_text` | ファイルのバイト数（int, 0 以上）を「3.5 MB」（1024 進、小数第1位）にする。負は ValueError |
| U8315 | `neo_mime_image_check` | MIME 種別（str）が "image/png" "image/jpeg" "image/webp" のいずれかなら {ok:true, problems:[]}、他なら {ok:false, problems:["画像の種別が未対応"]} |
| U8316 | `neo_caption_length_check` | キャプション（str）が 0 文字以上 500 文字以下なら {ok:true, problems:[]}、超えれば {ok:false, problems:["キャプションが長すぎる"]} |
| U8317 | `neo_chat_model_label_text` | モデル名（str, 空でない）と系統（str）を「名前 (transformer)」の形にする。空は ValueError |
| U8318 | `neo_export_target_check` | 書き出し先（"ollama" "openai" "gguf" "strata" のいずれか）なら {ok:true, problems:[]}、他なら {ok:false, problems:["未対応の書き出し先"]} |
| U8319 | `neo_quant_bits_text` | 量子化のビット数（int: 2, 4, 8, 16 のいずれか）を「4 ビット量子化」にする。未知は ValueError |
| U8320 | `neo_license_warning_text` | ライセンス ID（str）が "proprietary" なら「配布には許諾が必要」、それ以外なら「配布条件を確認」を返す。空は ValueError |
| U8321 | `neo_dataset_source_label` | データの出どころ（"local" "upload" "hub" のいずれか）を「この端末」「アップロード」「ハブから取得」にする。未知は ValueError |
| U8322 | `neo_hub_repo_check` | リポジトリ名（str）が "<英数字>/<英数字・-・_・.>" の形なら {ok:true, problems:[]}、他なら {ok:false, problems:["リポジトリ名の形式が不正"]} |
| U8323 | `neo_token_hidden_text` | トークンの状態（bool 以外 の int ではなく、str "set" "unset" のいずれか）を「設定済み（****）」「未設定」にする。未知は ValueError |
| U8324 | `neo_download_progress_text` | 完了バイト数と総バイト数（int, 総数 1 以上, 完了は 0 以上総数以下）を「45%（1.2 GB / 2.7 GB）」の文字列にする。範囲外は ValueError |
| U8325 | `neo_resume_download_check` | 途中までの取得バイト数（int）が 0 以上 総バイト数（int, 1 以上）以下なら {ok:true, problems:[]}、外れていれば {ok:false, problems:["取得位置が範囲外"]} |
| U8326 | `neo_checksum_short_text` | チェックサム（str, 64 文字の 16 進）の先頭 8 文字を「sha256 a1b2c3d4…」にする。形式違いは ValueError |
| U8327 | `neo_shard_order_check` | 分割番号の列（int の list, 1 件以上）が 0 から連番になっていれば {ok:true, problems:[]}、外れていれば {ok:false, problems:["分割番号が連番でない"]}。型違いは TypeError |
| U8328 | `neo_layer_name_check` | 層名（str）が英小文字・数字・「.」「_」だけで、先頭が英字なら {ok:true, problems:[]}、他なら {ok:false, problems:["層名が不正"]} |
| U8329 | `neo_param_name_text` | パラメータ名（str）から最後の「.」以降を取り出し「weight」のように返す。「.」が無ければ名前全体を返す。空は ValueError |
| U8330 | `neo_epoch_eta_text` | 残りエポック（int, 0 以上）と 1 エポックの分数（float, 0 より大きい）を受け、残り時間を「約 2 時間 10 分」のように表示する。範囲外は ValueError |
| U8331 | `neo_run_status_text` | 実行状態（"queued" "running" "paused" "done" "failed" のいずれか）を「待機中」「実行中」「一時停止」「完了」「失敗」にする。未知は ValueError |
| U8332 | `neo_pause_reason_text` | 一時停止の理由（"user" "schedule" "resource" のいずれか）を「手動で停止」「時間帯の外」「資源の不足」にする。未知は ValueError |
| U8333 | `neo_resume_hint_text` | 再開可能なチェックポイントの件数（int, 0 以上）を「3 件から再開できます」、0 は「再開できる位置がありません」にする。負は ValueError |
| U8334 | `neo_schedule_slot_check` | 時間帯の開始と終了（int, 0〜23）が異なるなら {ok:true, problems:[]}、同じなら {ok:false, problems:["開始と終了が同じ"]}。範囲外は ValueError |
| U8335 | `neo_weekday_mask_text` | 曜日の集合（int のリスト, 0〜6 の要素）を「月・火・水」の文字列にする。空は「毎日なし」、重複は除く。範囲外は ValueError |
| U8336 | `neo_idle_percent_check` | 計算資源の余力を残す割合（int）が 0 以上 90 以下なら {ok:true, problems:[]}、外れていれば {ok:false, problems:["余力の割合が範囲外"]} |
| U8337 | `neo_throttle_label_text` | 絞り込みの段階（"off" "light" "strong" のいずれか）を「絞らない」「軽く絞る」「強く絞る」にする。未知は ValueError |
| U8338 | `neo_mem_release_check` | メモリを解放するかの方針（"never" "idle" "always" のいずれか）なら {ok:true, problems:[]}、他なら {ok:false, problems:["未知の解放方針"]} |
| U8339 | `neo_help_topic_check` | ヘルプの項目名（str）が 1 文字以上 40 文字以下で、改行を含まなければ {ok:true, problems:[]}、他なら {ok:false, problems:["項目名が不正"]} |
| U8340 | `neo_tooltip_length_check` | ツールチップの文（str）が 1 文字以上 120 文字以下なら {ok:true, problems:[]}、外れていれば {ok:false, problems:["ツールチップの長さが範囲外"]} |

| U8341〜U8346 | 追加分 | 上の表と同じ書き方。ID と仕様は次のとおり。 |
| --- | --- | --- |
| U8341 | `neo_note_text_check` | メモ（str）が 0 文字以上 2000 文字以下なら {ok:true, problems:[]}、超えれば {ok:false, problems:["メモが長すぎる"]} |
| U8342 | `neo_sort_key_check` | 並び順のキー（"name" "date" "size" のいずれか）なら {ok:true, problems:[]}、他なら {ok:false, problems:["未知の並び順"]} |
| U8343 | `neo_order_dir_text` | 並び順の向き（"asc" "desc"）を「昇順」「降順」にする。未知は ValueError |
| U8344 | `neo_page_count_text` | 件数（int, 0 以上）と 1 ページ件数（int, 1 以上）を受け、ページ数を「3 ページ」（件数 0 は「1 ページ」）にする。負は ValueError |
| U8345 | `neo_page_index_check` | ページ番号（int, 1 以上）が総ページ数（int, 1 以上）以下なら {ok:true, problems:[]}、外れていれば {ok:false, problems:["ページ番号が範囲外"]} |
| U8346 | `neo_empty_list_text` | 件数（int, 0 以上）が 0 なら「表示するものがありません」、1 以上なら「N 件」にする。負は ValueError |

| U8347 | `neo_done_badge_text` | 完了件数（int, 0 以上）を「完了 3 件」にする。0 は「完了なし」。負は ValueError |

## 15. 第九陣（U8401〜U8460）

> 目的: 第八陣までと同じく、利用者の作業（メモリ・保存・評価・チャット・エージェントの補助）を支える純粋な関数を 60 件追加する。画面や学習ループへの配線は別単位で行う。
> 名前の衝突: 下表で `_u8406` などの接尾辞が付いた名前は、既存モジュールと衝突したため改名した。関数名はモジュール名と同じにする。

| ID | モジュール | 仕様 |
| --- | --- | --- |
| U8401 | neo_ram_free_check | 空き RAM（float）と必要量（float）を比べる。空きが必要量以上なら ok、不足なら「メモリ不足」。型違い（bool を含む）は TypeError、負の値は ValueError |
| U8402 | neo_offload_mode_text | モード gpu/cpu/disk を「GPU」「CPU」「ディスク退避」にする。他の値は ValueError |
| U8403 | neo_cpu_share_text | CPU 使用率（int、1〜100）を「CPU 使用 NN%」にする。範囲外は ValueError |
| U8404 | neo_swap_limit_check | 退避量（float）が上限（float）以下なら ok。負の値は ValueError |
| U8405 | neo_vram_fit_check | モデル容量（float）が VRAM（float）の 0.9 倍以下なら ok、超えたら「VRAM に収まらない」。負の値は ValueError |
| U8406 | neo_idle_wait_text_u8406 | 待機秒数（int、0 以上）を「NN分NN秒」（2 桁ゼロ埋め）にする。負の値は ValueError |
| U8407 | neo_quiet_hours_check | 時刻 hour と開始・終了（いずれも int 0〜23）から、時間帯内なら True。開始が終了より後なら日をまたぐ時間帯として扱う。範囲外は ValueError |
| U8408 | neo_window_label_text | 開始・終了（int 0〜23）を「HH:00〜HH:00」にする。範囲外は ValueError |
| U8409 | neo_storage_free_check | 空き容量（float）が必要量（float）以上なら ok。負の値は ValueError |
| U8410 | neo_ckpt_total_gb_text | サイズ一覧（list[float]）の合計を小数第 1 位で「合計 X.X GB」にする。空は「合計 0.0 GB」。要素の型違いは TypeError |
| U8411 | neo_ckpt_count_check | 保存件数（int 0 以上）が上限（int 1 以上）以下なら ok |
| U8412 | neo_save_interval_text | 保存間隔（int 1 以上）を「N ステップごとに保存」にする。範囲外は ValueError |
| U8413 | neo_oldest_ckpt_pick | ステップ番号一覧（list[int]、空でない）から最小値を返す。空は ValueError |
| U8414 | neo_ckpt_prune_plan | ステップ番号一覧と残す件数 keep（int 1 以上）から、新しい順に keep 件を残し、削除対象を昇順の list で返す |
| U8415 | neo_latest_ckpt_pick | ステップ番号一覧（list[int]、空でない）から最大値を返す。空は ValueError |
| U8416 | neo_save_due_check | step（int 0 以上）が every（int 1 以上）の倍数で、かつ 0 より大きいなら True |
| U8417 | neo_ckpt_name_text | ステップ番号（int 0 以上）を「ckpt-000123」（6 桁ゼロ埋め）にする |
| U8418 | neo_ckpt_disk_check | 1 件の容量（float）×保存件数（int 1 以上）が空き容量（float）以下なら ok |
| U8419 | neo_warmup_percent_text | step（int 0 以上）と warmup（int 1 以上）から「ウォームアップ NN%」（整数切捨て、step が warmup 以上なら 100）にする |
| U8420 | neo_linear_decay_value | base（float 0 より大きい）、step（int 0 以上）、total（int 1 以上）から base×(1−min(step,total)/total) を小数 6 桁で返す |
| U8421 | neo_early_stop_check | 損失一覧（list[float]）と patience（int 1 以上）から、直近 patience 件の最小値が、それより前の最小値以上なら True（改善なし）。前の件数が無ければ False |
| U8422 | neo_batch_mem_check | バッチ数（int 1 以上）×1 件あたり容量（float 0 以上）が空き（float 0 以上）以下なら ok |
| U8423 | neo_effective_batch_text | マイクロバッチ（int 1 以上）と累積数（int 1 以上）から「実効バッチ N」（積）にする |
| U8424 | neo_eta_text_u8424 | 1 ステップの秒数（float 0 より大きい）と残りステップ数（int 0 以上）から「約 H時間 M分」（分は切捨て、1 分未満は「約 1分未満」）にする |
| U8425 | neo_split_ratio_check | 学習・検証・評価の割合（float 0 以上）の合計が 1.0 ±1e-6 なら ok |
| U8426 | neo_val_count_text | 件数（int 0 以上）と割合（float 0〜1）から floor(件数×割合) を「検証 N 件」にする |
| U8427 | neo_metric_label_text | 指標 loss/ppl/acc を「損失」「困惑度」「正答率」にする。他の値は ValueError |
| U8428 | neo_perplexity_text_u8428 | 損失（float 0 以上）から exp(損失) を小数 2 桁で「PPL 12.34」にする。負は ValueError |
| U8429 | neo_accuracy_percent_text_u8429 | 正解数（int 0 以上）と総数（int 1 以上）から「正答率 NN.N%」にする。正解数が総数を超えたら ValueError |
| U8430 | neo_eval_pass_check | スコア（float）が閾値（float）以上なら ok |
| U8431 | neo_prompt_set_size_check | 件数（int 0 以上）が最小件数（int 1 以上）以上なら ok |
| U8432 | neo_repeat_ratio_text | トークン一覧（list[str]、空でない）の重複割合（(総数−種類数)/総数）を整数切捨てで「重複 NN%」にする。空は ValueError |
| U8433 | neo_length_bucket_text | 長さ（int 0 以上）を 50 未満「短い」、200 未満「中くらい」、それ以上「長い」にする |
| U8434 | neo_seed_range_check | 乱数の種（int）が 0 以上 4294967295 以下なら ok |
| U8435 | neo_export_format_text | 形式 gguf/safetensors/ollama を「GGUF」「SafeTensors」「Ollama 登録」にする。他は ValueError |
| U8436 | neo_quant_bits_check_u8436 | 量子化ビット数（int）が 4・8・16 のいずれかなら ok |
| U8437 | neo_model_card_title_text | モデル名（str）の前後空白を除き「モデルカード: 名前」にする。空は ValueError |
| U8438 | neo_license_check | ライセンス名が MIT・Apache-2.0・CC-BY-4.0・独自のいずれかなら ok。他は「未対応のライセンス」 |
| U8439 | neo_dataset_lines_text | 行数（int 0 以上）を 3 桁区切りの「N 行」にする |
| U8440 | neo_dedupe_percent_text | 総数（int 1 以上）と一意数（int 0 以上、総数以下）から、除去割合を整数切捨てで「重複除去 NN%」にする |
| U8441 | neo_token_mask_text | トークン（str、空でない）の末尾 4 文字だけを残し、他は「*」にする。4 文字以下は全部「*」 |
| U8442 | neo_hub_repo_id_check | リポジトリ名が「owner/name」の形（英数と -_. のみ、スラッシュ 1 つ）なら ok |
| U8443 | neo_chat_role_text | 役割 user/assistant/system を「あなた」「アシスタント」「システム」にする。他は ValueError |
| U8444 | neo_tokens_per_sec_text_u8444 | トークン数（int 0 以上）と秒数（float 0 より大きい）から「NN.N トークン/秒」にする |
| U8445 | neo_context_used_percent | 使用量（int 0 以上）と最大（int 1 以上）から、100×使用量/最大 を整数切捨て、100 を超えたら 100 で「文脈 NN%」にする |
| U8446 | neo_temperature_check_u8446 | 温度（float）が 0.0 以上 2.0 以下なら ok |
| U8447 | neo_top_p_check_u8447 | top_p（float）が 0 より大きく 1 以下なら ok |
| U8448 | neo_image_size_text | 幅・高さ（int 1 以上）を「W×H」にする |
| U8449 | neo_truncate_label_text | 文字列（str）が上限（int 1 以上）を超えたら先頭の上限文字に「…」を付け、以下ならそのまま返す |
| U8450 | neo_line_count_text_u8450 | 文字列の行数（空は 0、改行数+1）を「N 行」にする |
| U8451 | neo_tool_name_check | ツール名（str）が ^[a-z][a-z0-9_]{0,31}$ に合えば ok |
| U8452 | neo_retry_delay_text_u8452 | 試行回数（int 0 以上）から min(2^試行回数, 60) 秒を「N 秒後に再試行」にする |
| U8453 | neo_timeout_range_check | 秒数（float）が 0 より大きく 3600 以下なら ok |
| U8454 | neo_exit_code_text_u8454 | 終了コード（int）が 0 なら「成功」、他は「失敗（終了コード N）」にする |
| U8455 | neo_cmd_safety_check | 文字列（str）に ; && | ` のいずれかが含まれれば「危険な記号」を problems に入れる |
| U8456 | neo_relpath_check | 相対パス（str）が / で始まらず、.. を含まないなら ok |
| U8457 | neo_env_name_check | 環境変数名（str）が ^[A-Z][A-Z0-9_]*$ に合えば ok |
| U8458 | neo_log_level_text | ログ段階 debug/info/warn/error を「デバッグ」「情報」「警告」「エラー」にする。他は ValueError |
| U8459 | neo_queue_position_text | 順番 pos（int 1 以上）と総数 total（int 1 以上、pos 以上）から「total 件中 pos 番目」にする |
| U8460 | neo_percent_bar_text | 割合（int 0〜100）と幅（int 1〜50）から、「#」を割合×幅/100 の整数切捨て個、残りを「-」にした文字列を返す |

## 16. 第十陣（U8501〜U8560）

> 目的: 第九陣までと同じく、利用者の作業（資源の監視・学習の進み具合・文章の数え方・チャットと画像・エージェントの補助）を支える純粋な関数を 60 件追加する。配線は別単位で行う。
> 名前の衝突: 下表で `_u85xx` などの接尾辞が付いた名前は、既存モジュールと衝突したため改名した。関数名はモジュール名と同じにする。

| ID | モジュール | 仕様 |
| --- | --- | --- |
| U8501 | neo_disk_speed_text | 読み書き速度（float 0 より大きい、MB/秒）を「NN.N MB/秒」にする。範囲外は ValueError |
| U8502 | neo_gpu_util_check | GPU 使用率（int 0〜100）が 90 以上なら problems に「GPU が混雑」。型違いは TypeError |
| U8503 | neo_temp_limit_check | 温度（float）が上限（float）を超えたら problems に「過熱」。超えなければ ok |
| U8504 | neo_power_mode_text | 電力モード eco/balanced/max を「省電力」「標準」「最大」にする。他は ValueError |
| U8505 | neo_run_state_label | 状態 running/paused/stopped を「実行中」「一時停止」「停止」にする。他は ValueError |
| U8506 | neo_ckpt_gap_text | 前回の保存ステップ（int 0 以上）と現在のステップ（int 0 以上）の差を「N ステップ前に保存」にする。現在が前回より小さければ ValueError |
| U8507 | neo_remaining_hms_text | 残り秒数（int 0 以上）を「残り H:MM:SS」にする |
| U8508 | neo_bytes_mb_text | バイト数（int 0 以上）を 1024×1024 で割り、小数 1 桁で「N.N MB」にする |
| U8509 | neo_train_count_text | 総件数（int 0 以上）と学習割合（float 0〜1）から floor(総件数×割合) を「学習 N 件」にする |
| U8510 | neo_overfit_gap_check | 学習損失と検証損失（float）の差（検証−学習）が 0.5 以上なら problems に「過学習の疑い」。型違いは TypeError |
| U8511 | neo_lr_fixed_text | 学習率（float 0 より大きい）を小数 6 桁で「学習率 0.000100」にする |
| U8512 | neo_batch_fit_pick | メモリ量 GB（float 0 より大きい）と 1 件あたり GB（float 0 より大きい）から、入る件数 floor(メモリ÷件あたり) を返す。結果が 1 未満なら ValueError |
| U8513 | neo_seed_label_text | 乱数の種（int）を「種 N」にする |
| U8514 | neo_eval_every_text_u8514 | 評価間隔（int 1 以上）を「N ステップごとに評価」にする。範囲外は ValueError |
| U8515 | neo_cosine_lr_value | 基準学習率 base（float 0 より大きい）、step（int 0 以上）、total（int 1 以上）から 0.5×base×(1+cos(π×min(step,total)/total)) を小数 6 桁で返す |
| U8516 | neo_grad_norm_check | 勾配ノルム（float 0 以上）が上限（float 0 より大きい）以下なら ok。超えたら problems に「勾配が大きすぎる」 |
| U8517 | neo_loss_spike_check | 前回の損失と今回の損失（float 0 以上）で、今回が前回の 2 倍を超えたら problems に「損失が急上昇」 |
| U8518 | neo_metric_row_text | 指標名（str、空でない）と値（float）から「| 名前 | 値 |」の Markdown 表の 1 行を作る。値は小数 4 桁 |
| U8519 | neo_sample_min_check | 件数（int 0 以上）が最小（int 1 以上）以上なら ok |
| U8520 | neo_bench_score_text | ベンチマーク点（float 0 以上 1 以下）を「スコア 0.123」（小数 3 桁）にする。範囲外は ValueError |
| U8521 | neo_eval_set_name_check | 評価セット名（str）が ^[a-z0-9_-]{1,40}$ に合えば ok |
| U8522 | neo_char_count_text | 文字列（str）の文字数を「N 文字」にする |
| U8523 | neo_word_count_text | 文字列（str）を空白で区切った語数を「N 語」にする |
| U8524 | neo_sentence_count_text_u8524 | 文字列（str）の句点（。.!?！？）の数を「N 文」にする |
| U8525 | neo_lang_code_check | 言語コード ja/en/zh/ko/other のいずれかなら ok。他は problems に「未対応の言語」 |
| U8526 | neo_script_mix_text | 文字列に含まれる文字種（ひらがな・カタカナ・漢字・英数）の名前を「、」で連ねる。1 つも無ければ「なし」 |
| U8527 | neo_code_fence_count_text | 文字列中の「```」の数を対で数え「コードブロック N 個」にする。奇数なら ValueError |
| U8528 | neo_heading_count_text | 行頭が # で始まる行の数を「見出し N 個」にする |
| U8529 | neo_json_key_check_u8529 | JSON のキー名（str）が ^[A-Za-z_][A-Za-z0-9_]*$ に合えば ok |
| U8530 | neo_export_gb_text | バイト数（int 0 以上）を 1024×1024×1024 で割り、小数 1 桁で「N.N GB」にする |
| U8531 | neo_ollama_name_check | Ollama のモデル名（str）が ^[a-z0-9][a-z0-9._-]{0,63}$ に合えば ok |
| U8532 | neo_gguf_quant_label | 量子化名 Q4_K_M・Q5_K_M・Q8_0・F16 を、短い説明（「小型・軽量」「バランス」「高精度」「非量子化」など）にする。他は ValueError |
| U8533 | neo_safetensors_ext_check | ファイル名（str）が .safetensors で終わるなら ok |
| U8534 | neo_model_id_text | 所有者名と名前（いずれも str）を「owner/name」にする。英数と -_. 以外、空、スラッシュを含む場合は ValueError |
| U8535 | neo_card_section_text | 章のタイトル一覧（list[str]、空でない）の件数を「章 N」にする。空は ValueError |
| U8536 | neo_license_label_text | ライセンス名 MIT・Apache-2.0・CC-BY-4.0・独自 を「MIT ライセンス」「Apache 2.0 ライセンス」「CC BY 4.0」「独自ライセンス」にする。他は ValueError |
| U8537 | neo_chat_trim_count | 履歴件数（int 0 以上）と保持上限（int 1 以上）から、削除すべき件数 max(0, 件数−上限) を返す |
| U8538 | neo_bubble_side_text | 役割 user・assistant・system を「右」「左」「中央」にする。他は ValueError |
| U8539 | neo_image_count_text | 添付枚数（int 0 以上）を「画像 N 枚」にする |
| U8540 | neo_image_ext_check_u8540 | 画像の拡張子 png・jpg・jpeg・webp のいずれかなら ok。他は problems に「未対応の画像形式」 |
| U8541 | neo_stream_chunk_size_text | 受信した文字列（str）の文字数を「N 文字受信」にする |
| U8542 | neo_stop_reason_text_u8542 | 停止理由 end・length・stop・error を「完了」「上限到達」「停止指示」「エラー」にする。他は ValueError |
| U8543 | neo_cli_flag_check | CLI の引数名（str）が ^--[a-z][a-z0-9-]*$ に合えば ok |
| U8544 | neo_exit_hint_text | 終了コード（int）を 0 なら「正常終了」、2 なら「使い方の誤り」、他は「異常終了 N」にする |
| U8545 | neo_agent_step_check | エージェントの実行回数（int 0 以上）が上限（int 1 以上）未満なら ok。以上なら problems に「上限到達」 |
| U8546 | neo_tool_call_text | ツール呼び出し回数（int 0 以上）を「ツール呼び出し N 回」にする |
| U8547 | neo_memory_slot_check | 記憶枠の名前（str）が ^[a-z0-9_]{1,32}$ に合えば ok |
| U8548 | neo_priority_label_text | 優先度 high・normal・low を「優先」「通常」「低」にする。他は ValueError |
| U8549 | neo_queue_wait_text | 待ち秒数（int 0 以上）を、60 秒未満は「待ち N秒」、それ以上は「待ち N分」（切捨て）にする |
| U8550 | neo_clock_slot_check | 時（int 0〜23）と分（int 0〜59）が範囲内なら「HH:MM」にする。範囲外は ValueError |
| U8551 | neo_weekday_label_text | 曜日番号（int 0〜6、0 が月曜）を「月」〜「日」にする。範囲外は ValueError |
| U8552 | neo_cron_field_check | cron の式（str）が空白区切りで 5 項目なら ok |
| U8553 | neo_backup_name_text | 保存ステップ（int 0 以上）と日時の文字列（数字 14 桁）から「backup-ステップ-日時」を作る。日時が 14 桁の数字でなければ ValueError |
| U8554 | neo_ckpt_file_check | ファイル名（str）が .ckpt で終わるなら ok |
| U8555 | neo_storage_used_text | 使用量と総量（float、総量は 0 より大きい）から使用率を整数切捨てで「使用 NN%」にする。100 を超えたら 100 |
| U8556 | neo_profile_name_text | プロフィール名（str）が 1〜32 文字で、スラッシュを含まなければ ok |
| U8557 | neo_profile_limit_check | プロフィール件数（int 0 以上）が上限（int 1 以上）未満なら ok。以上なら problems に「上限に達した」 |
| U8558 | neo_theme_label_text | テーマ light・dark・system を「明るい」「暗い」「システム設定」にする。他は ValueError |
| U8559 | neo_font_size_check | 文字サイズ（int）が 10 以上 32 以下なら ok |
| U8560 | neo_locale_label_text | 言語地域 ja-JP・en-US を「日本語」「英語（米国）」にする。他は ValueError |

## 17. 第十一陣（U8601〜U8660）

> 目的: 資源の見積もり、学習の進み具合、データの整理、LoRA、チャットとエージェント、GUI の文言を支える純粋な関数を 60 件追加する。配線は別単位で行う。
> 名前の衝突: 下表で `_u86xx` などの接尾辞が付いた名前は、既存モジュールと衝突したため改名した。関数名はモジュール名と同じにする。

| ID | モジュール | 仕様 |
| --- | --- | --- |
| U8601 | neo_vram_free_text | 空き VRAM（float 0 以上、GB）を「空き VRAM N.N GB」（小数 1 桁）にする。負は ValueError |
| U8602 | neo_ram_free_text | 空き RAM（float 0 以上、GB）を「空き RAM N.N GB」（小数 1 桁）にする。負は ValueError |
| U8603 | neo_disk_free_text_u8603 | 空き容量（float 0 以上、GB）を「空き容量 N.N GB」（小数 1 桁）にする。負は ValueError |
| U8604 | neo_budget_check | 使用量（int 0 以上）が予算（int 1 以上）以下なら ok。超えたら problems に「予算を超えた」 |
| U8605 | neo_model_fit_label | モデル容量（float 0 以上、GB）と RAM（float 0 より大きい、GB）から、0.5 倍以下なら「快適」、0.9 倍以下なら「ぎりぎり」、超えたら「不足」を返す |
| U8606 | neo_min_ram_gb_text | パラメータ数（int 1 以上、百万単位）とビット数（4・8・16 のいずれか）から、必要 RAM の目安（params×bits÷8÷1000、GB）を「必要 RAM 約 N.N GB」（小数 1 桁）にする |
| U8607 | neo_precision_label_text | 精度 fp32・fp16・bf16・int8 を「32 ビット」「16 ビット」「16 ビット（bf16）」「8 ビット」にする。他は ValueError |
| U8608 | neo_grad_ckpt_text | 勾配チェックポイントの有無（bool）を「勾配チェックポイント 有効」「勾配チェックポイント 無効」にする。bool 以外は TypeError |
| U8609 | neo_cpu_threads_text | CPU スレッド数（int 1〜256）を「CPU スレッド N」にする。範囲外は ValueError |
| U8610 | neo_nice_level_check | 優先度（int）が -20〜19 の範囲なら ok。範囲外は problems に「優先度の範囲外」 |
| U8611 | neo_busy_pause_check | CPU 使用率（int 0〜100）が上限（int 0〜100）を超えたら problems に「混雑中のため一時停止」。型違いは TypeError |
| U8612 | neo_idle_minutes_text | 空き時間（int 0 以上、分）を「N 分間の空き」にする |
| U8613 | neo_hours_left_text | 残り時間（float 0 以上、時間）を小数 1 桁で「あと N.N 時間」にする。負は ValueError |
| U8614 | neo_epoch_progress_text_u8614 | 完了エポック（int 0 以上）と総数（int 1 以上）から「エポック 3/10（30%）」（割合は整数切捨て）にする。完了が総数を超えたら ValueError |
| U8615 | neo_loss_trend_label | 損失の一覧（list[float]、2 件以上）の最初と最後を比べ、下がっていれば「改善中」、差が 1e-6 未満なら「横ばい」、上がっていれば「悪化中」を返す |
| U8616 | neo_best_loss_text | 損失の一覧（list[float]、空でない）の最小値とその位置（0 始まり）から「最良 0.1234（ステップ N）」（N は位置+1、値は小数 4 桁）にする |
| U8617 | neo_split_balance_check | クラス別件数（list[int]、各 1 以上）の最大と最小の比が 3 以下なら ok。超えたら problems に「偏りが大きい」 |
| U8618 | neo_min_sample_text | 件数（int 1 以上）を「最低 N 件」にする |
| U8619 | neo_label_count_text | クラス別件数（list[int]、空でない）から「最多 N 件 / 最少 M 件」にする |
| U8620 | neo_dup_line_count_text | 総行数（int 0 以上）と一意行数（int 0 以上、総行数以下）から「重複 N 行」（差）にする。一意が総行数を超えたら ValueError |
| U8621 | neo_kept_ratio_text | 残した件数（int 0 以上）と総数（int 1 以上）から「残存 NN%」（整数切捨て）にする。残した件数が総数を超えたら ValueError |
| U8622 | neo_chunk_size_label | 1 件の文字数（int 1 以上）を「1 件あたり N 文字」にする |
| U8623 | neo_overlap_check | チャンク長（int 1 以上）と重なり（int 0 以上）について、重なりがチャンク長未満なら ok。以上なら problems に「重なりが大きすぎる」 |
| U8624 | neo_chunk_count_text | 文章の長さ（int 0 以上）、チャンク長（int 1 以上）、重なり（int 0 以上、チャンク長未満）から、チャンク数（長さ 0 なら 0、それ以外は切り上げた値で 1 以上）を「N 片」にする |
| U8625 | neo_text_ext_check | 拡張子 txt・md・csv・jsonl・json のいずれかなら ok。他は problems に「未対応の形式」 |
| U8626 | neo_encoding_label_text | 文字コード utf-8・shift_jis・euc-jp を「UTF-8」「Shift_JIS」「EUC-JP」にする。他は ValueError |
| U8627 | neo_newline_label_text | 改行方式 lf・crlf を「LF」「CRLF」にする。他は ValueError |
| U8628 | neo_zip_entry_check | アーカイブ内の名前（str）が「..」を含まず、「/」で始まらなければ ok |
| U8629 | neo_upload_limit_check | ファイルのバイト数（int 0 以上）が上限（MB、int 1 以上）以下なら ok。超えたら problems に「サイズ上限を超えた」 |
| U8630 | neo_import_count_text | 取り込み件数（int 0 以上）を「取り込み N 件」にする |
| U8631 | neo_export_done_text | ファイル名（str、空でなく、スラッシュを含まない）から「書き出し完了: 名前」にする。条件に合わなければ ValueError |
| U8632 | neo_hf_token_shape_check | トークン文字列（str）が「hf_」で始まり、長さが 10 以上なら True。値は保存も表示もしない |
| U8633 | neo_hf_file_name_check | 取得ファイル名（str）が ^[A-Za-z0-9._-]+$ に合い、「..」を含まなければ ok |
| U8634 | neo_download_pct_text | 取得済みバイト（int 0 以上）と総バイト（int 1 以上）から「NN%」（整数切捨て、100 を超えたら 100）にする |
| U8635 | neo_resume_offset_check | 再開位置（int 0 以上）がファイルサイズ（int 0 以上）以下なら ok。超えたら problems に「再開位置が範囲外」 |
| U8636 | neo_retry_budget_check | 試行回数（int 0 以上）が上限（int 1 以上）未満なら ok。以上なら problems に「再試行の上限に達した」 |
| U8637 | neo_license_accept_check | 利用条件への同意（bool）が True なら ok、False なら problems に「利用条件への同意が必要」。bool 以外は TypeError |
| U8638 | neo_base_model_label | ベースモデル名（str、空でない、前後の空白を除く）を「ベースモデル: 名前」にする。空は ValueError |
| U8639 | neo_lora_rank_check | LoRA のランク（int 1〜256）なら ok。範囲外は problems に「ランクの範囲外」 |
| U8640 | neo_lora_scale_text | alpha（int 1 以上）とランク（int 1 以上）から alpha÷ランクを小数 2 桁で「スケール N.N」にする |
| U8641 | neo_lora_target_label | 対象 attn・mlp・all を「注意機構」「全結合層」「すべて」にする。他は ValueError |
| U8642 | neo_adapter_size_text | ランク・隠れ層サイズ・層数（いずれも int 1 以上）から、fp16 の目安サイズ（2×ランク×隠れ層×層数×2×2 バイト、MB）を「約 N.N MB」（小数 1 桁）にする |
| U8643 | neo_merge_base_check | アダプタが作られた元の基底のハッシュ（str）と、現在の基底のハッシュ（str）が一致すれば ok。不一致は problems に「基底が違う」 |
| U8644 | neo_chat_template_label | テンプレート chatml・llama・plain を「ChatML」「Llama 形式」「そのまま」にする。他は ValueError |
| U8645 | neo_system_prompt_len_check | システムプロンプト（str）の文字数が上限（int 1 以上）以下なら ok。超えたら problems に「長すぎる」 |
| U8646 | neo_few_shot_count_text | 例示の件数（int 0 以上）を「例示 N 件」にする |
| U8647 | neo_agent_role_name_check | 役割名（str）が ^[A-Za-z][A-Za-z0-9_-]{0,31}$ に合えば ok |
| U8648 | neo_tool_timeout_label | タイムアウト秒数（int 1 以上）を「タイムアウト N 秒」にする |
| U8649 | neo_agent_memory_check | 保存件数（int 0 以上）が上限（int 1 以上）以下なら ok。超えたら problems に「記憶の上限を超えた」 |
| U8650 | neo_step_result_text | 手順数（int 0 以上）と成否（bool）から、成功なら「N 手順、成功」、失敗なら「N 手順、失敗」にする。bool 以外は TypeError |
| U8651 | neo_action_confirm_check | 操作 read・write・delete・network について、read と write は ok、delete と network は problems に「確認が必要」。他は ValueError |
| U8652 | neo_export_name_check | 書き出し名（str）が ^[a-z0-9_-]{1,64}$ に合えば ok |
| U8653 | neo_button_label_text | 操作 save・cancel・run・stop を「保存」「取消」「実行」「停止」にする。他は ValueError |
| U8654 | neo_error_label_text | エラー種別 not_found・permission・network・memory を「見つからない」「権限がない」「通信できない」「メモリ不足」にする。他は ValueError |
| U8655 | neo_empty_message_text | 種類 models・datasets・chats を「モデルがありません」「データセットがありません」「チャットがありません」にする。他は ValueError |
| U8656 | neo_tooltip_len_check | ツールチップ文（str）の文字数が上限（int 1 以上）以下なら ok |
| U8657 | neo_progress_fill_count | 割合（int 0〜100）と幅（int 1〜80）から、埋める数を整数切捨てで返す |
| U8658 | neo_zoom_range_check | 拡大率（int）が 50 以上 200 以下なら ok。範囲外は problems に「拡大率の範囲外」 |
| U8659 | neo_contrast_ratio_check | 前景と背景の相対輝度（float 0〜1）から、(明るい方+0.05)÷(暗い方+0.05) を求め、4.5 以上なら ok |
| U8660 | neo_notify_level_label | 通知の段階 info・warn・error を「情報」「注意」「失敗」にする。他は ValueError |

## 18. 第十二陣（U8701〜U8760）

> 目的: 夜間の時間帯・資源の譲り方、保存の保持と上限、評価と早期停止、コストと温度、チャット・画像・エージェントの入力確認など、一般利用者が学習を回すための純粋な関数を 60 件追加する。配線は別単位で行う。
> 名前の衝突: 下表で `_u87xx` などの接尾辞が付いた名前は、既存モジュールと衝突したため改名した。

| ID | モジュール | 仕様 |
| --- | --- | --- |
| U8701 | neo_sleep_window_check | 学習の停止時間帯（開始時刻 0〜23、終了時刻 0〜23、いずれも int）内に現在時刻（int 0〜23）があれば problems に「停止時間帯」。開始と終了が同じなら ValueError。日をまたぐ時間帯（開始が終了より大きい）も扱う |
| U8702 | neo_charge_window_text | 時間帯（開始 0〜23、終了 0〜23、int）を「HH:00〜HH:00」（2 桁、日またぎ可）にする。範囲外は ValueError |
| U8703 | neo_cpu_share_check | CPU 使用の上限（int 1〜100、%）が 1〜100 なら ok。範囲外は problems に「CPU 上限の範囲外」。型違いは TypeError |
| U8704 | neo_memory_offload_label | メモリの扱い（keep・offload・drop を「常駐」「退避」「破棄」にする）。他は ValueError |
| U8705 | neo_vram_reserve_check | VRAM の予約量（float 0 以上、GB）が空き VRAM（float 0 以上、GB）以下なら ok。超えたら problems に「予約が空きを超える」 |
| U8706 | neo_yield_seconds_text | 譲る秒数（int 0 以上）を「N 秒だけ譲る」にする。0 なら「譲らない」 |
| U8707 | neo_throttle_level_label | 絞り方（none・light・heavy を「絞らない」「軽く絞る」「強く絞る」）にする。他は ValueError |
| U8708 | neo_resume_gap_check | 中断から再開までの経過（int 0 以上、分）が上限（int 1 以上、分）以下なら ok。超えたら problems に「再開の猶予切れ」 |
| U8709 | neo_checkpoint_every_check | 保存間隔（int 1 以上、ステップ）が学習の総ステップ（int 1 以上）以下なら ok。超えたら problems に「保存間隔が長すぎる」 |
| U8710 | neo_checkpoint_keep_check | 保持する件数（int 1 以上）と保存数（int 0 以上）から、保存数が件数を超えたら古いものを消す数（超えた分）を返す。0 以下なら 0 |
| U8711 | neo_checkpoint_bytes_text | 保存サイズ（int 0 以上、バイト）を「N.N MB」（小数 1 桁、1 MB＝1024×1024 バイト）にする |
| U8712 | neo_storage_cap_check | 保存の合計（int 0 以上、バイト）が上限（int 1 以上、バイト）以下なら ok。超えたら problems に「保存の上限超過」 |
| U8713 | neo_storage_warn_label | 空き容量（int 0 以上、バイト）と必要量（int 0 以上、バイト）から、必要量の 2 倍以上なら「余裕あり」、1 倍以上なら「ぎりぎり」、未満なら「不足」 |
| U8714 | neo_prune_candidate_pick | 保存の一覧（list[int]、ステップ番号、空でない）と保持件数（int 1 以上）から、残す最新の件数分を除いた古い番号を昇順で返す。件数が足りていれば空のリスト |
| U8715 | neo_ckpt_name_text_u8715 | ステップ番号（int 0 以上）を「ckpt-000123」（6 桁ゼロ埋め）にする。桁を超えたら桁数のまま |
| U8716 | neo_ckpt_step_parse | 名前（str）が ckpt-（数字 1〜9 桁）の形なら、その整数を返す。合わなければ ValueError |
| U8717 | neo_auto_tune_label | 自動調整の段階（off・light・full）を「手動」「軽い自動調整」「全自動調整」にする。他は ValueError |
| U8718 | neo_lr_candidates_text | 学習率の候補（list[float]、各 0 より大きい、空でない）を「候補 N 件（最小 a、最大 b）」（指数表記は小数 2 桁の %e）にする |
| U8719 | neo_trial_budget_check | 試行回数（int 0 以上）が上限（int 1 以上）以下なら ok。超えたら problems に「試行の上限超過」 |
| U8720 | neo_holdout_ratio_check | 検証データの割合（float）が 0.05 以上 0.3 以下なら ok。範囲外は problems に「検証の割合が範囲外」 |
| U8721 | neo_val_loss_gap_label | 学習損失と検証損失（float 0 以上）の差が、学習損失の 0.2 倍以下なら「過学習なし」、超えたら「過学習の疑い」 |
| U8722 | neo_early_stop_check_u8722 | 検証損失の改善なし回数（int 0 以上）が忍耐回数（int 1 以上）以上なら problems に「早期停止」。未満なら ok |
| U8723 | neo_eval_every_text_u8723 | 評価の間隔（int 1 以上、ステップ）を「N ステップごとに評価」にする |
| U8724 | neo_eval_metric_label | 評価指標（perplexity・accuracy・bleu・rouge を「困惑度」「正解率」「BLEU」「ROUGE」）にする。他は ValueError |
| U8725 | neo_bench_pick_check | 評価用の課題数（int 0 以上）が 1 以上なら ok。0 は problems に「評価の課題がない」 |
| U8726 | neo_score_delta_text | 前回と今回の評価値（float）の差を符号付き小数 3 桁（例 +0.012、-0.004）にする |
| U8727 | neo_best_step_label | 最良のステップ（int 0 以上）を「最良: ステップ N」にする |
| U8728 | neo_cost_estimate_text | 時間（float 0 以上、時間）と電力（float 0 以上、kWh）から、コスト目安を「約 N.N 円」（小数 1 桁、単価は 31 円/kWh と定数）にする |
| U8729 | neo_power_cap_check | 消費電力（float 0 以上、W）が上限（float 1 以上、W）以下なら ok。超えたら problems に「電力の上限超過」 |
| U8730 | neo_temp_check | 温度（float、℃）が 85 未満なら ok。85 以上は problems に「高温」。型違いは TypeError |
| U8731 | neo_fan_label | ファン回転の指定（auto・max・quiet を「自動」「最大」「静音」）にする。他は ValueError |
| U8732 | neo_disk_io_warn_check | 書き込み量（float 0 以上、MB/秒）が上限（float 0 より大きい、MB/秒）以下なら ok。超えたら problems に「書き込みが多すぎる」 |
| U8733 | neo_idle_detect_check | 最後の操作からの経過（int 0 以上、秒）が閾値（int 1 以上、秒）以上なら「空き時間」、未満なら「操作中」 |
| U8734 | neo_quiet_hours_label | 静かな時間（開始 0〜23、終了 0〜23、int）内にいれば「静かな時間」、外なら「通常」。現在時刻（int 0〜23）を引数にとる |
| U8735 | neo_notify_quota_check | 今日の通知数（int 0 以上）が上限（int 1 以上）未満なら ok。以上なら problems に「通知の上限」 |
| U8736 | neo_session_age_text | セッション開始からの経過（int 0 以上、分）を「N 時間 M 分」（1 時間未満は「M 分」）にする |
| U8737 | neo_context_budget_check | 文脈の使用量（int 0 以上、トークン）が上限（int 1 以上、トークン）の 0.8 倍以下なら ok。超えたら problems に「文脈の上限に近い」 |
| U8738 | neo_handoff_needed_check | 文脈の使用量（int 0 以上）が 150000 以上なら problems に「引き継ぎが必要」。未満は ok |
| U8739 | neo_chat_stream_label | 応答の状態（waiting・streaming・done・error を「待機中」「生成中」「完了」「失敗」）にする。他は ValueError |
| U8740 | neo_token_speed_text | 生成したトークン数（int 0 以上）と経過秒（float 0 より大きい）から「毎秒 N.N トークン」（小数 1 桁）にする |
| U8741 | neo_image_size_check_u8741 | 画像のバイト数（int 0 以上）が上限（int 1 以上、MB）×1024×1024 以下なら ok。超えたら problems に「画像が大きすぎる」 |
| U8742 | neo_image_ext_check_u8742 | 画像の拡張子（str）が png・jpg・jpeg・webp・gif のいずれかなら ok（大小は区別しない）。他は problems に「未対応の画像形式」 |
| U8743 | neo_image_prompt_len_check | 画像の指示文（str）が空でなく、文字数が上限（int 1 以上）以下なら ok。空は problems に「指示が空」、超えたら「指示が長すぎる」 |
| U8744 | neo_image_steps_label | 画像の生成ステップ数（int 1〜150）を「N ステップ」にする。範囲外は ValueError |
| U8745 | neo_image_seed_check | シード（int 0〜2147483647）なら ok。範囲外は problems に「シードの範囲外」。型違いは TypeError |
| U8746 | neo_caption_pick | キャプションの候補（list[str]、空でない）から、空でない最初の要素の前後の空白を除いたものを返す。全部空なら ValueError |
| U8747 | neo_alt_text_len_check | 代替文（str）の文字数が 1 以上 125 以下なら ok。外れたら problems に「代替文の長さ」 |
| U8748 | neo_ocr_lang_label | OCR の言語（ja・en・mixed を「日本語」「英語」「混在」）にする。他は ValueError |
| U8749 | neo_speech_rate_check | 読み上げ速度（float）が 0.5 以上 2.0 以下なら ok。範囲外は problems に「速度の範囲外」 |
| U8750 | neo_tts_length_text | 読み上げ文の文字数（int 0 以上）を「約 N 秒」（文字数÷6、切り上げ）にする。0 は「0 秒」 |
| U8751 | neo_role_prompt_check | 役割の指示文（str）が空でなく、改行を含まず、長さ上限（int 1 以上）以下なら ok |
| U8752 | neo_user_tag_text | 利用者の表示名（str、空でなく、前後の空白を除いたもの）を「利用者: 名前」にする。空は ValueError |
| U8753 | neo_chat_title_text_u8753 | 会話のタイトル（str）を前後の空白を除き、30 文字を超えたら 29 文字＋「…」にする。空は「無題の会話」 |
| U8754 | neo_msg_count_text_u8754 | メッセージ数（int 0 以上）を「N 件のメッセージ」にする |
| U8755 | neo_agent_step_limit_check | エージェントの手順数（int 0 以上）が上限（int 1 以上）以下なら ok。超えたら problems に「手順の上限」 |
| U8756 | neo_tool_call_pick_check | 呼び出す道具名（str）が許可の一覧（list[str]）に含まれていれば ok。無ければ problems に「許可されていない道具」 |
| U8757 | neo_review_mark_label | レビューの判定（pass・warn・fail を「合格」「注意」「不合格」）にする。他は ValueError |
| U8758 | neo_script_lang_label | スクリプト言語（python・shell・js を「Python」「シェル」「JavaScript」）にする。他は ValueError |
| U8759 | neo_script_run_confirm_check | 実行の確認（bool）が True なら ok、False なら problems に「実行の確認がない」。bool 以外は TypeError |
| U8760 | neo_schedule_label_text | 実行の予定（HH:MM、24 時間制）を「毎日 HH:MM」にする。形式が違えば ValueError |

## 19. 第十三陣（U8801〜U8860）

> 目的: 学習の進み具合、生成の設定、データの確認、モデルカード、ダウンロード、設定と表示の入力確認など、一般利用者が画面で見る文言と入力の関数を 60 件追加する。配線は別単位で行う。
> 名前の衝突: 下表で `_u88xx` などの接尾辞が付いた名前は、既存モジュールと衝突したため改名した。

| ID | モジュール | 仕様 |
| --- | --- | --- |
| U8801 | neo_train_eta_text | 学習の残り時間（float 0 以上、分）を「残り約 N 分」（整数切上げ）にする。0 は「まもなく完了」 |
| U8802 | neo_elapsed_text | 経過時間（int 0 以上、秒）を「H:MM:SS」（時は 2 桁以上）にする |
| U8803 | neo_throughput_text_u8803 | 処理した件数（int 0 以上）と経過秒（float 0 より大きい）から「毎分 N 件」（整数切捨て）にする |
| U8804 | neo_progress_bar_text | 割合（int 0〜100）と幅（int 4〜40）から、「[####....] NN%」の形の文字列にする。埋める数は整数切捨て |
| U8805 | neo_status_badge_label | 状態（idle・running・paused・done・failed）を「待機」「学習中」「一時停止」「完了」「失敗」にする。他は ValueError |
| U8806 | neo_resume_hint_text_u8806 | 再開できる時点（int 0 以上、ステップ）があれば「ステップ N から再開できます」、0 は「最初から開始します」 |
| U8807 | neo_result_summary_text | 最終の損失（float 0 以上）と評価値（float）から「損失 0.1234 / 評価 0.567」（小数 4 桁）にする |
| U8808 | neo_loss_bucket_label | 損失（float 0 以上）を、1.0 未満は「低い」、3.0 未満は「中くらい」、以上は「高い」にする |
| U8809 | neo_sample_pick_check_u8809 | 生成サンプル数（int 0 以上）が 1 以上 20 以下なら ok。範囲外は problems に「サンプル数の範囲外」 |
| U8810 | neo_temperature_range_check | 生成の温度（float）が 0.0 より大きく 2.0 以下なら ok。範囲外は problems に「温度の範囲外」 |
| U8811 | neo_top_p_range_check | top_p（float）が 0.0 より大きく 1.0 以下なら ok。範囲外は problems に「top_p の範囲外」 |
| U8812 | neo_max_new_tokens_check | 生成する最大トークン数（int 1 以上）が上限（int 1 以上）以下なら ok。超えたら problems に「生成長が上限超過」 |
| U8813 | neo_stop_word_check | 停止文字列（str）が空でなく、長さが 64 以下なら ok。それ以外は problems に「停止文字列が不正」 |
| U8814 | neo_prompt_tokens_fit_check | 入力トークン数（int 0 以上）と文脈長（int 1 以上）から、入力が文脈長の 0.9 倍以下なら ok。超えたら problems に「入力が長すぎる」 |
| U8815 | neo_chat_history_trim_count | 履歴の件数（int 0 以上）と保持件数（int 1 以上）から、削る件数（超えた分）を返す。0 以下なら 0 |
| U8816 | neo_message_role_label | 役割（system・user・assistant を「システム」「利用者」「モデル」）にする。他は ValueError |
| U8817 | neo_message_length_text | メッセージの文字数（int 0 以上）を「N 文字」にし、1000 以上なら「N 文字（長文）」にする |
| U8818 | neo_regen_count_text | 再生成の回数（int 0 以上）を、0 なら「初回の応答」、1 以上なら「再生成 N 回目」にする |
| U8819 | neo_copy_ok_check | コピーする文字列（str）が空でなければ ok。空なら problems に「コピーする内容がない」 |
| U8820 | neo_share_name_check | 共有する名前（str）が ^[A-Za-z0-9._-]{1,80}$ に合えば ok |
| U8821 | neo_export_format_label | 書き出し形式（jsonl・md・txt を「JSON Lines」「Markdown」「テキスト」）にする。他は ValueError |
| U8822 | neo_import_limit_check | 取り込む件数（int 0 以上）が上限（int 1 以上）以下なら ok。超えたら problems に「取り込み上限超過」 |
| U8823 | neo_dataset_split_text | 学習・検証・試験の割合（それぞれ float 0 以上、合計 1.0 に近い（差 1e-6 以内））から「学習 N% / 検証 N% / 試験 N%」（整数）にする。合計が合わなければ ValueError |
| U8824 | neo_field_name_check | データの項目名（str）が ^[A-Za-z_][A-Za-z0-9_]{0,31}$ に合えば ok |
| U8825 | neo_schema_column_count_check | 項目数（int 0 以上）が 1 以上 64 以下なら ok。外れたら problems に「項目数の範囲外」 |
| U8826 | neo_missing_rate_label | 欠けている割合（float 0〜1）が 0.05 以下なら「ほぼ欠けなし」、0.3 以下なら「一部欠けあり」、超えたら「欠けが多い」 |
| U8827 | neo_length_stat_text | 文字数の平均（float 0 以上）を「平均 N.N 文字」（小数 1 桁）にする |
| U8828 | neo_lang_guess_label | 言語（ja・en・code を「日本語」「英語」「コード」）にする。他は ValueError |
| U8829 | neo_quality_score_label | 品質の点（int 0〜100）を 80 以上「良い」、50 以上「普通」、未満「要確認」にする |
| U8830 | neo_pii_warn_check | 個人情報の疑いの件数（int 0 以上）が 0 なら ok。1 以上なら problems に「個人情報の疑い N 件」（N は件数） |
| U8831 | neo_license_label_text_u8831 | 利用条件の名称（str、空でない）を「利用条件: 名称」にする。空は ValueError |
| U8832 | neo_source_label_text | 取得元の種類（local・hub・upload を「この端末」「公開の取得先」「アップロード」）にする。他は ValueError |
| U8833 | neo_model_card_title_text_u8833 | モデル名（str、空でなく 80 文字以内）を「# 名前」（Markdown の見出し）にする |
| U8834 | neo_model_card_line_count | 項目数（int 0 以上）を「記載項目 N 件」にする |
| U8835 | neo_version_label_text | 版（int 1 以上）と段階（str、空でない）から「v版 段階」（例: v3 試験）にする。空は ValueError |
| U8836 | neo_size_fit_text | モデルのサイズ（float 0 以上、GB）と空き容量（float 0 以上、GB）から、サイズ以下なら「入る」、超えたら「入らない」 |
| U8837 | neo_download_eta_text | 残りのバイト（int 0 以上）と速度（float 0 より大きい、バイト/秒）から「あと約 N 秒」（整数切上げ）にする |
| U8838 | neo_download_retry_label | 再試行の回数（int 0 以上）を、0 なら「1 回目で成功」、1 以上なら「再試行 N 回目」にする |
| U8839 | neo_api_key_mask_text | キー（str）を、長さが 8 以上なら先頭 3 字と末尾 2 字だけ残し間を「*」にする。8 未満は「****」。保存も表示もしない |
| U8840 | neo_api_key_present_check | キー（str または None）が None でなく空でもなければ True。型違いは TypeError |
| U8841 | neo_setting_bool_label | 設定値（bool）を True なら「有効」、False なら「無効」にする。bool 以外は TypeError |
| U8842 | neo_setting_int_range_check | 設定値（int）が下限（int）以上上限（int）以下なら ok。外れたら problems に「設定値が範囲外」。下限が上限より大きければ ValueError |
| U8843 | neo_setting_reset_label | 設定の初期化（bool）を True なら「初期値に戻しました」、False なら「変更はそのまま」にする |
| U8844 | neo_setting_name_check | 設定名（str）が ^[a-z][a-z0-9_]{0,47}$ に合えば ok |
| U8845 | neo_theme_label_text_u8845 | 表示の色（light・dark・system を「明るい」「暗い」「システムに合わせる」）にする。他は ValueError |
| U8846 | neo_font_size_check_u8846 | 文字の大きさ（int）が 10 以上 28 以下なら ok。範囲外は problems に「文字の大きさが範囲外」 |
| U8847 | neo_language_ui_label | 表示言語（ja・en を「日本語」「English」）にする。他は ValueError |
| U8848 | neo_keyboard_hint_text | 操作名（str、空でない）から「Ctrl+Enter で実行」のように、「ショートカット: 操作名」にする。空は ValueError |
| U8849 | neo_tab_order_check | タブの順番（list[str]）が重複せず空でなければ ok。重複があれば problems に「タブ順の重複」 |
| U8850 | neo_empty_state_hint_text | 画面の項目数（int 0 以上）が 0 なら「まだ項目がありません。最初の一件を追加してください」、1 以上なら空文字 |
| U8851 | neo_error_retry_hint_text | 再試行できる（bool）なら「もう一度試してください」、できなければ「設定を見直してください」。bool 以外は TypeError |
| U8852 | neo_toast_duration_check | 通知の表示時間（float）が 1.0 以上 10.0 以下なら ok。範囲外は problems に「表示時間の範囲外」 |
| U8853 | neo_color_contrast_text | 色のコントラスト（float 1 以上）を小数 2 桁の「N.NN:1」にする。1 未満は ValueError |
| U8854 | neo_focus_ring_check | フォーカス枠の幅（int）が 1 以上 4 以下なら ok。範囲外は problems に「フォーカス枠の幅が範囲外」 |
| U8855 | neo_click_target_check | 操作領域の一辺（int、px）が 24 以上なら ok。未満は problems に「押しにくい（24px 未満）」 |
| U8856 | neo_long_path_label | パス（str）を 40 文字以下はそのまま、超えたら先頭 10 字＋「…」＋末尾 25 字にする。空は ValueError |
| U8857 | neo_relative_time_text | 経過日数（int 0 以上）を 0 なら「今日」、1 なら「昨日」、それ以外は「N 日前」にする |
| U8858 | neo_file_size_text | バイト数（int 0 以上）を「N B」「N.N KB」「N.N MB」「N.N GB」（1024 進、小数 1 桁、1 KB 未満は B）にする |
| U8859 | neo_count_plural_text | 件数（int 0 以上）と単位（str、空でない）から「N 件の単位」にする。単位が「件」なら「N 件」のまま |
| U8860 | neo_done_toast_text | 完了した作業名（str、空でない）から「作業名 が完了しました」にする。空は ValueError |

## 20. 第十四陣（U8901〜U8960）

> 目的: 時間と実行の表示、実行先と型、モデルの形の検査、分割と書き出し、トークナイザ、学習の最適化の既定値の検査を支える関数を 60 件追加する。配線は別単位で行う。
> 名前の衝突: 下表で `_u89xx` などの接尾辞が付いた名前は、既存モジュールと衝突したため改名した。

| ID | モジュール | 仕様 |
| --- | --- | --- |
| U8901 | neo_hours_text | 時間（float 0 以上）を「N.N 時間」（小数 1 桁）にする |
| U8902 | neo_minutes_text_u8902 | 分（int 0 以上）を「N 分」にする。60 以上は「H 時間 M 分」にする |
| U8903 | neo_seconds_short_text | 秒（int 0 以上）を「N 秒」にする。60 以上は「M 分 S 秒」にする |
| U8904 | neo_run_id_text | 実行番号（int 1 以上）を「run-0001」（4 桁ゼロ埋め、超えたら桁のまま）にする |
| U8905 | neo_run_id_parse | 名前（str）が run-（数字 1〜9 桁）の形なら、その整数を返す。合わなければ ValueError |
| U8906 | neo_run_status_label | 実行の状態（queued・running・succeeded・failed・canceled を「待機」「実行中」「成功」「失敗」「取消」）にする。他は ValueError |
| U8907 | neo_run_duration_label | 開始と終了の秒（int 0 以上、終了が開始以上）から「所要 N 秒」にする。終了が開始より前なら ValueError |
| U8908 | neo_queue_position_text_u8908 | 待ちの位置（int 1 以上）を「順番待ち N 番目」にする。0 以下は ValueError |
| U8909 | neo_concurrency_check | 同時実行数（int 1 以上）が上限（int 1 以上）以下なら ok。超えたら problems に「同時実行数の上限超過」 |
| U8910 | neo_gpu_name_label_text | GPU 名（str）を前後の空白を除き、空なら「GPU なし」、それ以外は「GPU: 名前」にする |
| U8911 | neo_cuda_available_label | CUDA の有無（bool）を True なら「CUDA 利用可」、False なら「CPU で実行」にする。bool 以外は TypeError |
| U8912 | neo_device_choice_label | 実行先（cpu・cuda・auto を「CPU」「GPU」「自動選択」）にする。他は ValueError |
| U8913 | neo_dtype_fallback_check | 型（fp32・fp16・bf16 のいずれか）が実行先 cpu のとき fp16 なら problems に「CPU では fp16 を避ける」、他は ok |
| U8914 | neo_batch_size_fit_check | バッチ幅（int 1 以上）と空きメモリ（float 0 以上、GB）から、幅 1 あたり 0.5 GB 以下なら ok。超えたら problems に「バッチが大きすぎる」 |
| U8915 | neo_grad_accum_text | 勾配の累積回数（int 1 以上）と実効バッチ（int 1 以上）から「実効バッチ N」（積）にする |
| U8916 | neo_seq_len_check_u8916 | 系列長（int 1 以上）が上限（int 1 以上）以下なら ok。超えたら problems に「系列長が上限超過」 |
| U8917 | neo_vocab_size_check_u8917 | 語彙数（int 1 以上）が 1 以上 500000 以下なら ok。範囲外は problems に「語彙数が範囲外」 |
| U8918 | neo_param_count_text_u8918 | パラメータ数（int 0 以上）を、1 万未満は「N 個」、1 億未満は「N.N 万個」、以上は「N.N 億個」（小数 1 桁、切捨て）にする |
| U8919 | neo_layer_count_check_u8919 | 層の数（int 1 以上）が 1 以上 128 以下なら ok。範囲外は problems に「層数が範囲外」 |
| U8920 | neo_hidden_size_check | 隠れ層の幅（int 1 以上）が 8 の倍数なら ok。そうでなければ problems に「幅は 8 の倍数にする」 |
| U8921 | neo_head_divisible_check | 隠れ層の幅（int 1 以上）と頭の数（int 1 以上）について、幅が頭の数で割り切れれば ok。でなければ problems に「頭の数で割り切れない」 |
| U8922 | neo_dropout_range_check | ドロップアウト率（float）が 0.0 以上 0.5 以下なら ok。範囲外は problems に「ドロップアウト率の範囲外」 |
| U8923 | neo_weight_decay_check_u8923 | 重み減衰（float 0 以上）が 1.0 以下なら ok。超えたら problems に「重み減衰が大きすぎる」 |
| U8924 | neo_warmup_steps_check | ウォームアップのステップ数（int 0 以上）が総ステップ（int 1 以上）以下なら ok。超えたら problems に「ウォームアップが長すぎる」 |
| U8925 | neo_scheduler_label | 学習率の変え方（constant・linear・cosine を「一定」「直線的に減らす」「コサインで減らす」）にする。他は ValueError |
| U8926 | neo_clip_norm_check | 勾配のクリップ値（float 0 より大きい）が 100 以下なら ok。超えたら problems に「クリップ値が大きい」 |
| U8927 | neo_seed_text_u8927 | シード（int 0〜2147483647）を「seed N」にする。範囲外は ValueError |
| U8928 | neo_determinism_label | 決定性の指定（bool）を True なら「再現可能（遅くなる場合あり）」、False なら「速さ優先」にする。bool 以外は TypeError |
| U8929 | neo_checkpoint_frequency_label | 保存の頻度（int 1 以上、ステップ）を「N ステップごとに保存」にする |
| U8930 | neo_resume_compat_check | 保存時の構造の印（str）と現在の構造の印（str）が一致すれば ok。不一致は problems に「構造が違うため再開できない」 |
| U8931 | neo_export_size_text | 書き出しサイズ（int 0 以上、バイト）と保存先の空き（int 0 以上、バイト）から、空きがサイズの 1.5 倍以上なら「書き出せる」、未満なら「容量不足」 |
| U8932 | neo_export_precision_label | 書き出しの精度（q8・q4・f16 を「8 ビット量子化」「4 ビット量子化」「16 ビット浮動小数」）にする。他は ValueError |
| U8933 | neo_export_name_version_text | 名前（str、空でない）と版（int 1 以上）から「名前-vN」にする。空は ValueError |
| U8934 | neo_manifest_key_check_u8934 | マニフェストの必須キー（list[str]）が全部あれば ok。足りないキーは problems に列挙する（名前順） |
| U8935 | neo_hash_format_check | ハッシュ（str）が 64 桁の 16 進数（小文字）なら ok。そうでなければ problems に「ハッシュの形式が違う」 |
| U8936 | neo_shard_count_text | 分割数（int 1 以上）を「N 個に分割」にする。1 は「分割しない」 |
| U8937 | neo_shard_index_check_u8937 | 分割番号（int 0 以上）が分割数（int 1 以上）未満なら ok。以上なら problems に「分割番号が範囲外」 |
| U8938 | neo_shard_name_text_u8938 | 分割番号（int 0 以上）と全体数（int 1 以上）から「part-NNNN-of-MMMM」（4 桁）にする。番号が全体数以上なら ValueError |
| U8939 | neo_layer_name_check_u8939 | 層の名前（str）が ^[A-Za-z_][A-Za-z0-9_.]{0,127}$ に合えば ok |
| U8940 | neo_gguf_quant_label_u8940 | 量子化の種類（q8_0・q4_0・f16 を「8 ビット」「4 ビット」「16 ビット」）にする。他は ValueError |
| U8941 | neo_tokenizer_kind_label | トークナイザの種類（bpe・wordpiece・char を「BPE」「WordPiece」「文字単位」）にする。他は ValueError |
| U8942 | neo_special_token_check | 特殊記号（list[str]）に空文字が含まれず、重複が無ければ ok。違えば problems に理由を入れる |
| U8943 | neo_eos_text | 終了記号（str、空でない）を「終了記号: 記号」にする。空は ValueError |
| U8944 | neo_pad_side_label | 詰め物の位置（left・right を「左」「右」）にする。他は ValueError |
| U8945 | neo_truncate_side_label | 切り詰める位置（left・right を「左から」「右から」）にする。他は ValueError |
| U8946 | neo_vocab_coverage_text | 語彙の被覆率（float 0〜1）を「被覆 NN.N%」（小数 1 桁）にする |
| U8947 | neo_oov_rate_check | 未知語の割合（float 0〜1）が 0.05 以下なら ok。超えたら problems に「未知語が多い」 |
| U8948 | neo_bpe_merge_count_check | 統合の回数（int 0 以上）が語彙の上限（int 1 以上）以下なら ok。超えたら problems に「統合の回数が多すぎる」 |
| U8949 | neo_split_ratio_text_u8949 | 学習・検証（それぞれ float 0 以上、合計 1.0 近い）から「学習 N% / 検証 N%」（整数）にする。合計が外れたら ValueError |
| U8950 | neo_shuffle_seed_check | 並び替えのシード（int）が 0 以上 2147483647 以下なら ok。範囲外は problems に「シードの範囲外」 |
| U8951 | neo_sample_weight_check | 重み（float 0 以上）が 0 より大きく 10 以下なら ok。範囲外は problems に「重みが範囲外」 |
| U8952 | neo_label_smoothing_check_u8952 | ラベル平滑化（float）が 0.0 以上 0.3 以下なら ok。範囲外は problems に「平滑化が範囲外」 |
| U8953 | neo_loss_name_label | 損失の種類（ce・mse・kl を「交差エントロピー」「平均二乗誤差」「KL 情報量」）にする。他は ValueError |
| U8954 | neo_optimizer_name_label | 最適化の種類（adam・adamw・sgd を「Adam」「AdamW」「SGD」）にする。他は ValueError |
| U8955 | neo_beta_pair_check | ベータの組（list[float] 2 件、各 0 以上 1 未満）なら ok。外れたら problems に「ベータが範囲外」 |
| U8956 | neo_eps_check | 数値の下駄（float）が 0 より大きく 1e-3 以下なら ok。外れたら problems に「下駄の値が範囲外」 |
| U8957 | neo_momentum_check | 運動量（float）が 0.0 以上 0.99 以下なら ok。範囲外は problems に「運動量が範囲外」 |
| U8958 | neo_grad_norm_label | 勾配の大きさ（float 0 以上）が 10 未満なら「安定」、10 以上 100 未満なら「大きい」、以上なら「発散の恐れ」 |
| U8959 | neo_lr_warn_check | 学習率（float）が 0 より大きく 1e-2 以下なら ok。超えたら problems に「学習率が大きい」 |
| U8960 | neo_best_metric_name_label | 最良の基準（loss・ppl・acc を「損失」「困惑度」「正解率」）にする。他は ValueError |

## 21. 第十五陣（U8961〜U9020）

> 目的: 空き容量・資源の留保・時間帯・速さの設定、会話と画像の入力の検査、書き出し先・許諾・説明書の検査を支える関数を 60 件追加する。配線は別単位で行う。
> 名前の衝突: 下表で `_u89xx` などの接尾辞が付いた名前は、既存モジュールと衝突したため改名した。

| ID | モジュール | 仕様 |
| --- | --- | --- |
| U8961 | neo_disk_free_check | 空き容量（int 0 以上、バイト）が必要量（int 0 以上、バイト）以上なら ok。足りなければ problems に「空き容量が不足」 |
| U8962 | neo_disk_free_text_u8962 | 空き容量（int 0 以上、バイト）を「N.N GB」（小数 1 桁、1024 進、切捨て）にする |
| U8963 | neo_ram_free_check_u8963 | 空きメモリ（float 0 以上、GB）が必要量（float 0 以上、GB）以上なら ok。足りなければ problems に「メモリが不足」 |
| U8964 | neo_cpu_cores_text | 利用するコア数（int 1 以上）を「N コア使用」にする。1 は「1 コアのみ」 |
| U8965 | neo_cpu_share_check_u8965 | CPU の使用率の上限（float 0.1〜1.0）が範囲内なら ok。範囲外は problems に「CPU 使用率の上限が範囲外」 |
| U8966 | neo_priority_label | 処理の優先度（low・normal・high を「低い」「普通」「高い」）にする。他は ValueError |
| U8967 | neo_idle_window_check | 時間帯（開始時・終了時、各 int 0〜23）から、開始と終了が同じなら problems に「時間帯が空」、それ以外は ok |
| U8968 | neo_hour_in_window_check | 現在時（int 0〜23）が時間帯（開始・終了）に入るか判定する。終了が開始より小さい時は日をまたぐ。戻り値は bool |
| U8969 | neo_pause_reason_label | 停止の理由（user・thermal・memory・schedule を「利用者の操作」「温度が高い」「メモリ不足」「時間帯の外」）にする。他は ValueError |
| U8970 | neo_temp_check_u8970 | 温度（float、摂氏）が 85 未満なら ok。85 以上は problems に「温度が高い」 |
| U8971 | neo_temp_label | 温度（float、摂氏）を「NN.N ℃」（小数 1 桁）にする。-273.15 未満は ValueError |
| U8972 | neo_offload_mode_label | オフロード（none・cpu・disk を「なし」「CPU へ退避」「ディスクへ退避」）にする。他は ValueError |
| U8973 | neo_evict_order_check | 退避の順番（list[str]）に重複が無く、空でなければ ok。違えば problems に理由 |
| U8974 | neo_resident_mb_text | 常駐させるメモリ（int 0 以上、MB）を「常駐 N MB」にする |
| U8975 | neo_gpu_share_check | GPU の使用率の上限（float 0.1〜1.0）が範囲内なら ok。範囲外は problems に「GPU 使用率の上限が範囲外」 |
| U8976 | neo_vram_reserve_check_u8976 | VRAM の留保（float 0 以上、GB）が空き VRAM（float 0 以上、GB）以下なら ok。超えたら problems に「留保が空きを超える」 |
| U8977 | neo_task_yield_label | 他の作業への譲り方（none・pause・release を「譲らない」「一時停止」「資源を解放」）にする。他は ValueError |
| U8978 | neo_speed_mode_label | 速さの設定（eco・balanced・fast を「省資源」「標準」「最速」）にする。他は ValueError |
| U8979 | neo_speed_mode_threads_check | 速さの設定（eco・balanced・fast）と利用可能コア数（int 1 以上）から、eco なら 1 以上、balanced なら半分（切上げ・1 以上）、fast なら全部を超えないことを確かめ、問題が無ければ ok |
| U8980 | neo_model_size_class_label | モデルの大きさ（tiny・small・medium・large）を「極小」「小」「中」「大」にする。他は ValueError |
| U8981 | neo_model_fit_check | モデルの必要メモリ（float 0 以上、GB）が利用可能メモリ（float 0 以上、GB）以下なら ok。超えたら problems に「モデルが載らない」 |
| U8982 | neo_offload_plan_check | 必要メモリ（GB）・利用可能メモリ（GB）・退避先（none・cpu・disk）から、退避先 none で載らないなら problems に「退避が必要」、退避先があれば ok |
| U8983 | neo_context_len_check | 文脈の長さ（int 1 以上）が上限（int 1 以上）以下なら ok。超えたら problems に「文脈が上限超過」 |
| U8984 | neo_context_len_text_u8984 | 文脈の長さ（int 1 以上、トークン）を「N トークン」（3 桁区切り）にする |
| U8985 | neo_generate_length_check | 生成の長さ（int 1 以上）が上限（int 1 以上）以下なら ok。超えたら problems に「生成長が上限超過」 |
| U8986 | neo_temperature_check_u8986 | 温度（float）が 0.0 以上 2.0 以下なら ok。範囲外は problems に「温度が範囲外」 |
| U8987 | neo_top_p_check_u8987 | top_p（float）が 0 より大きく 1.0 以下なら ok。範囲外は problems に「top_p が範囲外」 |
| U8988 | neo_top_k_check_u8988 | top_k（int）が 0 以上なら ok。0 は「無効」として ok。負は problems に「top_k が範囲外」 |
| U8989 | neo_repeat_penalty_check_u8989 | 繰り返しの罰（float）が 1.0 以上 2.0 以下なら ok。範囲外は problems に「繰り返しの罰が範囲外」 |
| U8990 | neo_stop_seq_check | 停止文字列（list[str]）が空でなく、各要素が空文字でなければ ok。違えば problems に理由 |
| U8991 | neo_seed_mode_label | 生成の乱数（fixed・random を「固定」「毎回変える」）にする。他は ValueError |
| U8992 | neo_tokens_per_sec_text_u8992 | 速さ（float 0 以上、トークン毎秒）を「N.N トークン/秒」（小数 1 桁）にする |
| U8993 | neo_latency_ms_text | 応答までの時間（int 0 以上、ミリ秒）を「N.N 秒」（小数 1 桁、1000 で割る）にする |
| U8994 | neo_first_token_check | 最初の 1 文字までの時間（int 0 以上、ミリ秒）が上限（int 1 以上、ミリ秒）以下なら ok。超えたら problems に「応答が遅い」 |
| U8995 | neo_chat_role_label | 発言の役割（user・assistant・system を「利用者」「モデル」「設定」）にする。他は ValueError |
| U8996 | neo_chat_turn_count_text | 会話の往復数（int 0 以上）を「N 往復」にする |
| U8997 | neo_chat_history_trim_check | 履歴の数（int 0 以上）が上限（int 1 以上）以下なら ok。超えたら problems に「履歴を切り詰める必要あり」 |
| U8998 | neo_image_attach_check | 添付の枚数（int 0 以上）が上限（int 1 以上）以下なら ok。超えたら problems に「添付枚数が上限超過」 |
| U8999 | neo_image_size_check_u8999 | 画像の縦と横（各 int 1 以上）の画素数の積が上限（int 1 以上）以下なら ok。超えたら problems に「画像が大きすぎる」 |
| U9000 | neo_image_format_check | 画像の形式（png・jpg・webp）が許可の集まりに入っていれば ok。入っていなければ problems に「画像の形式が未対応」 |
| U9001 | neo_image_format_label | 画像の形式（png・jpg・webp）を「PNG」「JPEG」「WebP」にする。他は ValueError |
| U9002 | neo_image_prompt_check | 画像の説明文（str）が空でなく 1000 字以下なら ok。空は problems に「説明が空」、超えたら「説明が長すぎる」 |
| U9003 | neo_image_task_label | 画像の用途（describe・generate・edit を「説明」「生成」「編集」）にする。他は ValueError |
| U9004 | neo_caption_length_check_u9004 | 説明文の長さ（int 0 以上、字）が上限（int 1 以上、字）以下なら ok。超えたら problems に「説明が長い」 |
| U9005 | neo_ocr_lang_label_u9005 | 文字認識の言語（ja・en・mixed を「日本語」「英語」「混在」）にする。他は ValueError |
| U9006 | neo_export_target_label | 書き出し先（ollama・openai・gguf・strata を「Ollama」「OpenAI 互換」「GGUF」「Strata」）にする。他は ValueError |
| U9007 | neo_export_ready_check | 書き出しの前提（重み・設定・語彙の 3 つのうち、真偽の値（bool）が全部 True）なら ok。足りないものは problems に列挙する（順番どおり） |
| U9008 | neo_export_name_check_u9008 | 書き出しの名前（str）が英小文字・数字・ハイフンだけで、先頭が英小文字、64 字以下なら ok。違えば problems に「名前の形式が違う」 |
| U9009 | neo_export_tag_text | 書き出しの版の印（str、空でない）を「:印」の形にする。空は ValueError |
| U9010 | neo_ollama_modelfile_check | モデル設定の行の集まり（list[str]）に FROM の行が 1 つあれば ok。無いか 2 つ以上なら problems に理由 |
| U9011 | neo_openai_model_id_check | モデルの識別名（str）が英数字・ハイフン・ドット・コロン・スラッシュだけで、1〜128 字なら ok。違えば problems に「識別名の形式が違う」 |
| U9012 | neo_strata_port_check | ポート番号（int）が 1024 以上 65535 以下なら ok。範囲外は problems に「ポートが範囲外」 |
| U9013 | neo_server_host_check | 待ち受けの宛先（str）が local・localhost・0.0.0.0 のいずれかなら ok。それ以外は problems に「宛先が未対応」 |
| U9014 | neo_api_key_present_check_u9014 | API キー（str）が空でなければ ok。空は problems に「API キーが未設定」。キーの値はどの戻り値にも入れない |
| U9015 | neo_api_key_mask_text_u9015 | API キー（str）を「先頭 4 字 + ****」の形にする。4 字以下の時は「****」だけにする |
| U9016 | neo_license_check_u9016 | 利用の許諾（str、空でない）が許可の集まり（list[str]）に入っていれば ok。入っていなければ problems に「許諾が未確認」 |
| U9017 | neo_license_text_u9017 | 許諾の名前（str、空でない）を「許諾: 名前」にする。空は ValueError |
| U9018 | neo_model_card_section_check | モデルの説明書の節の集まり（list[str]）に必須の節（用途・学習データ・制限・評価）が全部あれば ok。足りないものを名前順に problems に入れる |
| U9019 | neo_model_card_limit_text | 制限の文（str、空でない）を「制限: 文」にする。空は ValueError |
| U9020 | neo_model_card_version_text | 説明書の版（int 1 以上）と作成日（str、YYYY-MM-DD）から「版 N（作成 日付）」にする。形式が違えば ValueError |

## 22. 第十六陣（U9021〜U9040）

> 目的: モデルの名前・版・タグ、覚え書き、データの名前・分け方・行数・重複・長さ・形式・約束の版を検査し、表示する関数を 20 件追加する。配線は別単位で行う。
> 名前の衝突: 下表で `_u90xx` などの接尾辞が付いた名前は、既存モジュールと衝突したため改名した。

| ID | モジュール | 仕様 |
| --- | --- | --- |
| U9021 | neo_model_name_check_u9021 | モデルの名前（str）が空でなく 80 字以下なら ok。違えば problems に「名前の形式が違う」 |
| U9022 | neo_model_name_text | モデルの名前（str、空でない）を「モデル: 名前」にする。空は ValueError |
| U9023 | neo_model_version_bump_text | 版（int 1 以上）を 1 つ進めて「版 N」にする |
| U9024 | neo_model_tag_list_check | タグ（list[str]）が 10 件以下で、空文字が無ければ ok。違えば problems に理由 |
| U9025 | neo_model_tag_join_text | タグ（list[str]、空の要素なし）を「、」で結んで「タグ: a、b」にする。空の一覧は「タグ: なし」 |
| U9026 | neo_run_note_check | 実行の覚え書き（str）が 500 字以下なら ok。超えたら problems に「覚え書きが長すぎる」 |
| U9027 | neo_run_note_trim_text | 覚え書き（str）の前後の空白を除き、100 字を超える分は「…」で切って返す |
| U9028 | neo_dataset_name_check_u9028 | データの名前（str）が英小文字・数字・ハイフン・アンダースコアだけで、1〜64 字なら ok。違えば problems に「データ名の形式が違う」 |
| U9029 | neo_dataset_split_names_check | データの分け方の名前（list[str]）が train・valid・test を全部含めば ok。足りないものを名前順に problems に入れる |
| U9030 | neo_dataset_line_count_text | 行数（int 0 以上）を「N 行」（3 桁区切り）にする。負は ValueError |
| U9031 | neo_dataset_empty_check | 行数（int 0 以上）が 1 以上なら ok。0 は problems に「データが空」 |
| U9032 | neo_dataset_dup_rate_check | 重複の割合（float 0〜1）が 0.1 以下なら ok。超えたら problems に「重複が多い」 |
| U9033 | neo_dataset_dup_rate_text | 重複の割合（float 0〜1）を「重複 NN.N%」（小数 1 桁、四捨五入）にする |
| U9034 | neo_dataset_token_mean_text | 平均の長さ（float 0 以上、トークン）を「平均 N.N トークン」（小数 1 桁）にする |
| U9035 | neo_dataset_long_row_check | 最長の行（int 0 以上、トークン）が上限（int 1 以上）以下なら ok。超えたら problems に「長すぎる行がある」 |
| U9036 | neo_dataset_lang_label | データの言語（ja・en・mixed を「日本語」「英語」「混在」）にする。他は ValueError |
| U9037 | neo_dataset_format_check | データの形式（jsonl・txt・csv・md のいずれか）なら ok。それ以外は problems に「データ形式が未対応」 |
| U9038 | neo_dataset_format_label | データの形式（jsonl・txt・csv・md）を「JSON Lines」「テキスト」「CSV」「Markdown」にする。他は ValueError |
| U9039 | neo_dataset_split_ratio_check | 学習・検証・試験の割合（各 float 0 以上、合計 1.0 ± 1e-6）なら ok。外れたら problems に「割合の合計が 1 でない」 |
| U9040 | neo_dataset_contract_version_text | データの約束（contract）の版（int 1 以上）を「データ約束 vN」にする。0 以下は ValueError |

## 23. 第十七陣（U9041〜U9090）

> 目的: 評価の点数・件数・指標、ベンチマーク、進み・経過時間、通知・エラーの案内、履歴・検索、翻訳・校正・要約・補足・用語・文体、会話と設定の検査と表示を支える関数を 50 件追加する。配線は別単位で行う。
> 名前の衝突: 下表で `_u90xx` などの接尾辞が付いた名前は、既存モジュールと衝突したため改名した。

| ID | モジュール | 仕様 |
| --- | --- | --- |
| U9041 | neo_eval_score_text | 評価の点数（float 0〜1）を「NN.N 点」（百分率、小数 1 桁）にする |
| U9042 | neo_eval_pass_check_u9042 | 評価の点数（float 0〜1）が合格の線（float 0〜1）以上なら ok。未満は problems に「合格の線に届かない」 |
| U9043 | neo_eval_delta_text | 前回との差（float）を「+N.N」「-N.N」「±0.0」（小数 1 桁）にする |
| U9044 | neo_eval_regress_check | 今回の点数と前回の点数（各 float 0〜1）で、今回が前回より 0.02 以上低ければ problems に「性能が下がった」、それ以外は ok |
| U9045 | neo_eval_sample_count_check | 評価の件数（int 0 以上）が 30 以上なら ok。未満は problems に「評価件数が少ない」 |
| U9046 | neo_eval_count_text | 評価の件数（int 0 以上）を「N 件」（3 桁区切り）にする |
| U9047 | neo_eval_metric_label_u9047 | 評価の指標（ppl・acc・bleu・rouge を「困惑度」「正解率」「BLEU」「ROUGE」）にする。他は ValueError |
| U9048 | neo_eval_ppl_text | 困惑度（float 0 より大きい）を「困惑度 N.N」（小数 1 桁）にする。0 以下は ValueError |
| U9049 | neo_eval_ppl_check | 困惑度（float 0 より大きい）が上限（float 1 以上）以下なら ok。超えたら problems に「困惑度が高い」 |
| U9050 | neo_bench_name_check | ベンチマーク名（str）が英小文字・数字・ハイフンだけで、1〜64 字なら ok。違えば problems に「名前の形式が違う」 |
| U9051 | neo_bench_tasks_check | 課題の一覧（list[str]）が空でなく、重複が無ければ ok。違えば problems に理由 |
| U9052 | neo_bench_tasks_count_text | 課題の数（int 0 以上）を「課題 N 件」にする |
| U9053 | neo_progress_percent_text | 進み（int 0〜総数、総数は int 1 以上）から「NN%」（整数、切捨て）にする |
| U9054 | neo_progress_bar_text_u9054 | 進みの割合（float 0〜1）と幅（int 1〜40）から、「#」と「-」の棒（幅の文字数）にする |
| U9055 | neo_eta_text_u9055 | 残りの秒（int 0 以上）を「約 N 分」（60 秒未満は「1 分未満」、1 時間以上は「約 N 時間 M 分」）にする |
| U9056 | neo_elapsed_text_u9056 | 経過の秒（int 0 以上）を「HH:MM:SS」（2 桁ずつ、ゼロ埋め）にする |
| U9057 | neo_notice_level_label | 通知の重要さ（info・warn・error を「情報」「注意」「エラー」）にする。他は ValueError |
| U9058 | neo_notice_text_u9058 | 通知の文（str、空でない）と重要さ（info・warn・error）から「[重要さ] 文」にする |
| U9059 | neo_error_hint_text | エラーの種類（memory・disk・network・gpu を「メモリ不足」「空き容量不足」「通信エラー」「GPU エラー」）にする。他は ValueError |
| U9060 | neo_error_retry_check | 再試行の回数（int 0 以上）が上限（int 1 以上）未満なら ok。上限に達したら problems に「再試行の上限に達した」 |
| U9061 | neo_retry_wait_text | 再試行の待ち秒（int 0 以上）を「N 秒後に再試行」にする |
| U9062 | neo_history_limit_check | 履歴の件数（int 0 以上）が上限（int 1 以上）以下なら ok。超えたら problems に「履歴が上限超過」 |
| U9063 | neo_history_title_text | 履歴の題名（str）の前後の空白を除き、40 字を超える分は「…」で切る。空は「無題」 |
| U9064 | neo_search_query_check | 検索語（str）が空でなく 200 字以下なら ok。違えば problems に「検索語が不正」 |
| U9065 | neo_search_hits_text | 件数（int 0 以上）を「N 件見つかった」、0 は「見つからなかった」にする |
| U9066 | neo_translate_pair_label | 翻訳の組（ja-en・en-ja を「日本語→英語」「英語→日本語」）にする。他は ValueError |
| U9067 | neo_translate_length_check | 翻訳元の長さ（int 0 以上、字）が上限（int 1 以上）以下なら ok。超えたら problems に「翻訳元が長すぎる」 |
| U9068 | neo_proofread_issue_text | 指摘の件数（int 0 以上）を「指摘 N 件」、0 は「指摘なし」にする |
| U9069 | neo_proofread_kind_label | 指摘の種類（spelling・grammar・style を「誤字」「文法」「文体」）にする。他は ValueError |
| U9070 | neo_summary_ratio_check | 要約の長さ（int 0 以上）と元の長さ（int 1 以上）の比が 0.05〜0.5 の範囲なら ok。外れたら problems に「要約の長さが範囲外」 |
| U9071 | neo_summary_ratio_text | 要約の比（float 0〜1）を「NN% に要約」（整数、四捨五入）にする |
| U9072 | neo_footnote_text | 補足の文（str、空でない）を「※ 文」にする。空は ValueError |
| U9073 | neo_footnote_count_check | 補足の件数（int 0 以上）が上限（int 1 以上）以下なら ok。超えたら problems に「補足が多すぎる」 |
| U9074 | neo_glossary_term_check | 用語（str）が空でなく 30 字以下なら ok。違えば problems に「用語が不正」 |
| U9075 | neo_glossary_entry_text | 用語（str、空でない）と説明（str、空でない）から「用語: 説明」にする。どちらかが空なら ValueError |
| U9076 | neo_style_guide_check | 文の長さ（int 0 以上、字）が上限（int 1 以上）以下なら ok。超えたら problems に「文が長い」 |
| U9077 | neo_style_tone_label | 文体（polite・plain を「です・ます調」「だ・である調」）にする。他は ValueError |
| U9078 | neo_chat_stream_chunk_text | 生成の断片（str）の数（int 0 以上）を「断片 N 個」にする |
| U9079 | neo_chat_cancel_text | 中止の状態（bool）を True なら「中止した」、False なら「続行中」にする。bool 以外は TypeError |
| U9080 | neo_chat_name_check | 会話の名前（str）が空でなく 60 字以下なら ok。違えば problems に「名前が不正」 |
| U9081 | neo_chat_pin_label | ピン留め（bool）を True なら「ピン留め中」、False なら「通常」にする。bool 以外は TypeError |
| U9082 | neo_chat_message_len_check | 発言の長さ（int 0 以上、字）が上限（int 1 以上）以下なら ok。超えたら problems に「発言が長すぎる」 |
| U9083 | neo_chat_export_name_text | 会話の書き出し名（str、空でない）と日付（str、YYYY-MM-DD）から「名前_日付」にする。形式が違えば ValueError |
| U9084 | neo_settings_key_check | 設定のキー（str）が英小文字・数字・アンダースコアだけで、先頭が英小文字、1〜64 字なら ok。違えば problems に「キーの形式が違う」 |
| U9085 | neo_settings_value_range_check | 設定の値（float）が下限・上限（各 float）の間（両端含む）なら ok。外れたら problems に「値が範囲外」。下限が上限より大きい時は ValueError |
| U9086 | neo_settings_reset_text | 初期化の対象の名前（str、空でない）から「名前を初期値に戻した」にする。空は ValueError |
| U9087 | neo_settings_diff_count_text | 設定の変更数（int 0 以上）を「N 件変更」、0 は「変更なし」にする |
| U9088 | neo_shortcut_key_check | 操作の割り当て（str）が空でなく、修飾キー（ctrl・shift・alt・meta）と英数字だけなら ok。違えば problems に「割り当てが不正」 |
| U9089 | neo_theme_mode_label | 配色（light・dark・system を「明るい」「暗い」「システムに合わせる」）にする。他は ValueError |
| U9090 | neo_font_scale_check | 文字の大きさ（float）が 0.8〜2.0 の範囲（両端含む）なら ok。外れたら problems に「文字の大きさが範囲外」 |

## 24. 第十八陣（U9091〜U9150）

> 目的: 時間帯・CPU・VRAM・RAM・温度の資源制御、チェックポイントの件数と容量、保存先の検査、Hugging Face のリポジトリ ID と版とトークン（表示は隠す）、ダウンロードの進み、モデルのカードと大きさ、データの行数・割合・重複・文字コード・項目の検査を支える関数を 60 件追加する。配線は別単位で行う。
> 名前の衝突: 下表で `_u91xx` などの接尾辞が付いた名前は、既存モジュールと衝突したため改名した。トークンは保存・記録・表示をしない（試験で確かめる）。

| ID | モジュール | 仕様 |
| --- | --- | --- |
| U9091 | neo_window_hour_check | 時間帯の開始・終了（int 0〜23）と現在の時（int 0〜23）から、窓の内なら ok。窓の外は problems に「学習の時間帯の外」。開始と終了が同じなら終日として ok |
| U9092 | neo_window_wrap_check | 開始（int 0〜23）と終了（int 0〜23）で、夜をまたぐ窓（開始＞終了）の時、現在の時が窓内なら ok。範囲外は ValueError |
| U9093 | neo_window_label_text_u9093 | 時間帯の開始と終了（各 int 0〜23）から「HH:00〜HH:00」を作る。範囲外は ValueError |
| U9094 | neo_cpu_share_check_u9094 | 使う CPU コア数（int 1 以上）が全体のコア数（int 1 以上）以下なら ok。超えたら problems に「コア数が多すぎる」 |
| U9095 | neo_cpu_reserve_text | 残すコア数（int 0 以上）から「N コアを空けておく」、0 は「全コアを使う」にする |
| U9096 | neo_cpu_priority_label | 実行の優先度（low・normal・high を「低」「通常」「高」）にする。他は ValueError |
| U9097 | neo_vram_reserve_check_u9097 | 残す VRAM（float 0 以上、GB）が全体（float 0 より大きい）以下なら ok。超えたら problems に「残す VRAM が多すぎる」 |
| U9098 | neo_ram_reserve_check | 残す RAM（float 0 以上、GB）が全体（float 0 より大きい）以下なら ok。超えたら problems に「残す RAM が多すぎる」 |
| U9099 | neo_offload_mode_label_u9099 | オフロードの方式（none・cpu・disk を「なし」「CPU へ退避」「ストレージへ退避」）にする。他は ValueError |
| U9100 | neo_offload_need_check | 必要な VRAM（float 0 以上）が空き VRAM（float 0 以上）より大きく、オフロードが none なら problems に「VRAM が足りない」、それ以外は ok |
| U9101 | neo_offload_cost_text | オフロード方式（none・cpu・disk）から、速さの目安を「速い」「やや遅い」「遅い」にする。他は ValueError |
| U9102 | neo_idle_yield_check | 他の作業が要求している（bool）時、学習が譲るなら ok。譲らない設定（bool）で要求中なら problems に「他の作業と資源を争う」。bool 以外は TypeError |
| U9103 | neo_idle_yield_text | 譲る（bool）を True なら「他の作業を優先」、False なら「学習を優先」にする。bool 以外は TypeError |
| U9104 | neo_throttle_ratio_check | 使う割合（float 0.05〜1.0）が範囲内なら ok。外れたら problems に「使う割合が範囲外」 |
| U9105 | neo_throttle_ratio_text | 使う割合（float 0〜1）を「NN% まで使う」（整数、四捨五入）にする |
| U9106 | neo_thermal_limit_check | 温度（float）が上限（float）未満なら ok。上限以上なら problems に「温度が高い」。NaN は ValueError |
| U9107 | neo_thermal_pause_text | 上限（float）と現在の温度（float）から、上限以上なら「温度が高いので一時停止」、超えていなければ「温度は正常」にする |
| U9108 | neo_checkpoint_size_check | チェックポイント 1 件の大きさ（int 0 以上、バイト）と件数上限（int 1 以上）から、合計が上限（int 0 以上、バイト）以下なら ok。超えたら problems に「保存の合計が上限を超える」 |
| U9109 | neo_checkpoint_total_text | チェックポイントの合計（int 0 以上、バイト）を「N.N GB」（小数 1 桁、1024 倍基準）にする |
| U9110 | neo_checkpoint_keep_policy_label | 保存の方針（latest・best・every を「最新のみ」「最良のみ」「定期的に」）にする。他は ValueError |
| U9111 | neo_checkpoint_interval_check | 保存の間隔（int 1 以上、ステップ）が、総ステップ（int 1 以上）以下なら ok。超えたら problems に「保存間隔が長すぎる」 |
| U9112 | neo_checkpoint_name_text_u9112 | チェックポイント名（str、空でない）と step（int 0 以上）から「名前-step00000000」（8 桁ゼロ埋め）を作る |
| U9113 | neo_resume_point_check | 再開の step（int 0 以上）が総 step（int 1 以上）未満なら ok。以上なら problems に「再開位置が終わりを超える」 |
| U9114 | neo_resume_remaining_text | 残りの step（int 0 以上）を「残り N ステップ」、0 は「完了」にする |
| U9115 | neo_storage_free_check_u9115 | 空き容量（int 0 以上、バイト）が必要量（int 0 以上、バイト）以上なら ok。足りなければ problems に「容量が足りない」 |
| U9116 | neo_storage_margin_text | 空き容量（int 0 以上）と必要量（int 0 以上）から、余裕の量を「余り N.N GB」（負なら「不足 N.N GB」）にする |
| U9117 | neo_path_ascii_check | 保存先の名前（str）が英数字・ハイフン・アンダースコア・ドット・スラッシュだけで、空でなく 260 字以下なら ok。違えば problems に「保存先の名前が不正」 |
| U9118 | neo_path_traversal_check | 保存先の相対パス（str）に「..」の要素が含まれず、先頭が「/」でなければ ok。違えば problems に「パスが外へ出る」 |
| U9119 | neo_hf_repo_id_check | Hugging Face のリポジトリ ID（str）が「所有者/名前」の形（英数字・ハイフン・アンダースコア・ドット）で、各部が 1 字以上なら ok。違えば problems に「リポジトリ ID の形式が違う」 |
| U9120 | neo_hf_revision_check | 版（str）が英数字・ハイフン・アンダースコア・ドット・スラッシュだけで、空でなく 100 字以下なら ok。違えば problems に「版の形式が違う」 |
| U9121 | neo_hf_token_mask_text | トークン（str）を「hf_****末尾4字」の形に隠す。4 字以下なら「****」だけを返す。空は ValueError |
| U9122 | neo_hf_token_shape_check_u9122 | トークン（str）が「hf_」で始まり、英数字だけの 20 字以上なら ok。違えば problems に「トークンの形式が違う」。表示や記録はしない |
| U9123 | neo_download_progress_text_u9123 | 受信済みの大きさ（int 0 以上）と全体（int 1 以上、バイト）から「NN.N%（N.N MB / N.N MB）」にする。受信が全体を超えたら ValueError |
| U9124 | neo_download_speed_text | 速さ（float 0 以上、バイト毎秒）を「N.N MB/s」（小数 1 桁、1024 倍基準）にする |
| U9125 | neo_download_resume_check | 途中まで受信済みの大きさ（int 0 以上）が全体（int 1 以上）未満なら ok（続きから再開できる）。以上なら problems に「既に全部受信済み」 |
| U9126 | neo_model_name_check_u9126 | モデル名（str）が英数字・ハイフン・アンダースコア・ドットだけで、1〜80 字なら ok。違えば problems に「モデル名が不正」 |
| U9127 | neo_model_version_text | 版（int 1 以上）から「v版番号」（例: v3）にする。0 以下は ValueError |
| U9128 | neo_model_card_field_check | カードの項目（str）が空でなく、200 字以下なら ok。違えば problems に「項目が不正」 |
| U9129 | neo_model_license_check | ライセンス（str）が空でなく、一覧（apache-2.0・mit・cc-by-4.0・other）のどれかなら ok。違えば problems に「ライセンスが不明」 |
| U9130 | neo_model_size_label | モデルの大きさ（int 0 以上、バイト）を「N.N MB」か「N.N GB」（1 GB 以上）にする |
| U9131 | neo_model_param_text | パラメータ数（int 1 以上）を「N.N M」（100 万単位）か「N.N B」（10 億単位）にする |
| U9132 | neo_model_param_check | パラメータ数（int 1 以上）が上限（int 1 以上）以下なら ok。超えたら problems に「パラメータ数が多すぎる」 |
| U9133 | neo_model_export_name_text | モデル名（str、空でない）と形式（gguf・ollama・openai を書き出し名の接尾辞に変換）から「名前.gguf」等の名前を作る。他は ValueError |
| U9134 | neo_data_line_count_text | 行数（int 0 以上）を「N 行」（3 桁区切り）にする |
| U9135 | neo_data_split_check | 学習・検証・試験の割合（各 float 0 以上）の合計が 1.0（誤差 1e-6 まで）なら ok。違えば problems に「割合の合計が 1 ではない」 |
| U9136 | neo_data_split_count_text | 総数（int 0 以上）と割合（float 0〜1）から、その割合の件数（四捨五入の int）を返す |
| U9137 | neo_data_dup_check | 重複率（float 0〜1）が上限（float 0〜1）以下なら ok。超えたら problems に「重複が多い」 |
| U9138 | neo_data_empty_check | 空の行数（int 0 以上）が 0 なら ok。1 以上なら problems に「空の行がある」 |
| U9139 | neo_data_long_row_check | 長すぎる行の数（int 0 以上）が上限（int 0 以上）以下なら ok。超えたら problems に「長すぎる行が多い」 |
| U9140 | neo_data_format_label | データの形式（jsonl・csv・txt・md を「JSON Lines」「CSV」「テキスト」「Markdown」）にする。他は ValueError |
| U9141 | neo_data_encoding_check | 文字コード（utf-8・utf-8-sig のどちらか）なら ok。他は problems に「文字コードが未対応」 |
| U9142 | neo_data_schema_check | 項目名の一覧（list[str]）が空でなく、重複が無ければ ok。違えば problems に理由 |
| U9143 | neo_data_tokens_mean_text | 平均トークン数（float 0 以上）を「平均 N.N トークン」にする |
| U9144 | neo_data_lang_label | 言語の符号（ja・en・mixed を「日本語」「英語」「混在」）にする。他は ValueError |
| U9145 | neo_data_contract_version_check | データ契約の版（str）が「数字.数字」の形なら ok。違えば problems に「契約の版が不正」 |
| U9146 | neo_data_sample_text | 見本の件数（int 0 以上）を「見本 N 件」にする。0 は「見本なし」 |
| U9147 | neo_data_sample_check | 見本の件数（int 0 以上）が 1 以上なら ok。0 なら problems に「見本がない」 |
| U9148 | neo_data_cleaned_count_text | 取り除いた件数（int 0 以上）と元の件数（int 1 以上）から「N 件（N.N%）を除外」にする。取り除きが元を超えたら ValueError |
| U9149 | neo_data_ratio_pct_text | 割合（float 0〜1）を「N.N%」（小数 1 桁）にする |
| U9150 | neo_data_ok_summary_text | 件数（int 0 以上）と問題数（int 0 以上）から、問題 0 なら「問題なし（N 件）」、1 以上なら「問題 N 件（N 件）」にする。問題が件数を超えたら ValueError |

## 25. 第十九陣（U9151〜U9210）

> 目的: 添付・再生成・編集・コードブロック・生成の速さと文脈・温度などの設定、利用の方式と資源の共存、会話の管理と書き出しの個人情報の確認、エージェントの道具・手数・予算・範囲・記憶・計画・引き継ぎを支える関数を 60 件追加する。配線は別単位で行う。
> 名前の衝突: 下表で `_u92xx` などの接尾辞が付いた名前は、既存モジュールと衝突したため改名した。

| ID | モジュール | 仕様 |
| --- | --- | --- |
| U9151 | neo_chat_image_attach_check | 添付画像の大きさ（int 0 以上、バイト）が上限（int 1 以上）以下なら ok。超えたら problems に「画像が大きすぎる」 |
| U9152 | neo_chat_image_type_check | 画像の種類（str）が png・jpg・webp・gif のどれかなら ok。違えば problems に「画像の種類が未対応」 |
| U9153 | neo_chat_image_count_check | 添付の枚数（int 0 以上）が上限（int 1 以上）以下なら ok。超えたら problems に「添付が多すぎる」 |
| U9154 | neo_chat_image_size_text | 画像の大きさ（int 0 以上、バイト）を「N.N KB」か「N.N MB」（1 MB 以上）にする |
| U9155 | neo_chat_regen_label | 再生成の方式（same・vary・longer を「同じ条件で」「少し変えて」「長めに」）にする。他は ValueError |
| U9156 | neo_chat_edit_check | 編集後の発言（str）が空でなく、元の発言と同じでなければ ok。空は problems に「空の発言」、同じは「変更がない」 |
| U9157 | neo_chat_edit_diff_text | 元の字数（int 0 以上）と編集後の字数（int 0 以上）から「+N 字」「-N 字」「変更なし」にする |
| U9158 | neo_chat_copy_label | コピーの対象（message・code・table を「発言」「コード」「表」）にする。他は ValueError |
| U9159 | neo_chat_code_fence_check | コードブロックの「```」の数（int 0 以上）が偶数なら ok。奇数なら problems に「コードブロックが閉じていない」 |
| U9160 | neo_chat_code_lang_label | コードの言語名（str）が空なら「不明」、英数字・記号 16 字以下なら小文字にして返す。他は ValueError |
| U9161 | neo_chat_markdown_heading_check | 見出しの段（int 1〜6）なら ok。外れたら problems に「見出しの段が範囲外」 |
| U9162 | neo_chat_markdown_list_count_text | 箇条書きの件数（int 0 以上）を「N 項目」にする。0 は「項目なし」 |
| U9163 | neo_chat_stop_label | 停止の状態（running・stopped・done を「生成中」「停止した」「完了」）にする。他は ValueError |
| U9164 | neo_chat_tokens_per_sec_text | 生成の速さ（float 0 以上、トークン毎秒）を「N.N tok/s」（小数 1 桁）にする |
| U9165 | neo_chat_tokens_per_sec_check | 生成の速さ（float 0 以上）が下限（float 0 以上）以上なら ok。未満なら problems に「生成が遅い」 |
| U9166 | neo_chat_context_fill_text | 使った文脈の長さ（int 0 以上）と上限（int 1 以上）から「N% 使用」（整数、切捨て）にする。使用が上限を超えたら ValueError |
| U9167 | neo_chat_context_fill_check | 使った文脈の割合（float 0〜1）が上限（float 0〜1）以下なら ok。超えたら problems に「文脈がほぼ満杯」 |
| U9168 | neo_chat_trim_count_text | 文脈から省いた発言の件数（int 0 以上）を「古い N 件を省いた」、0 は「省いていない」にする |
| U9169 | neo_chat_system_prompt_check | システムの指示（str）が 4000 字以下なら ok。超えたら problems に「指示が長すぎる」 |
| U9170 | neo_chat_temperature_check | 温度（float）が 0.0〜2.0（両端含む）なら ok。外れたら problems に「温度が範囲外」。NaN は ValueError |
| U9171 | neo_chat_temperature_label | 温度（float 0.0〜2.0）を「正確（0.0〜0.4）」「ふつう（0.5〜1.0）」「自由（1.1〜2.0）」にする。範囲外は ValueError |
| U9172 | neo_chat_top_p_check | top_p（float）が 0 より大きく 1 以下なら ok。外れたら problems に「top_p が範囲外」 |
| U9173 | neo_chat_max_tokens_check | 生成の上限（int 1 以上）が上限（int 1 以上）以下なら ok。超えたら problems に「生成の上限が大きすぎる」 |
| U9174 | neo_chat_seed_text | 乱数の種（int 0 以上）を「種 N」、None は「種なし」にする。負は ValueError |
| U9175 | neo_chat_stream_speed_mode_label | 表示の速さ（instant・smooth・slow を「即時」「なめらか」「ゆっくり」）にする。他は ValueError |
| U9176 | neo_chat_stream_delay_ms_check | 表示の間隔（int 0〜500、ミリ秒）なら ok。外れたら problems に「間隔が範囲外」 |
| U9177 | neo_chat_mode_label | 利用の方式（light・balanced・full を「軽量」「標準」「全力」）にする。他は ValueError |
| U9178 | neo_chat_mode_cores_check | 方式と使うコア数（int 1 以上）から、light は 2 以下、balanced は全体の半分以下、full は全体以下なら ok。外れたら problems に理由 |
| U9179 | neo_chat_mode_yield_check | 方式と学習の要求（bool）から、学習が要求中で full なら problems に「学習と争う」、それ以外は ok。bool 以外は TypeError |
| U9180 | neo_chat_offload_hint_text | 空き VRAM（float 0 以上、GB）と必要 VRAM（float 0 以上、GB）から、足りれば「VRAM 内で動く」、足りなければ「一部を CPU へ退避」にする |
| U9181 | neo_chat_keep_alive_text | 保持の秒（int 0 以上）を「N 分間保持」（60 秒未満は「すぐ解放」）にする |
| U9182 | neo_chat_keep_alive_check | 保持の秒（int 0 以上）が上限（int 0 以上）以下なら ok。超えたら problems に「保持が長すぎる」 |
| U9183 | neo_chat_unload_reason_label | 解放の理由（idle・memory・manual を「しばらく使っていない」「メモリ不足」「手動」）にする。他は ValueError |
| U9184 | neo_chat_session_name_check | 会話の名前（str）が空でなく 80 字以下なら ok。違えば problems に「名前が不正」 |
| U9185 | neo_chat_session_count_text | 会話の件数（int 0 以上）を「N 件の会話」、0 は「会話なし」にする |
| U9186 | neo_chat_session_limit_check | 会話の件数（int 0 以上）が上限（int 1 以上）以下なら ok。超えたら problems に「会話が多すぎる」 |
| U9187 | neo_chat_search_hit_text | 会話検索の件数（int 0 以上）と語（str、空でない）から「「語」は N 件」、0 は「「語」は見つからない」にする |
| U9188 | neo_chat_export_format_label | 書き出しの形式（md・txt・json を「Markdown」「テキスト」「JSON」）にする。他は ValueError |
| U9189 | neo_chat_import_format_check | 取り込みの形式（md・txt・json のどれか）なら ok。違えば problems に「取り込めない形式」 |
| U9190 | neo_chat_share_guard_check | 書き出しに含まれる発言の数（int 0 以上）と個人情報の疑い（bool）から、疑いが True なら problems に「個人情報を含むおそれ」、それ以外は ok。bool 以外は TypeError |
| U9191 | neo_agent_tool_count_check | エージェントの道具の数（int 0 以上）が上限（int 1 以上）以下なら ok。超えたら problems に「道具が多すぎる」 |
| U9192 | neo_agent_tool_name_check | 道具の名前（str）が英小文字・数字・アンダースコアだけで、先頭が英小文字、1〜40 字なら ok。違えば problems に「道具の名前が不正」 |
| U9193 | neo_agent_step_limit_check_u9193 | 実行の手数（int 0 以上）が上限（int 1 以上）未満なら ok。上限に達したら problems に「手数の上限に達した」 |
| U9194 | neo_agent_step_text | 手数（int 0 以上）と上限（int 1 以上）から「N/M 手目」にする。手数が上限を超えたら ValueError |
| U9195 | neo_agent_timeout_check | 道具の実行の秒（float 0 より大きい）が上限（float 0 より大きい）以下なら ok。超えたら problems に「実行時間が長すぎる」 |
| U9196 | neo_agent_status_label | 状態（idle・running・waiting・done・failed を「待機」「実行中」「確認待ち」「完了」「失敗」）にする。他は ValueError |
| U9197 | neo_agent_confirm_needed_check | 取り消せない操作か（bool）と承認の有無（bool）から、取り消せず未承認なら problems に「承認が必要」、それ以外は ok。bool 以外は TypeError |
| U9198 | neo_agent_log_line_text | その日の秒（int 0〜86399）と文（str、空でない）から「HH:MM:SS 文」にする |
| U9199 | neo_agent_log_size_check | 記録の行数（int 0 以上）が上限（int 1 以上）以下なら ok。超えたら problems に「記録が多すぎる」 |
| U9200 | neo_agent_plan_step_count_text | 計画の段階数（int 0 以上）を「N 段階」にする。0 は「計画なし」 |
| U9201 | neo_agent_plan_progress_text | 完了の段階数（int 0 以上）と全体（int 1 以上）から「N/M 段階 完了」にする。完了が全体を超えたら ValueError |
| U9202 | neo_agent_retry_check | 再試行の回数（int 0 以上）が上限（int 0 以上）未満なら ok。上限に達したら problems に「再試行の上限」 |
| U9203 | neo_agent_cost_guard_check | 見込みの費用（float 0 以上）が上限（float 0 以上）以下なら ok。超えたら problems に「見込みの費用が上限超え」。NaN は ValueError |
| U9204 | neo_agent_budget_text | 残りの予算（float 0 以上）を「残り N.N」（小数 2 桁）にする |
| U9205 | neo_agent_scope_check | 操作の対象（str）が許可の一覧（list[str]）に含まれれば ok。含まれなければ problems に「範囲外の対象」 |
| U9206 | neo_agent_scope_list_check | 許可の一覧（list[str]）が空でなく、重複が無ければ ok。違えば problems に理由 |
| U9207 | neo_agent_memory_key_check | 記憶の鍵（str）が英小文字・数字・アンダースコアだけで、1〜64 字なら ok。違えば problems に「記憶の鍵が不正」 |
| U9208 | neo_agent_memory_count_text | 記憶の件数（int 0 以上）を「記憶 N 件」にする |
| U9209 | neo_agent_memory_limit_check | 記憶の件数（int 0 以上）が上限（int 1 以上）以下なら ok。超えたら problems に「記憶が多すぎる」 |
| U9210 | neo_agent_handoff_text | 引き継ぎの要約（str、空でない）と段階（int 0 以上）から「段階 N で引き継ぎ: 要約」にする。要約が空なら ValueError |

## 12. 第二十陣（U9211〜U9270、60 件）

> 目的: 会話・画像・エージェントの表示と上限を支える純粋関数を 60 件追加する。画面・CLI・学習ループへの配線は別の単位で行う。

| ID | モジュール | 仕様 |
| --- | --- | --- |
| U9211 | neo_chat_reply_length_label | 返答の長さ（str）を short・normal・long の表示名に変える。他の値は ValueError |
| U9212 | neo_chat_reply_length_check | 返答の長さ（str）が short・normal・long のいずれかなら ok。他は problems に入れる |
| U9213 | neo_chat_font_size_text | 文字の大きさ（int、10〜28）を「文字 N 点」にする。範囲外は ValueError |
| U9214 | neo_chat_font_size_check | 文字の大きさ（int）が 10〜28 なら ok。範囲外は problems に入れる。bool は TypeError |
| U9215 | neo_chat_theme_label | 画面の配色（str: light・dark・system）を表示名に変える。他の値は ValueError |
| U9216 | neo_chat_theme_check | 画面の配色（str）が light・dark・system なら ok。他は problems に入れる |
| U9217 | neo_chat_bubble_width_text | 吹き出しの幅（int、40〜100、%）を「幅 N%」にする。範囲外は ValueError |
| U9218 | neo_chat_bubble_width_check | 吹き出しの幅（int）が 40〜100 なら ok。範囲外は problems に入れる |
| U9219 | neo_chat_newline_check | 入力の改行（str）が 1000 文字以下なら ok。超えたら problems。None は TypeError |
| U9220 | neo_chat_empty_input_check | 入力文（str）が空白だけなら problems に「空の入力」を入れる。空でなければ ok |
| U9221 | neo_chat_copy_format_label | コピーの形式（str: plain・markdown・code）を表示名に変える。他は ValueError |
| U9222 | neo_chat_copy_format_check | コピーの形式（str）が plain・markdown・code なら ok。他は problems に入れる |
| U9223 | neo_chat_auto_scroll_label | 自動で下まで送る設定（bool）を「有効」「無効」の表示名に変える。非 bool は TypeError |
| U9224 | neo_chat_timestamp_text | 時刻（int、0 以上の秒）を「HH:MM」の文字列にする。0 未満は ValueError。86400 以上は秒を 86400 で割った余りで求める |
| U9225 | neo_chat_unread_count_text | 未読の数（int 0 以上）を「未読 N 件」にする。0 のときは「未読なし」 |
| U9226 | neo_chat_unread_count_check | 未読の数（int）が 0 以上 999 以下なら ok。超えたら problems に入れる |
| U9227 | neo_chat_message_id_text | メッセージ番号（int 1 以上）を「#000001」の 6 桁の文字列にする。桁が超えたら ValueError |
| U9228 | neo_chat_message_id_check | メッセージ番号（int）が 1 以上 999999 以下なら ok。範囲外は problems に入れる |
| U9229 | neo_chat_role_label_u9229 | 発言者（str: user・assistant・system）を表示名（あなた・アシスタント・システム）に変える。他は ValueError |
| U9230 | neo_chat_role_check | 発言者（str）が user・assistant・system なら ok。他は problems に入れる |
| U9231 | neo_chat_attachment_name_check | 添付の名前（str）が空でなく、255 文字以下なら ok。空または超えたら problems に入れる |
| U9232 | neo_chat_attachment_name_text | 添付の名前（str）から前後の空白を取り、長すぎる時は末尾を「…」にして 40 文字以内にする |
| U9233 | neo_chat_attachment_kind_label | 添付の種類（str: image・text・audio）を表示名に変える。他は ValueError |
| U9234 | neo_chat_attachment_kind_check | 添付の種類（str）が image・text・audio なら ok。他は problems に入れる |
| U9235 | neo_chat_audio_length_text | 音声の長さ（float 0 以上、秒）を「m:ss」の文字列にする。負は ValueError |
| U9236 | neo_chat_audio_length_check | 音声の長さ（float）が 0 より大きく 600 以下なら ok。範囲外は problems に入れる |
| U9237 | neo_chat_draft_save_check | 下書きの文字数（int 0 以上）が保存の上限（int 1 以上）以下なら ok。超えたら problems に入れる |
| U9238 | neo_chat_draft_save_text | 下書きの文字数（int 0 以上）を「下書き N 文字」にする。0 のときは「下書きなし」 |
| U9239 | neo_chat_export_name_text_u9239 | 書き出しの名前（str、空でない）に日付（str、YYYY-MM-DD）を付け「名前_日付」にする。日付の形式が違えば ValueError |
| U9240 | neo_chat_export_name_check | 書き出しの名前（str）が空でなく、禁止文字（/ \ : * ? " < > |）を含まないなら ok。含むなら problems に入れる |
| U9241 | neo_agent_step_name_text | 実行の手順名（str、空でない）を「手順: 名前」にする。空白だけなら ValueError |
| U9242 | neo_agent_step_name_check | 実行の手順名（str）が空でなく 60 文字以下なら ok。超えたら problems に入れる |
| U9243 | neo_agent_step_state_label | 手順の状態（str: waiting・running・done・failed）を表示名に変える。他は ValueError |
| U9244 | neo_agent_step_state_check | 手順の状態（str）が waiting・running・done・failed なら ok。他は problems に入れる |
| U9245 | neo_agent_step_order_check | 手順の番号の並び（list of int）が 1 から始まる連番なら ok。外れたら problems に入れる。空の並びは ok |
| U9246 | neo_agent_step_order_text | 手順の数（int 0 以上）を「手順 N 件」にする。0 のときは「手順なし」 |
| U9247 | neo_agent_input_size_check | 手順の入力（str）の長さが 4000 文字以下なら ok。超えたら problems に入れる。None は TypeError |
| U9248 | neo_agent_input_size_text | 手順の入力（str）の長さを「入力 N 文字」にする。空の入力は「入力なし」 |
| U9249 | neo_agent_output_size_check | 手順の出力（str）の長さが 8000 文字以下なら ok。超えたら problems に入れる |
| U9250 | neo_agent_output_size_text | 手順の出力（str）の長さを「出力 N 文字」にする。空の出力は「出力なし」 |
| U9251 | neo_agent_error_label | 手順の失敗の種類（str: timeout・tool_error・policy・unknown）を表示名に変える。他は ValueError |
| U9252 | neo_agent_error_check | 手順の失敗の種類（str）が timeout・tool_error・policy・unknown なら ok。他は problems に入れる |
| U9253 | neo_agent_retry_count_text | 再試行の回数（int 0 以上）を「再試行 N 回」にする。0 のときは「再試行なし」 |
| U9254 | neo_agent_retry_count_check | 再試行の回数（int）が 0 以上 5 以下なら ok。超えたら problems に入れる |
| U9255 | neo_agent_backoff_ms_check | 待ち時間（int、ミリ秒）が 0 以上 60000 以下なら ok。範囲外は problems に入れる |
| U9256 | neo_agent_backoff_ms_text | 待ち時間（int、ミリ秒）を「N 秒」にする。小数第 1 位で四捨五入し、0 未満は ValueError |
| U9257 | neo_agent_tool_arg_count_check | 道具の引数の数（int 0 以上）が上限（int 1 以上）以下なら ok。超えたら problems に入れる |
| U9258 | neo_agent_tool_arg_count_text | 道具の引数の数（int 0 以上）を「引数 N 個」にする。0 のときは「引数なし」 |
| U9259 | neo_agent_result_format_label | 結果の形式（str: text・json・list）を表示名に変える。他は ValueError |
| U9260 | neo_agent_result_format_check | 結果の形式（str）が text・json・list なら ok。他は problems に入れる |
| U9261 | neo_agent_trace_line_text | 記録の 1 行（str、空でない）を「[記録] 本文」にする。空白だけなら ValueError |
| U9262 | neo_agent_trace_line_check | 記録の 1 行（str）が空でなく、2000 文字以下なら ok。超えたら problems に入れる |
| U9263 | neo_agent_trace_count_text | 記録の件数（int 0 以上）を「記録 N 件」にする。0 のときは「記録なし」 |
| U9264 | neo_agent_trace_count_check | 記録の件数（int）が 0 以上 10000 以下なら ok。超えたら problems に入れる |
| U9265 | neo_agent_done_ratio_text | 完了した手順（int 0 以上）と全体（int 1 以上）から「完了 N%」を求め、整数に四捨五入して表示する。完了が全体を超えたら ValueError |
| U9266 | neo_agent_done_ratio_check | 完了した手順（int）が全体（int 1 以上）以下なら ok。超えたら problems に入れる |
| U9267 | neo_agent_pause_label | 一時停止の理由（str: user・budget・error・none）を表示名に変える。他は ValueError |
| U9268 | neo_agent_pause_check | 一時停止の理由（str）が user・budget・error・none なら ok。他は problems に入れる |
| U9269 | neo_agent_resume_text | 再開の段階（int 0 以上）を「段階 N から再開」にする。負は ValueError |
| U9270 | neo_agent_resume_check | 再開の段階（int）が、全体の手順数（int 0 以上）未満なら ok。以上なら problems に入れる |

## 13. 第二十一陣（U9271〜U9340、70 件）

> 目的: 会話・画像生成・エージェントの表示と上限を支える純粋関数を 70 件追加する。画面・CLI・学習ループへの配線は別の単位で行う。

| ID | モジュール | 仕様 |
| --- | --- | --- |
| U9271 | neo_chat_stop_button_label | 生成の停止ボタン（str: idle・running・stopping）を「待機」「生成中」「停止中」に変える。他は ValueError |
| U9272 | neo_chat_stop_state_check | 生成の状態（str）が idle・running・stopping のいずれかなら ok。他は problems に入れる |
| U9273 | neo_chat_regen_count_text | 再生成の回数（int 0 以上）を「再生成 N 回」にする。0 のときは「再生成なし」 |
| U9274 | neo_chat_regen_count_check | 再生成の回数（int）が 0 以上 20 以下なら ok。超えたら problems に入れる |
| U9275 | neo_chat_edit_state_label | 編集の状態（str: none・editing・saved）を表示名に変える。他は ValueError |
| U9276 | neo_chat_edit_state_check | 編集の状態（str）が none・editing・saved のいずれかなら ok。他は problems に入れる |
| U9277 | neo_chat_code_block_count_text | コードブロックの数（int 0 以上）を「コード N 個」にする。0 のときは「コードなし」 |
| U9278 | neo_chat_code_block_lang_check | コードブロックの言語名（str）が空でなく、32 文字以下で英数字・+・#・-・_ だけなら ok。他は problems に入れる |
| U9279 | neo_chat_code_copy_label | コードブロックの言語名（str）を表示名に変える。空の時は「テキスト」。範囲外の文字は ValueError |
| U9280 | neo_chat_speed_tps_text | 生成の速さ（float 0 より大きい、トークン毎秒）を「N.N トークン/秒」にする。0 以下は ValueError |
| U9281 | neo_chat_speed_tps_check | 生成の速さ（float）が 0.1 以上 1000 以下なら ok。範囲外は problems に入れる。int は TypeError |
| U9282 | neo_chat_ttft_ms_text | 最初の応答までの時間（int、ミリ秒、0 以上）を「N.N 秒」にする。小数第 1 位で四捨五入する |
| U9283 | neo_chat_ttft_ms_check | 最初の応答までの時間（int）が 0 以上 120000 以下なら ok。超えたら problems に入れる |
| U9284 | neo_chat_context_used_text | 使った文脈（int 0 以上）と上限（int 1 以上）から「文脈 N%」を整数に四捨五入して表示する。使用が上限を超えたら ValueError |
| U9285 | neo_chat_context_used_check | 使った文脈（int）が上限（int 1 以上）以下なら ok。超えたら problems に入れる |
| U9286 | neo_chat_history_count_text | 会話の履歴の件数（int 0 以上）を「履歴 N 件」にする。0 のときは「履歴なし」 |
| U9287 | neo_chat_history_count_check | 会話の履歴の件数（int）が 0 以上 5000 以下なら ok。超えたら problems に入れる |
| U9288 | neo_chat_pin_label_u9288 | ピン留めの状態（bool）を「ピン留め」「通常」に変える。非 bool は TypeError |
| U9289 | neo_chat_pin_count_check | ピン留めの件数（int 0 以上）が上限（int 1 以上）以下なら ok。超えたら problems に入れる |
| U9290 | neo_chat_folder_name_check | フォルダ名（str）が空でなく、64 文字以下なら ok。空や超えた時は problems に入れる |
| U9291 | neo_chat_folder_name_text | フォルダ名（str）から前後の空白を取り、空なら ValueError。64 文字を超える時は末尾を「…」にして 64 文字以内にする |
| U9292 | neo_chat_search_query_check | 検索語（str）が空白だけでなく、200 文字以下なら ok。空白だけや超えた時は problems に入れる |
| U9293 | neo_chat_search_query_text | 検索語（str）を前後の空白を取って「検索: 語」にする。空白だけなら ValueError |
| U9294 | neo_chat_search_scope_label | 検索の範囲（str: all・this_chat・this_folder）を表示名に変える。他は ValueError |
| U9295 | neo_chat_search_scope_check | 検索の範囲（str）が all・this_chat・this_folder のいずれかなら ok。他は problems に入れる |
| U9296 | neo_chat_reaction_label | 反応（str: good・bad・none）を表示名（良い・悪い・なし）に変える。他は ValueError |
| U9297 | neo_chat_reaction_check | 反応（str）が good・bad・none のいずれかなら ok。他は problems に入れる |
| U9298 | neo_chat_share_expiry_text | 共有の期限（int、日、1〜30）を「N 日後まで」にする。範囲外は ValueError |
| U9299 | neo_chat_share_expiry_check | 共有の期限（int）が 1 以上 30 以下なら ok。範囲外は problems に入れる |
| U9300 | neo_chat_voice_speed_check | 読み上げの速さ（float）が 0.5 以上 2.0 以下なら ok。範囲外は problems に入れる。int は TypeError |
| U9301 | neo_chat_voice_speed_text | 読み上げの速さ（float）を「N.N 倍速」にする。範囲外は ValueError |
| U9302 | neo_chat_mic_state_label | マイクの状態（str: off・listening・muted）を表示名に変える。他は ValueError |
| U9303 | neo_chat_mic_state_check | マイクの状態（str）が off・listening・muted のいずれかなら ok。他は problems に入れる |
| U9304 | neo_chat_notify_label | 通知の設定（str: all・mentions・none）を表示名に変える。他は ValueError |
| U9305 | neo_chat_notify_check | 通知の設定（str）が all・mentions・none のいずれかなら ok。他は problems に入れる |
| U9306 | neo_chat_quiet_hours_check | 静かな時間の開始・終了（int 0〜23、時）が、0 以上 23 以下の範囲なら ok。範囲外は problems に入れる |
| U9307 | neo_chat_quiet_hours_text | 静かな時間の開始・終了（int 0〜23、時）を「HH時〜HH時」にする。範囲外は ValueError |
| U9308 | neo_chat_language_code_check | 表示の言語（str）が ja・en・zh・ko・fr・de・es のいずれかなら ok。他は problems に入れる |
| U9309 | neo_chat_language_label | 表示の言語（str）を表示名（日本語・英語・中国語・韓国語・フランス語・ドイツ語・スペイン語）に変える。他は ValueError |
| U9310 | neo_chat_keyboard_shortcut_check | ショートカット（str）が空でなく、32 文字以下なら ok。空や超えた時は problems に入れる |
| U9311 | neo_chat_keyboard_shortcut_text | ショートカット（str）を前後の空白を取って「キー: 名前」にする。空白だけなら ValueError |
| U9312 | neo_chat_image_resolution_check | 画像の解像度（int の幅・高さ）が、どちらも 1 以上 8192 以下なら ok。範囲外は problems に入れる |
| U9313 | neo_chat_image_resolution_text | 画像の解像度（int の幅・高さ）を「幅×高さ」の文字列にする。0 以下は ValueError |
| U9314 | neo_chat_image_quality_label | 画像の品質（str: low・medium・high）を表示名に変える。他は ValueError |
| U9315 | neo_chat_image_quality_check | 画像の品質（str）が low・medium・high のいずれかなら ok。他は problems に入れる |
| U9316 | neo_chat_image_count_text | 生成した画像の件数（int 0 以上）を「画像 N 枚」にする。0 のときは「画像なし」 |
| U9317 | neo_chat_image_count_check_u9317 | 生成した画像の件数（int）が 0 以上 16 以下なら ok。超えたら problems に入れる |
| U9318 | neo_chat_image_seed_check | 画像の種（int 0 以上 2^32 − 1 以下）なら ok。範囲外は problems に入れる。None は TypeError |
| U9319 | neo_chat_image_seed_text | 画像の種（int 0 以上）を「種 N」にする。負は ValueError |
| U9320 | neo_chat_image_steps_check | 画像の手数（int）が 1 以上 150 以下なら ok。範囲外は problems に入れる |
| U9321 | neo_chat_image_steps_text | 画像の手数（int）を「手数 N」にする。範囲外は ValueError |
| U9322 | neo_chat_image_guidance_check | 画像の指示の強さ（float）が 1.0 以上 20.0 以下なら ok。範囲外は problems に入れる |
| U9323 | neo_chat_image_guidance_text | 画像の指示の強さ（float）を「強さ N.N」にする。範囲外は ValueError |
| U9324 | neo_chat_image_negative_check | 否定の指示（str）が 1000 文字以下なら ok。超えたら problems に入れる |
| U9325 | neo_chat_image_negative_text | 否定の指示（str）が空なら「否定なし」、空でなければ先頭 40 文字を「否定: 文字」にする |
| U9326 | neo_chat_image_aspect_label | 画像の縦横比（str: 1:1・4:3・16:9・3:4・9:16）を表示名に変える。他は ValueError |
| U9327 | neo_chat_image_aspect_check | 画像の縦横比（str）が 1:1・4:3・16:9・3:4・9:16 のいずれかなら ok。他は problems に入れる |
| U9328 | neo_chat_image_batch_check | 一度に作る画像の件数（int）が 1 以上 4 以下なら ok。範囲外は problems に入れる |
| U9329 | neo_chat_image_batch_text | 一度に作る画像の件数（int）を「N 枚同時」にする。範囲外は ValueError |
| U9330 | neo_chat_image_prompt_check | 画像の指示文（str）が空白だけでなく、2000 文字以下なら ok。空白だけや超えた時は problems に入れる |
| U9331 | neo_chat_image_prompt_text | 画像の指示文（str）を前後の空白を取り、先頭 60 文字に「…」を付けて「指示: 文字」にする。空白だけなら ValueError |
| U9332 | neo_agent_budget_money_text | 予算の残り（float、0 以上）を「残り N.NN ドル」にする。負は ValueError |
| U9333 | neo_agent_budget_money_check | 予算の残り（float）が 0 以上なら ok。負は problems に入れる。int は TypeError |
| U9334 | neo_agent_timeout_label | 時間の上限（str: short・normal・long）を表示名に変える。他は ValueError |
| U9335 | neo_agent_timeout_mode_check | 時間の上限（str）が short・normal・long のいずれかなら ok。他は problems に入れる |
| U9336 | neo_agent_plan_title_check | 計画の名前（str）が空白だけでなく、120 文字以下なら ok。空白だけや超えた時は problems に入れる |
| U9337 | neo_agent_plan_title_text | 計画の名前（str）を前後の空白を取り「計画: 名前」にする。空白だけなら ValueError |
| U9338 | neo_agent_memory_scope_label | 記憶の範囲（str: session・project・global）を表示名に変える。他は ValueError |
| U9339 | neo_agent_memory_scope_check | 記憶の範囲（str）が session・project・global のいずれかなら ok。他は problems に入れる |
| U9340 | neo_agent_handoff_limit_check | 引き継ぎの文字数（int 0 以上）が上限（int 1 以上）以下なら ok。超えたら problems に入れる |

## 14. 第二十二陣（U9341〜U9416、76 件）

> 目的: データ・評価・学習の設定を支える純粋関数を 76 件追加する。画面・CLI・学習ループへの配線は別の単位で行う。

| ID | モジュール | 仕様 |
| --- | --- | --- |
| U9341 | neo_data_line_count_text_u9341 | データの行数（int 0 以上）を「N 行」にする。0 のときは「データなし」 |
| U9342 | neo_data_line_count_check | データの行数（int）が 0 以上 10000000 以下なら ok。超えたら problems に入れる |
| U9343 | neo_data_line_length_check | 1 行の文字数（int 0 以上）が上限（int 1 以上）以下なら ok。超えたら problems に入れる |
| U9344 | neo_data_line_length_text | 1 行の文字数（int 0 以上）を「N 文字」にする。負は ValueError |
| U9345 | neo_data_empty_ratio_text | 空の行の数（int 0 以上）と全行数（int 1 以上）から「空 N%」を整数に四捨五入する。空が全行を超えたら ValueError |
| U9346 | neo_data_empty_ratio_check | 空の行の数（int）が全行数（int 1 以上）以下なら ok。超えたら problems に入れる |
| U9347 | neo_data_dup_ratio_check | 重複の割合（float、0.0〜1.0）が 0.2 以下なら ok。超えたら problems に入れる。int は TypeError |
| U9348 | neo_data_dup_ratio_text | 重複の割合（float、0.0〜1.0）を「重複 N.N%」にする。範囲外は ValueError |
| U9349 | neo_data_encoding_label | 文字コード（str: utf-8・utf-16・shift_jis・euc_jp）を表示名に変える。他は ValueError |
| U9350 | neo_data_encoding_check_u9350 | 文字コード（str）が utf-8・utf-16・shift_jis・euc_jp のいずれかなら ok。他は problems に入れる |
| U9351 | neo_data_file_kind_label | データの形式（str: txt・md・jsonl・csv）を表示名に変える。他は ValueError |
| U9352 | neo_data_file_kind_check | データの形式（str）が txt・md・jsonl・csv のいずれかなら ok。他は problems に入れる |
| U9353 | neo_data_split_ratio_check | 学習と検証の割合（float、0.0 より大きく 1.0 未満）なら ok。範囲外は problems に入れる |
| U9354 | neo_data_split_ratio_text | 学習と検証の割合（float）を「学習 N% / 検証 M%」にする。範囲外は ValueError |
| U9355 | neo_data_shuffle_label | 並べ替えの設定（bool）を「並べ替える」「並べ替えない」に変える。非 bool は TypeError |
| U9356 | neo_data_seed_check | データの分け方の種（int 0 以上 2^32 − 1 以下）なら ok。範囲外は problems に入れる |
| U9357 | neo_data_token_count_text | トークンの数（int 0 以上）を「N トークン」にする。千以上は「N.N 千トークン」にする |
| U9358 | neo_data_token_count_check | トークンの数（int）が 0 以上 10^12 以下なら ok。超えたら problems に入れる |
| U9359 | neo_data_min_len_check | 最小の文字数（int 1 以上）が最大の文字数（int 1 以上）以下なら ok。逆なら problems に入れる |
| U9360 | neo_data_min_len_text | 最小と最大の文字数（int 1 以上）を「N〜M 文字」にする。最小が最大を超えたら ValueError |
| U9361 | neo_data_label_count_text | ラベルの種類（int 0 以上）を「ラベル N 種」にする。0 のときは「ラベルなし」 |
| U9362 | neo_data_label_count_check | ラベルの種類（int）が 0 以上 1000 以下なら ok。超えたら problems に入れる |
| U9363 | neo_data_license_label | データのライセンス（str: own・cc0・cc_by・cc_by_sa・other）を表示名に変える。他は ValueError |
| U9364 | neo_data_license_check | データのライセンス（str）が own・cc0・cc_by・cc_by_sa・other のいずれかなら ok。他は problems に入れる |
| U9365 | neo_data_pii_flag_label | 個人情報の疑い（bool）を「疑いあり」「疑いなし」に変える。非 bool は TypeError |
| U9366 | neo_data_pii_count_check | 個人情報の疑いの件数（int 0 以上）が 0 なら ok。1 以上なら problems に入れる |
| U9367 | neo_data_pii_count_text | 個人情報の疑いの件数（int 0 以上）を「疑い N 件」にする。0 のときは「疑いなし」 |
| U9368 | neo_data_name_check | データセットの名前（str）が空白だけでなく、80 文字以下なら ok。空白だけや超えた時は problems に入れる |
| U9369 | neo_data_name_text | データセットの名前（str）を前後の空白を取り「データ: 名前」にする。空白だけなら ValueError |
| U9370 | neo_data_version_check | データの版（str）が「v」と整数（1 以上）の形（例 v12）なら ok。他は problems に入れる |
| U9371 | neo_data_version_text | データの版（int 1 以上）を「v N」にする。0 以下は ValueError |
| U9372 | neo_data_source_kind_label | データの出どころ（str: manual・import・generated・shared）を表示名に変える。他は ValueError |
| U9373 | neo_data_source_kind_check | データの出どころ（str）が manual・import・generated・shared のいずれかなら ok。他は problems に入れる |
| U9374 | neo_eval_score_text_u9374 | 評価の点数（float 0.0〜100.0）を「N.N 点」にする。範囲外は ValueError |
| U9375 | neo_eval_score_check | 評価の点数（float）が 0.0 以上 100.0 以下なら ok。範囲外は problems に入れる。int は TypeError |
| U9376 | neo_eval_delta_text_u9376 | 前回との差（float）を「+N.N」「-N.N」「±0.0」の形にする。NaN は ValueError |
| U9377 | neo_eval_delta_check | 前回との差（float）が −50.0 以上 50.0 以下なら ok。範囲外は problems に入れる |
| U9378 | neo_eval_metric_label_u9378 | 評価の指標（str: loss・accuracy・perplexity・rouge）を表示名に変える。他は ValueError |
| U9379 | neo_eval_metric_check | 評価の指標（str）が loss・accuracy・perplexity・rouge のいずれかなら ok。他は problems に入れる |
| U9380 | neo_eval_sample_count_text | 評価の件数（int 0 以上）を「評価 N 件」にする。0 のときは「評価なし」 |
| U9381 | neo_eval_sample_count_check_u9381 | 評価の件数（int）が 1 以上 1000000 以下なら ok。範囲外は problems に入れる |
| U9382 | neo_eval_repeat_check | 評価の繰り返し回数（int）が 1 以上 20 以下なら ok。範囲外は problems に入れる |
| U9383 | neo_eval_repeat_text | 評価の繰り返し回数（int）を「N 回繰り返す」にする。範囲外は ValueError |
| U9384 | neo_eval_seconds_text | 評価にかかった時間（float 0 以上、秒）を「m 分 ss 秒」にする。負は ValueError |
| U9385 | neo_eval_seconds_check | 評価にかかった時間（float）が 0 以上 86400 以下なら ok。超えたら problems に入れる |
| U9386 | neo_eval_best_label | 最良の印（bool）を「最良」「他」に変える。非 bool は TypeError |
| U9387 | neo_eval_gap_text | 最良との差（float 0 以上）を「最良から N.N 点差」にする。負は ValueError |
| U9388 | neo_eval_gap_check | 最良との差（float）が 0 以上 100 以下なら ok。範囲外は problems に入れる |
| U9389 | neo_eval_report_name_check | 評価報告の名前（str）が空白だけでなく、120 文字以下なら ok。空白だけや超えた時は problems に入れる |
| U9390 | neo_eval_report_name_text | 評価報告の名前（str）を前後の空白を取り「報告: 名前」にする。空白だけなら ValueError |
| U9391 | neo_train_epoch_text | 学習の周回（int 0 以上）を「周回 N」にする。負は ValueError |
| U9392 | neo_train_epoch_check | 学習の周回（int）が 0 以上 10000 以下なら ok。超えたら problems に入れる |
| U9393 | neo_train_batch_size_check | バッチの大きさ（int）が 1 以上 4096 以下なら ok。範囲外は problems に入れる。bool は TypeError |
| U9394 | neo_train_batch_size_text | バッチの大きさ（int）を「バッチ N」にする。範囲外は ValueError |
| U9395 | neo_train_grad_accum_check | 勾配の積み上げ回数（int）が 1 以上 1024 以下なら ok。範囲外は problems に入れる |
| U9396 | neo_train_grad_accum_text | 勾配の積み上げ回数（int）を「N 回分を積み上げ」にする。範囲外は ValueError |
| U9397 | neo_train_warmup_steps_check | ウォームアップの手数（int 0 以上）が学習の総手数（int 1 以上）未満なら ok。以上なら problems に入れる |
| U9398 | neo_train_warmup_steps_text | ウォームアップの手数（int 0 以上）を「ウォームアップ N 手」にする。0 のときは「ウォームアップなし」 |
| U9399 | neo_train_clip_norm_check | 勾配の切り取り（float）が 0.0 より大きく 10.0 以下なら ok。範囲外は problems に入れる。int は TypeError |
| U9400 | neo_train_clip_norm_text | 勾配の切り取り（float）を「切り取り N.N」にする。0 以下は ValueError |
| U9401 | neo_train_weight_decay_check | 重みの減衰（float）が 0.0 以上 0.5 以下なら ok。範囲外は problems に入れる |
| U9402 | neo_train_weight_decay_text | 重みの減衰（float）を「減衰 N.NNN」にする。負は ValueError |
| U9403 | neo_train_dropout_check | ドロップアウトの割合（float）が 0.0 以上 0.5 以下なら ok。範囲外は problems に入れる |
| U9404 | neo_train_dropout_text | ドロップアウトの割合（float）を「脱落 N%」にする。範囲外は ValueError |
| U9405 | neo_train_log_every_check | 記録の間隔（int、手数）が 1 以上 100000 以下なら ok。範囲外は problems に入れる |
| U9406 | neo_train_log_every_text | 記録の間隔（int、手数）を「N 手ごとに記録」にする。範囲外は ValueError |
| U9407 | neo_train_eval_every_check | 評価の間隔（int、手数）が 1 以上 100000 以下なら ok。範囲外は problems に入れる |
| U9408 | neo_train_eval_every_text | 評価の間隔（int、手数）を「N 手ごとに評価」にする。範囲外は ValueError |
| U9409 | neo_train_precision_label | 計算の精度（str: fp32・fp16・bf16）を表示名に変える。他は ValueError |
| U9410 | neo_train_precision_check | 計算の精度（str）が fp32・fp16・bf16 のいずれかなら ok。他は problems に入れる |
| U9411 | neo_train_offload_label | 退避の方式（str: none・cpu・disk）を表示名に変える。他は ValueError |
| U9412 | neo_train_offload_check | 退避の方式（str）が none・cpu・disk のいずれかなら ok。他は problems に入れる |
| U9413 | neo_train_resume_state_label | 再開の状態（str: fresh・resumed・finished）を表示名に変える。他は ValueError |
| U9414 | neo_train_resume_state_check | 再開の状態（str）が fresh・resumed・finished のいずれかなら ok。他は problems に入れる |
| U9415 | neo_train_budget_check | 学習の上限時間（float、時間）が 0.0 より大きく 720.0 以下なら ok。範囲外は problems に入れる |
| U9416 | neo_train_budget_text | 学習の上限時間（float、時間）を「上限 N.N 時間」にする。0 以下は ValueError |

注記（第二十二陣の名前の対応）: 同名の既存モジュールとの衝突を避けるため、`neo_eval_delta_check` は `neo_eval_delta_check_u9377`、`neo_eval_metric_check` は `neo_eval_metric_check_u9379` の名前で実装しています。`neo_eval_sample_count_text` は仕様どおり、`neo_eval_sample_count_check_u9380` とは別に実装しています。
