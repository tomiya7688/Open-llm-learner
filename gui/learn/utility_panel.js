// 学習画面の補助機能（U2805）の入力の検査と、要求の作成の純粋な部品。
// 31 個の op（utility_unit ほか。第八陣の 16 個と U3310〜U3312 の 3 個を含む）の入力欄の定義（UTILITY_FIELDS）と、入力の値から要求を作る validateUtility を持つ。
// 画面（app.js）と試験（tools/gui/test_utility_panel.js）の両方から使う。通信には触れない。
// 検査は画面の入力の段階で行い、誤りは errors に画面の文言で入れる。要求の形は utility_ops.py の各 *_op に合わせる。
// 末尾の書き出しボタン（U3307）は、結果が表の形の時だけ CSV の保存と Markdown のコピーを出す。画面に要素がある時だけ DOM に触れる。
(function (root) {
  "use strict";

  // 表の文字列を作る部品（U3307。utility_export.js は Node では require、画面では window の変数から取る）
  var EX = null;
  if (typeof require === "function") { EX = require("./utility_export.js"); }
  else if (root && root.OllUtilityExport) { EX = root.OllUtilityExport; }

  var MAX_EXIF_B64 = 1048576; // 写真の base64 の上限（utility_ops.EXIF_B64_MAX と同じ 1 MiB）
  var NUMBER_RE = /^[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?$/; // 数の文字列（空白を除いてから見る）
  var INTEGER_RE = /^[+-]?\d+$/; // 整数の文字列
  var DATE_RE = /^(\d{4})-(\d{2})-(\d{2})$/; // YYYY-MM-DD
  var BASE64_RE = /^[A-Za-z0-9+/]+={0,2}$/; // base64 の文字だけで、末尾の = は二つまで

  // 31 個の補助機能の op の名前（utility_ops.OPS・assist_ops.OPS・assist_ops2.OPS と serve_main の許可リストに対応する）
  var UTILITY_OPS = [
    "utility_modelfile", "utility_model_card_md", "utility_lr_pick", "utility_stability",
    "utility_unit", "utility_wareki", "utility_terms", "utility_redact", "utility_diff", "utility_exif",
    "utility_timeline", "utility_geojson", "utility_stl", "utility_speaker_turns", "utility_one_hand_order",
    "utility_annotation_layout",
    "utility_shopping", "utility_flashcards_parse", "utility_flashcards_write", "utility_deadline", "utility_toc",
    "utility_readability", "utility_table_check", "utility_chunks", "utility_jsonl", "utility_model_card",
    "utility_loss_trend", "utility_spaced", "utility_preset", "utility_biblio_search", "utility_biblio_format",
    "utility_code_check",
    "utility_barcode", "utility_transpose", "utility_captions",
    "utility_musicxml_read", "utility_crossref_query", "utility_barcode_scan", "utility_moe_gguf_plan",
    "utility_interp_pipeline", "utility_choreo_steps", "utility_musicxml_to_abc", "utility_crossref_to_bibtex",
    "utility_win_record", "utility_wind", "utility_attendance", "utility_period_span", "utility_setlist",
    "utility_serial", "utility_yield", "utility_sport_pace", "utility_repair_log",
    "utility_reading_list", "utility_frame_size", "utility_observation_log", "utility_proof_log",
    "utility_process_log", "utility_reorder_list", "utility_sales_period", "utility_order_slip",
    "utility_text_chunks", "utility_code_records", "utility_rule_pairs", "utility_translation_check",
    "utility_template_render", "utility_template_names", "utility_records_table",
    "utility_glossary_check", "utility_proofread_diff",
    "utility_pair_stats",
    "utility_rule_table_check",
    "utility_moving_boxes_op", "utility_rental_due_op",
    "utility_ruby_op", "utility_srt_out_op", "utility_bibtex_out_op",
    "utility_batch_fit_op","utility_bracket_balance_op", "utility_char_split_op", "utility_classify_char_op",
    "utility_close_brackets_suffix_op", "utility_code_comment_strip_op", "utility_code_token_split_op",
    "utility_csv_column_consistency_op", "utility_date_format_ja_op", "utility_dms_to_decimal_op",
    "utility_eta_op", "utility_export_filename_op",
    "utility_garbage_schedule_op", "utility_bill_due_op",
    "utility_braille_op", "utility_dialect_op", "utility_sign_gloss_op",
    "utility_reminder_op", "utility_ics_export_op",
    "utility_local_profiles_op", "utility_secure_store_op",
    "utility_img2txt_op",
    "utility_artifact_lifecycle_op",
    "utility_to_standard_op", "utility_split_bill_op", "utility_budget_check_op",
    "utility_xml_tag_balance_op", "utility_markdown_check_op", "utility_vocab_size_check_op",
    "utility_dataset_mapping",
    "utility_bad_text", "utility_checkpoint_keep", "utility_image_prompt", "utility_image_size", "utility_label_check",
    "utility_length_histogram", "utility_paragraph_split", "utility_proofread_priority", "utility_search_normalize",
    "utility_time_window_check",
    "utility_validation_report_op",
    "utility_horse_weight", "utility_journal_balance", "utility_guard_shift", "utility_visit_schedule",
    // 第十陣の補助機能（19 個。serve_main.py の LEARN_OPS に登録済みで、assist_ops_issue_a〜h の OPS に対応する）
    "utility_causal_check", "utility_hw_profile", "utility_resource_budget", "utility_bench_summary",
    "utility_iter_budget", "utility_ngram_plan", "utility_op_chain", "utility_preset_hw", "utility_logic_gate",
    "utility_ternary", "utility_hdc", "utility_shift", "utility_contamination", "utility_dedupe",
    "utility_distill_mix", "utility_capacity_schedule", "utility_budget_alloc", "utility_entropy",
    "utility_adaptive_steps",
    // 第十五陣の補助機能（8 個。末尾の (sm-a)〜(sm-e) の試験で確かめる）
    "utility_semnet_spread", "utility_semnet_top", "utility_tsn_compare", "utility_tsn_plan",
    "utility_grid", "utility_combo_top", "utility_ema", "utility_memory_write",
    // 第十六陣の補助機能（7 個。末尾の (nx-a)〜(nx-e) の試験で確かめる）
    "utility_rule_conflicts", "utility_weighted_neighbors", "utility_shard_lookup", "utility_shard_size",
    "utility_stop_compare", "utility_activation_bytes", "utility_estimate_check",
    // 第十七陣の補助機能（8 個。末尾の (s17-a)〜(s17-c) の試験で確かめる）
    "utility_action_search", "utility_action_combine", "utility_score_aggregate", "utility_retention_check",
    "utility_recycle_plan", "utility_capability_match", "utility_usage_profile", "utility_export_plan",
    // 画面の無かった学習画面の op（22 個。LEARN_OPS のうち utility_ 以外の名前。serve_main.py の許可リストに対応する）
    "train", "evaluate", "package_describe", "profile_defaults", "preset_list", "package_run", "auto_tune",
    "artifact_list", "artifact_delete", "env_setup", "profile_save", "profile_load", "artifact_delete_file",
    "bundle_export", "bundle_import", "pause", "resume", "audit_view", "benchmark_history_read",
    "profile_export", "profile_import", "alternatives_text"
  ];

  // ひな形の名前の選択肢（templates.list_names() と同じ並び。試験で一致を確かめる）
  var TEMPLATE_NAMES = [
    "議事録", "報告書", "お礼状", "保護者への連絡", "案内文",
    "依頼状", "思い出の文", "手紙", "報告の文"
  ];

  // {"責務":"op ごとの入力欄の定義を作る小さな関数。key・label・kind・placeholder を一つの形にそろえる","引数":{"key":"要求の項目の名前","label":"画面の名前","kind":"text・textarea・number・json・select のどれか","extra":"placeholder や options など追加の項目"},"戻り値":"入力欄の定義の辞書","副作用":"なし","エラー":"なし"}
  function field(key, label, kind, extra) {
    var f = { key: key, label: label, kind: kind };
    if (extra) { Object.keys(extra).forEach(function (k) { f[k] = extra[k]; }); }
    return f;
  }

  // 選択欄に出す名前（op の名前ごとに、利用者に分かる短い名前）
  var UTILITY_TITLES = {
    utility_modelfile: "Ollama 向け Modelfile", utility_model_card_md: "モデルカードの Markdown",
    utility_lr_pick: "学習率の候補比較", utility_stability: "出力の安定性の検査",
    utility_unit: "単位換算", utility_wareki: "和暦と西暦", utility_terms: "禁止語の検査", utility_redact: "伏せ字",
    utility_diff: "差分", utility_exif: "写真の位置の削除", utility_timeline: "年表", utility_geojson: "GeoJSON の要約",
    utility_stl: "STL の要約", utility_speaker_turns: "発言の区間", utility_one_hand_order: "片手の操作の順",
    utility_annotation_layout: "注釈の配置",
    utility_shopping: "買い物リスト", utility_flashcards_parse: "単語帳の読込", utility_flashcards_write: "単語帳の書出し",
    utility_deadline: "締め切りまでの日数", utility_toc: "目次", utility_readability: "読みやすさ",
    utility_table_check: "表の検査", utility_chunks: "長文の分割", utility_jsonl: "JSONL の検査",
    utility_model_card: "説明文の作成", utility_loss_trend: "損失の傾き", utility_spaced: "反復練習の間隔",
    utility_preset: "プリセットの提案", utility_biblio_search: "文献の検索", utility_biblio_format: "参考文献の書式",
    utility_code_check: "番号の検査",
    utility_barcode: "バーコードの読取", utility_transpose: "楽譜の移調", utility_captions: "字幕の時間割り",
    utility_musicxml_read: "楽譜の音符の読取", utility_crossref_query: "文献の検索要求", utility_barcode_scan: "バーコードの行の切出し",
    utility_moe_gguf_plan: "MoE の書出し計画", utility_interp_pipeline: "同時通訳の段の実行", utility_choreo_steps: "振付の手順の読取",
    utility_musicxml_to_abc: "楽譜の ABC 変換", utility_crossref_to_bibtex: "文献の BibTeX 変換",
    utility_win_record: "勝敗の集計", utility_wind: "風向と風力階級", utility_attendance: "出席の集計",
    utility_period_span: "期間の日数と年月の差", utility_setlist: "曲目の並べ替え", utility_serial: "番号の検査と採番",
    utility_yield: "歩留まりの集計", utility_sport_pace: "練習のペース", utility_repair_log: "修理の記録と保証期限",
    utility_reading_list: "読書の一覧", utility_frame_size: "額の外寸と材料", utility_observation_log: "観測の記録",
    utility_proof_log: "校正の指摘の一覧", utility_process_log: "工程ごとの時間", utility_reorder_list: "発注が必要な品目",
    utility_sales_period: "売上の期間集計", utility_order_slip: "注文の一覧と合計",
    utility_text_chunks: "文書の区間分け（学習データ）", utility_code_records: "コードの学習データ化",
    utility_rule_pairs: "ルールの組の作成", utility_translation_check: "翻訳データの検査",
    utility_template_render: "書式のひな形の差し込み", utility_template_names: "書式のひな形の一覧",
    utility_records_table: "記録の表（Markdown・CSV）",
    utility_glossary_check: "用語集の検査（訳語の欠落）", utility_proofread_diff: "校正の差分（原文と修正文）",
    utility_pair_stats: "対訳データの統計（件数・平均の長さ・空の件数）",
    utility_rule_table_check: "規則表の検査（規則の種類・対象・内容が揃っているか）",
    utility_moving_boxes_op: "段ボール一覧（箱順・部屋順）", utility_rental_due_op: "返却期限切れの貸し出し品",
    utility_ruby_op: "ふりがな（ルビ）の HTML", utility_srt_out_op: "字幕の書き出し（SRT）", utility_bibtex_out_op: "文献の引用形式（BibTeX）",
    utility_img2txt_op: "画像から説明文（学習済みモデル・画素・最大の長さ）",
    utility_batch_fit_op: "バッチ幅の見積もり（空きの量から）",
    utility_bracket_balance_op: "括弧の釣り合いの検査",
    utility_char_split_op: "文字の分割と回数の一覧",
    utility_classify_char_op: "1 文字の文字種の判定",
    utility_close_brackets_suffix_op: "閉じ括弧の補い",
    utility_code_comment_strip_op: "コードのコメントの除去",
    utility_code_token_split_op: "コードの字句の分割",
    utility_csv_column_consistency_op: "CSV の列数の検査",
    utility_date_format_ja_op: "日付の日本語表記",
    utility_dms_to_decimal_op: "度分秒から十進度へ",
    utility_eta_op: "残り時間の見積もり",
    utility_export_filename_op: "書出しファイル名の作成",
    utility_garbage_schedule_op: "ごみの収集日の一覧",
    utility_bill_due_op: "支払い期限の分類",
    utility_braille_op: "点字の出力（仮名・数字から点字へ）",
    utility_dialect_op: "方言の変換（関西・東北の代表的な語）",
    utility_sign_gloss_op: "手話の語順（ガロス表記）",
    utility_reminder_op: "予定の知らせ（追加・時刻の判定・一覧）",
    utility_ics_export_op: "予定の ICS 書き出し",
    utility_local_profiles_op: "利用者ごとの保存先（この機器の中だけの名前）",
    utility_secure_store_op: "保存データの暗号化（パスワードで保存・読み出し）",
    utility_artifact_lifecycle_op: "成果物の昇格・巻き戻し・整理（計画と実行）",
    utility_dataset_mapping: "Task の検査・プリセット推薦・列の対応（U851）",
    utility_to_standard_op: "方言から標準語へ",
    utility_split_bill_op: "割り勘の計算",
    utility_budget_check_op: "予算内か否かの判定",
    utility_xml_tag_balance_op: "XML・HTML のタグの対応の検査",
    utility_markdown_check_op: "Markdown の検査",
    utility_vocab_size_check_op: "語彙の大きさの検査",
    utility_bad_text: "悪い文の検査（行ごと）", utility_checkpoint_keep: "チェックポイントの残す量の計画",
    utility_image_prompt: "画像の指示文の作成", utility_image_size: "画像の大きさの調整",
    utility_label_check: "クラス名の検査", utility_length_histogram: "生成文の長さの分布",
    utility_paragraph_split: "長文の段落分け", utility_proofread_priority: "校正の優先順位",
    utility_search_normalize: "検索語の正規化", utility_time_window_check: "推論時学習の時間の検査",
    utility_validation_report_op: "検証の報告",
    utility_horse_weight: "馬の体重の換算", utility_journal_balance: "仕訳の貸借の検査",
    utility_guard_shift: "警備の交代の時刻", utility_visit_schedule: "訪問の予定の整理",
    // 第十陣の補助機能（19 個）の選択欄の名前
    utility_causal_check: "因果マスクの検査（上三角が全て 0 か）", utility_hw_profile: "ハードウェアの区分と保持方式",
    utility_resource_budget: "資源の契約と計測値の照合", utility_bench_summary: "評価の記録の集計（Markdown の表）",
    utility_iter_budget: "反復推論のメモリ見積もり・保持ステップ数", utility_ngram_plan: "索引の分割計画・バイト数の見積もり",
    utility_op_chain: "基本演算の連結と適用", utility_preset_hw: "ハードウェアに合うプリセットの推薦",
    utility_logic_gate: "論理ゲートネットの評価", utility_ternary: "三値量子化の誤差",
    utility_hdc: "HDC の記録ベクトル・最も近い記憶の検索", utility_shift: "シフト重みの積・演算数",
    utility_contamination: "学習と評価の汚染率", utility_dedupe: "完全一致の重複の除去",
    utility_distill_mix: "蒸留の教師割合", utility_capacity_schedule: "可変容量の幅の列",
    utility_budget_alloc: "学習の step 予算の配分", utility_entropy: "確率分布のエントロピー",
    utility_adaptive_steps: "不確実性と予算からの実行ステップ数",
    // 第十五陣の補助機能（8 個）の選択欄の名前
    utility_semnet_spread: "意味ネットワークの活性化の広がり", utility_semnet_top: "意味ネットワークの上位の概念",
    utility_tsn_compare: "TSN の候補の比較（最良と順位）", utility_tsn_plan: "TSN の計画（層ごとの配分と合計）",
    utility_grid: "パラメータの格子（組み合わせの一覧と件数）", utility_combo_top: "組み合わせの上位（最大または最小）",
    utility_ema: "指数移動平均（EMA）の更新", utility_memory_write: "記憶への書込み（容量の上限つき）",
    // 第十六陣の補助機能（7 個）の選択欄の名前
    utility_rule_conflicts: "規則の衝突と循環の検出", utility_weighted_neighbors: "近傍の距離から重み",
    utility_shard_lookup: "分割索引の検索（キーから ID）", utility_shard_size: "分割の大きさの提案（長さの分布から）",
    utility_stop_compare: "学習の打ち切り方針の比較", utility_activation_bytes: "活性化のバイト数の見積もり",
    utility_estimate_check: "見積もりと実測の照合（または記録の集計）",
    // 第十七陣の補助機能（8 個）の選択欄の名前
    utility_action_search: "操作の候補の検索", utility_action_combine: "操作の組み合わせの検査",
    utility_score_aggregate: "評価値の重み付き集約", utility_retention_check: "学習後の性能の維持の判定",
    utility_recycle_plan: "容量の再利用の計画", utility_capability_match: "能力に合うモデルの選択",
    utility_usage_profile: "利用の傾向の集計", utility_export_plan: "書き出しの計画（形式と量子化）",
    // 画面の無かった学習画面の op（22 個）の選択欄の名前
    train: "言語モデルの学習", evaluate: "言語モデルの評価（損失と複雑さ）", package_describe: "パッケージの内容の確認",
    profile_defaults: "利用者の既定値（意図と型から）", preset_list: "プリセットの一覧", package_run: "パッケージで文を生成",
    auto_tune: "学習率の自動調整", artifact_list: "成果物フォルダの一覧", artifact_delete: "成果物フォルダの削除",
    env_setup: "実行環境の導入（計画と実行）", profile_save: "設定の保存（profile.json）", profile_load: "設定の読込（profile.json）",
    artifact_delete_file: "成果物の中のファイルの削除", bundle_export: "成果物の持ち運びの書き出し", bundle_import: "成果物の持ち運びの取り込み",
    pause: "学習の一時停止", resume: "学習の再開", audit_view: "監査記録の閲覧", benchmark_history_read: "評価の履歴の読取り",
    profile_export: "設定の書き出し（profile.json）", profile_import: "設定の取り込み（profile.json）", alternatives_text: "回答の複数案の作成"
  };

  // 入力欄の定義。画面はこの一覧から入力欄を作り、検査（validateUtility）は同じ key と label を使う
  var UTILITY_FIELDS = {
    utility_modelfile: [
      field("gguf_path", "GGUF ファイルのパス", "text", { placeholder: "例: /models/out.gguf" }),
      field("system_prompt", "SYSTEM の文（省略可）", "textarea", { placeholder: "例: 簡潔に答えてください" }),
      field("parameters", "パラメータ（省略可。JSON のオブジェクト。名前は小文字とアンダースコア）", "json", { placeholder: "例: {\"temperature\": 0.7}" })
    ],
    utility_model_card_md: [
      field("name", "モデルの名前", "text", { placeholder: "例: my-model" }),
      field("base_model", "ベースのモデル", "text", { placeholder: "例: gpt2" }),
      field("purpose", "用途", "text", { placeholder: "例: 短い文の作成" }),
      field("data_summary", "データの概要", "text", { placeholder: "例: 社内の文例 1000 件" }),
      field("limits", "制限", "text", { placeholder: "例: 長文には向かない" })
    ],
    utility_lr_pick: [
      field("candidates", "学習率の候補（JSON の数の列。最大 8 件）", "json", { placeholder: "例: [0.001, 0.0003, 0.003]" }),
      field("scores", "学習率ごとの点数（JSON のオブジェクト。キーは学習率、値は小さいほど良い数）", "json", { placeholder: "例: {\"0.001\": 0.42}" })
    ],
    utility_stability: [
      field("outputs", "同じ問いへの出力（JSON の文字列の列）", "json", { placeholder: "例: [\"はい、できます\", \"はい\"]" }),
      field("max_len_ratio", "最大長の比率の上限（省略可。既定は 3）", "number", { placeholder: "例: 3" })
    ],
    utility_unit: [
      field("value", "値", "number", { placeholder: "例: 1" }),
      field("src", "元の単位", "text", { placeholder: "例: inch" }),
      field("dst", "換算後の単位", "text", { placeholder: "例: cm" })
    ],
    utility_wareki: [
      field("era", "元号（空欄なら西暦を和暦へ）", "text", { placeholder: "例: 令和（和暦から西暦へ送る時だけ）" }),
      field("year", "年（和暦は「元」も可）", "text", { placeholder: "例: 2026 または 元" }),
      field("month", "月", "integer", { placeholder: "例: 12" }),
      field("day", "日", "integer", { placeholder: "例: 14" })
    ],
    utility_terms: [
      field("text", "本文", "textarea", { placeholder: "調べる本文" }),
      field("pairs", "禁止語と推奨語（JSON）", "json", { placeholder: "例: [{\"ban\": \"見れる\", \"prefer\": \"見られる\"}]" })
    ],
    utility_redact: [
      field("text", "伏せる本文", "textarea", { placeholder: "電話・メール・郵便番号を含む本文" })
    ],
    utility_diff: [
      field("old", "旧の文書", "textarea", { placeholder: "比べる前の文書" }),
      field("new", "新の文書", "textarea", { placeholder: "比べた後の文書" })
    ],
    utility_exif: [
      field("data_b64", "JPEG（base64）", "textarea", { placeholder: "JPEG のバイト列を base64 にした文字列（1 MiB まで）" })
    ],
    utility_timeline: [
      field("mode", "入力の種類", "select", { options: [["text", "本文から日付を取り出す"], ["events", "日付つきの出来事を並べる"]] }),
      field("text", "本文（本文から取り出す時）", "textarea", { placeholder: "例: 2026年12月14日と2025/01/02" }),
      field("events", "出来事（JSON。並べる時）", "json", { placeholder: "例: [{\"date\": \"2026-12-14\", \"text\": \"提出\"}]" })
    ],
    utility_geojson: [
      field("text", "GeoJSON の文字列", "textarea", { placeholder: "{\"type\": \"FeatureCollection\", ...}" })
    ],
    utility_stl: [
      field("text", "ASCII の STL の文字列", "textarea", { placeholder: "solid ... endsolid" })
    ],
    utility_speaker_turns: [
      field("utterances", "発言（JSON）", "json", { placeholder: "例: [{\"speaker\": \"A\", \"start\": 0, \"text\": \"こんにちは\"}]" })
    ],
    utility_one_hand_order: [
      field("actions", "操作（JSON）", "json", { placeholder: "例: [{\"name\": \"保存\", \"priority\": 3}]" }),
      field("handedness", "利き手", "select", { options: [["right", "右手"], ["left", "左手"]] })
    ],
    utility_annotation_layout: [
      field("width", "画面の幅", "number", { placeholder: "例: 800" }),
      field("height", "画面の高さ", "number", { placeholder: "例: 600" }),
      field("annotations", "注釈（JSON）", "json", { placeholder: "例: [{\"id\": \"a\", \"x\": 10, \"y\": 10, \"w\": 100, \"h\": 40}]" })
    ],
    utility_shopping: [
      field("recipes", "レシピの材料（JSON。レシピの一覧の一覧）", "json", { placeholder: "例: [[{\"name\": \"卵\", \"amount\": 2, \"unit\": \"個\"}]]" })
    ],
    utility_flashcards_parse: [
      field("text", "CSV の本文（1 行目は見出し: 表,裏,メモ）", "textarea", { placeholder: "表,裏,メモ\nhello,こんにちは," })
    ],
    utility_flashcards_write: [
      field("cards", "カード（JSON）", "json", { placeholder: "例: [{\"front\": \"hello\", \"back\": \"こんにちは\"}]" })
    ],
    utility_deadline: [
      field("today", "今日（YYYY-MM-DD）", "text", { placeholder: "例: 2026-12-14" }),
      field("deadline", "締め切り（YYYY-MM-DD）", "text", { placeholder: "例: 2026-12-18" }),
      field("holidays", "休日（JSON の日付の一覧。無ければ空欄か []）", "json", { placeholder: "例: [\"2026-12-29\"]" })
    ],
    utility_toc: [
      field("markdown", "Markdown の本文", "textarea", { placeholder: "# 見出し" })
    ],
    utility_readability: [
      field("text", "文章", "textarea", { placeholder: "調べる文章" })
    ],
    utility_table_check: [
      field("markdown", "Markdown の本文（表を含む）", "textarea", { placeholder: "| a | b |" })
    ],
    utility_chunks: [
      field("text", "長文", "textarea", { placeholder: "分ける文章" }),
      field("max_chars", "1 区間の最大字数", "integer", { placeholder: "例: 500" }),
      field("overlap", "重ねる字数（最大字数より小さく）", "integer", { placeholder: "例: 50" })
    ],
    utility_jsonl: [
      field("text", "JSONL の本文（1 行に 1 件）", "textarea", { placeholder: "{\"q\": \"質問\"}" }),
      field("required_keys", "必須キー（JSON の文字列の一覧）", "json", { placeholder: "例: [\"q\", \"a\"]" }),
      field("max_chars", "値の文字数の上限", "integer", { placeholder: "例: 2000" })
    ],
    utility_model_card: [
      field("config", "学習の設定（JSON。name は必須）", "json", { placeholder: "例: {\"name\": \"my-model\"}" }),
      field("metrics", "評価結果（JSON。値は数）", "json", { placeholder: "例: {\"acc\": 0.91}" })
    ],
    utility_loss_trend: [
      field("losses", "損失の列（JSON の数の一覧）", "json", { placeholder: "例: [2.1, 1.8, 1.6, 1.5]" }),
      field("window", "平均を取る個数", "integer", { placeholder: "例: 2" }),
      field("flat_ratio", "止まったとみなす変化の上限（相対）", "number", { placeholder: "例: 0.01" })
    ],
    utility_spaced: [
      field("prev_interval", "直前の間隔（日。初回は 0）", "integer", { placeholder: "例: 0" }),
      field("correct", "今回の答え", "select", { options: [["true", "正答"], ["false", "誤答"]] }),
      field("streak", "今日までの連続正答数", "integer", { placeholder: "例: 0" })
    ],
    utility_preset: [
      field("use", "用途", "text", { placeholder: "例: 文章の要約" }),
      field("ram_gb", "メモリ（GB）", "number", { placeholder: "例: 16" }),
      field("vram_gb", "VRAM（GB。無ければ 0）", "number", { placeholder: "例: 8" })
    ],
    utility_biblio_search: [
      field("text", "BibTeX または CSV の本文", "textarea", { placeholder: "@article{key, title={...}}" }),
      field("query", "検索語", "text", { placeholder: "例: 学習" }),
      field("field", "検索する欄", "select", { options: [["title", "題名"], ["author", "著者"], ["year", "年"]] })
    ],
    utility_biblio_format: [
      field("title", "題名", "text", { placeholder: "例: 小さな学習" }),
      field("authors", "著者（JSON の文字列の一覧）", "json", { placeholder: "例: [\"山田太郎\"]" }),
      field("year", "発行年（4 桁）", "integer", { placeholder: "例: 2026" }),
      field("venue", "掲載先（省略可）", "text", { placeholder: "例: 学会誌" })
    ],
    utility_code_check: [
      field("text", "EAN-13 または ISBN-13 の番号", "text", { placeholder: "例: 4006381333931" })
    ],
    utility_barcode: [
      field("bits", "一行の明暗（0 と 1 の JSON の列。黒が 1、95 個以上）", "json", { placeholder: "例: [1, 0, 1, ...]" })
    ],
    utility_transpose: [
      field("text", "ABC 記法の楽譜（音符の部分）", "textarea", { placeholder: "例: CDEF" }),
      field("semitones", "移調の半音数（-24 から 24）", "integer", { placeholder: "例: 2" })
    ],
    utility_captions: [
      field("sentences", "訳文の一覧（JSON の文字列の列）", "json", { placeholder: "例: [\"ab\", \"cdef\"]" }),
      field("total_seconds", "総時間（秒、0 より大きい数）", "number", { placeholder: "例: 6" }),
      field("max_chars", "一行の最大文字数（1 以上）", "integer", { placeholder: "例: 10" })
    ],
    // 第十陣（U3514）。入力欄の名前は core/cmd/mods/train/ の各モジュールの関数の引数名と同じにする
    utility_musicxml_read: [
      field("xml_text", "MusicXML の本文", "textarea", { placeholder: "<score-partwise> ... </score-partwise>" })
    ],
    utility_crossref_query: [
      field("title", "題名", "text", { placeholder: "例: 小さな学習" }),
      field("author", "著者（省略可）", "text", { placeholder: "例: 山田" }),
      field("rows", "取得する件数（1 から 100）", "integer", { placeholder: "例: 5" })
    ],
    utility_barcode_scan: [
      field("gray", "輝度の二次元配列（JSON。0 から 255 の整数の行の列）", "json", { placeholder: "例: [[255, 0, 255], [255, 0, 255]]" })
    ],
    utility_moe_gguf_plan: [
      field("layer", "層の番号（0 以上の整数）", "integer", { placeholder: "例: 0" }),
      field("expert_count", "expert の数（1 以上の整数）", "integer", { placeholder: "例: 8" })
    ],
    utility_interp_pipeline: [
      field("segments", "区間の列（JSON。各区間が最初の段の入力）", "json", { placeholder: "例: [\"hello\", \"world\"]" })
    ],
    utility_choreo_steps: [
      field("text", "ステップの列（空白区切り。拍の数字と手順の名前）", "textarea", { placeholder: "例: 1 2 3 4 ターン" })
    ],
    utility_musicxml_to_abc: [
      field("notes", "音符の列（JSON。MusicXML の読取の結果）", "json", { placeholder: "例: [{\"step\": \"C\", \"alter\": 0, \"octave\": 4, \"duration\": 1, \"rest\": false}]" })
    ],
    utility_crossref_to_bibtex: [
      field("item", "文献の項目（JSON のオブジェクト）", "json", { placeholder: "例: {\"title\": \"小さな学習\", \"authors\": [\"山田太郎\"], \"year\": 2026}" })
    ],
    utility_win_record: [
      field("results", "勝敗の列（JSON。\"win\"・\"loss\"・\"draw\" の列）", "json", { placeholder: "例: [\"win\", \"loss\", \"win\"]" })
    ],
    utility_wind: [
      field("deg", "風向の度数（0 が北で時計回り、0 から 360）", "number", { placeholder: "例: 90" }),
      field("ms", "風速（m/s、0 以上）", "number", { placeholder: "例: 5" })
    ],
    utility_attendance: [
      field("records", "出欠（JSON のオブジェクト。名前から \"o\"・\"x\" の列へ）", "json", { placeholder: "例: {\"A\": [\"o\", \"x\"]}" })
    ],
    utility_period_span: [
      field("start", "開始日（YYYY-MM-DD）", "text", { placeholder: "例: 2024-01-05" }),
      field("end", "終了日（YYYY-MM-DD、開始日以降）", "text", { placeholder: "例: 2024-03-01" })
    ],
    utility_setlist: [
      field("songs", "曲目（JSON の列。[曲名, 季節, 分数] の列）", "json", { placeholder: "例: [[\"夏の歌\", \"夏\", 3]]" })
    ],
    utility_serial: [
      field("items", "番号（JSON の文字列の列）", "json", { placeholder: "例: [\"A-0001\", \"A-0002\"]" }),
      field("width", "ゼロ埋めの桁数（1 以上の整数）", "integer", { placeholder: "例: 4" })
    ],
    utility_yield: [
      field("items", "投入量と産出量（JSON の列。[投入量, 産出量] の列）", "json", { placeholder: "例: [[100, 80], [50, 40]]" })
    ],
    utility_sport_pace: [
      field("rows", "練習の行（JSON の列。date・event・minutes・meters を持つオブジェクトの列）", "json", { placeholder: "例: [{\"date\": \"2026-01-05\", \"event\": \"走\", \"minutes\": 10, \"meters\": 1000}]" })
    ],
    utility_repair_log: [
      field("rows", "修理の行（JSON の列。date・target・content・cost・warranty_until を持つオブジェクトの列）", "json", { placeholder: "例: [{\"date\": \"2026-01-01\", \"target\": \"機械\", \"content\": \"修理\", \"cost\": 1000}]" }),
      field("as_of", "基準日（YYYY-MM-DD）", "text", { placeholder: "例: 2026-01-15" })
    ],
    utility_reading_list: [
      field("text", "読書の一覧（CSV。1 行目は「書名」「著者」の見出し）", "textarea", { placeholder: "例: 書名,著者,読了日" })
    ],
    utility_frame_size: [
      field("work_w_mm", "作品の幅（mm）", "number", { placeholder: "例: 200" }),
      field("work_h_mm", "作品の高さ（mm）", "number", { placeholder: "例: 100" }),
      field("mat_mm", "マットの幅（mm、各辺）", "number", { placeholder: "例: 10" }),
      field("face_mm", "見付けの幅（mm、各辺）", "number", { placeholder: "例: 5" }),
      field("bar_mm", "材料の長さ（mm）", "number", { placeholder: "例: 1000" }),
      field("kerf_mm", "切断の刃の幅（mm。0 でよい）", "number", { placeholder: "例: 0" })
    ],
    utility_observation_log: [
      field("rows", "観測の行（JSON の列。[日付, 対象名, 天候] の列）", "json", { placeholder: "例: [[\"2026-01-01\", \"鳥\", \"晴\"]]" }),
      field("targets", "確かめたい対象（JSON の文字列の列）", "json", { placeholder: "例: [\"鳥\", \"猫\"]" })
    ],
    utility_proof_log: [
      field("rows", "指摘の行（JSON の列。[行番号, 指摘, 状態] の列。状態は done か open）", "json", { placeholder: "例: [[1, \"誤字\", \"open\"]]" })
    ],
    utility_process_log: [
      field("rows", "工程の行（JSON の列。[工程名, 所要時間（分）] の列）", "json", { placeholder: "例: [[\"設計\", 30], [\"実装\", 70]]" })
    ],
    utility_reorder_list: [
      field("rows", "在庫の行（JSON の列。[品目, 在庫数, 最低在庫, 発注の単位] の列）", "json", { placeholder: "例: [[\"ねじ\", 3, 10, 5]]" })
    ],
    utility_sales_period: [
      field("rows", "売上の行（JSON の列。[日付, 店, 金額] の列）", "json", { placeholder: "例: [[\"2026-01-02\", \"本店\", 100]]" }),
      field("current", "今の期間（JSON の列。[開始日, 終了日]）", "json", { placeholder: "例: [\"2026-01-01\", \"2026-01-31\"]" }),
      field("previous", "前の期間（JSON の列。[開始日, 終了日]）", "json", { placeholder: "例: [\"2025-12-01\", \"2025-12-31\"]" })
    ],
    utility_order_slip: [
      field("rows", "注文の行（JSON の列。[番号, 日付, 品目, 数量] の列）", "json", { placeholder: "例: [[\"A1\", \"2026-01-02\", \"りんご\", 2]]" })
    ],
    utility_text_chunks: [
      field("files", "文書の列（JSON。[{\"name\": 名前, \"text\": 本文}] の列）", "json", { placeholder: "例: [{\"name\": \"a.txt\", \"text\": \"本文\"}]" }),
      field("max_chars", "1 区間の最大字数（空なら 2000）", "integer", { placeholder: "例: 2000" }),
      field("overlap", "重ねる字数（空なら 200。最大字数より小さく）", "integer", { placeholder: "例: 200" })
    ],
    utility_code_records: [
      field("files", "コードの列（JSON。[{\"path\": パス, \"text\": 本文}] の列）", "json", { placeholder: "例: [{\"path\": \"main.py\", \"text\": \"print(1)\"}]" })
    ],
    utility_rule_pairs: [
      field("rules", "ルールの列（JSON。[{\"rule\": 文, \"examples\": [{\"input\": 入力, \"output\": 出力}]}]）", "json", { placeholder: "例: [{\"rule\": \"丁寧語にする\", \"examples\": [{\"input\": \"行く\", \"output\": \"行きます\"}]}]" })
    ],
    utility_translation_check: [
      field("lines", "翻訳の JSONL（1 行に 1 件の {\"src\", \"dst\"}）", "textarea", { placeholder: "{\"src\": \"猫\", \"dst\": \"cat\"}" })
    ],
    // 名前は選択肢（TEMPLATE_NAMES）、値は JSON のオブジェクト。一覧の op は入力欄が無い
    utility_template_render: [
      field("name", "ひな形", "select", { options: TEMPLATE_NAMES.map(function (n) { return [n, n]; }) }),
      field("values", "差し込みの値（JSON のオブジェクト。例: 議事録なら日付・件名・出席者・決定事項・次回予定）", "json", { placeholder: "例: {\"日付\": \"1月5日\", \"件名\": \"会議\"}" })
    ],
    utility_template_names: [],
    utility_records_table: [
      field("records", "記録（JSON の配列。各件は {列の名前: 値} のオブジェクト）", "json", { placeholder: "例: [{\"name\": \"a\", \"n\": 1}]" }),
      field("columns", "列の名前（JSON の配列。例: [\"name\", \"n\"]）", "json", { placeholder: "例: [\"name\", \"n\"]" }),
      field("format", "形式", "select", { options: [["markdown", "Markdown の表"], ["csv", "CSV"]] })
    ],
    // 用語集の検査（G12）。対訳の列と用語集の二つの JSON を入れる
    utility_glossary_check: [
      field("pairs", "対訳の列（JSON。各件は {\"source\": 原文, \"target\": 訳文} の形）", "json", { placeholder: "例: [{\"source\": \"猫\", \"target\": \"cat\"}]" }),
      field("glossary", "用語集（JSON のオブジェクト。原語: 訳語）", "json", { placeholder: "例: {\"猫\": \"cat\"}" })
    ],
    // 校正の差分（G12）。修正前と修正後の文章を入れる
    utility_proofread_diff: [
      field("original", "原文（修正前）", "textarea", { placeholder: "修正前の文章" }),
      field("revised", "修正文（修正後）", "textarea", { placeholder: "修正後の文章" })
    ],
    // 対訳データの統計（H06）。対訳の組（[原文, 訳文] の列）を JSON で入れる
    utility_pair_stats: [
      field("pairs", "対訳の組（JSON の列。各件は [原文, 訳文] の二つの文字列）", "json", { placeholder: "例: [[\"猫\", \"cat\"], [\"犬\", \"\"]]" })
    ],
    // 規則表の検査（W17）。各行は規則の種類・対象・内容の三つの文字列を持つ JSON のオブジェクトの列
    utility_rule_table_check: [
      field("rows", "規則表の行（JSON の列。各件は {\"rule_kind\", \"target\", \"content\"}）", "json", { placeholder: "例: [{\"rule_kind\": \"語\", \"target\": \"猫\", \"content\": \"cat\"}]" })
    ],
    // 画像から説明文（img2txt）。学習済みモデルのフォルダ・濃淡の画素（二次元の JSON）・最大の長さ（token 数）を入れる
    utility_img2txt_op: [
      field("model_dir", "学習済みモデルのフォルダ（img2txt の成果物）", "text", { placeholder: "例: /models/img2txt" }),
      field("pixels", "画素（JSON。0〜255 の整数の二次元配列。縦横は 4 の倍数）", "json", { placeholder: "例: [[0,0,0,0],[0,255,255,0],[0,255,255,0],[0,0,0,0]]" }),
      field("max_new_tokens", "最大の長さ（token 数。1 以上の整数）", "number", { placeholder: "例: 40" })
    ],
    // ふりがな（U2001）。「漢字(かな)」の形を <ruby> の HTML にする
    utility_ruby_op: [
      field("text", "本文（漢字の直後の括弧に読みを書く。例: 漢字(かんじ)）", "textarea", { placeholder: "例: 漢字(かんじ)を読む" })
    ],
    // 字幕の書き出し（U2003）。各区間は start・end（秒）と text を持つ JSON のオブジェクトの列
    utility_srt_out_op: [
      field("cues", "字幕の区間（JSON の列。各件は {\"start\"（秒）, \"end\"（秒）, \"text\"}）", "json", { placeholder: "例: [{\"start\": 0, \"end\": 1.5, \"text\": \"こんにちは\"}]" })
    ],
    // 文献の引用形式（U2004）。各件は key・type・title・year と、省略できる authors を持つ JSON のオブジェクトの列
    utility_bibtex_out_op: [
      field("entries", "文献（JSON の列。各件は {\"key\", \"type\", \"title\", \"year\", \"authors\"（省略可）}）", "json", { placeholder: "例: [{\"key\": \"tomiya2026\", \"type\": \"article\", \"title\": \"題名\", \"year\": 2026, \"authors\": [\"著者\"]}]" })
    ],
    // 段ボール一覧（第百一陣）。各行は box・room・contents を持つ JSON のオブジェクトの列
    utility_moving_boxes_op: [
      field("rows", "段ボールの行（JSON の列。各件は {\"box\", \"room\", \"contents\"}）", "json", { placeholder: "例: [{\"box\": \"B1\", \"room\": \"寝室\", \"contents\": \"服\"}]" })
    ],
    // 返却期限切れ（第百一陣）。貸し出しの列（item・lent_on・days）と今日の日付
    utility_rental_due_op: [
      field("loans", "貸し出し（JSON の列。各件は {\"item\", \"lent_on\"（YYYY-MM-DD）, \"days\"（整数）}）", "json", { placeholder: "例: [{\"item\": \"ドリル\", \"lent_on\": \"2026-01-01\", \"days\": 10}]" }),
      field("today", "今日の日付（YYYY-MM-DD）", "text", { placeholder: "例: 2026-02-01" })
    ],
    // バッチ幅の見積もり。空きの量と一件の量は整数、予約の量は省略可
    utility_batch_fit_op: [
      field("free_bytes", "空きメモリの量（バイト。整数）", "integer", { placeholder: "例: 8589934592" }),
      field("bytes_per_sample", "一件あたりの使用量（バイト。整数）", "integer", { placeholder: "例: 4194304" }),
      field("reserve_bytes", "予約する量（省略可。バイト・整数）", "integer", { placeholder: "例: 1073741824" })
    ],
    // 括弧の釣り合いの検査。本文を一つ入れる
    utility_bracket_balance_op: [
      field("text", "調べる本文", "textarea", { placeholder: "例: (a[b]{c})" })
    ],
    // 文字の分割と回数の一覧。本文と分け方（1 文字ずつ、または回数）
    utility_char_split_op: [
      field("text", "本文", "textarea", { placeholder: "例: 猫ab" }),
      field("mode", "分け方", "select", { options: [["split", "1 文字ずつ並べる"], ["inventory", "文字ごとの回数を数える"]] })
    ],
    // 1 文字の文字種の判定。一文字だけを入れる
    utility_classify_char_op: [
      field("ch", "1 文字", "text", { placeholder: "例: 猫" })
    ],
    // 閉じ括弧の補い。途中までの本文を入れる
    utility_close_brackets_suffix_op: [
      field("text", "途中までの本文", "textarea", { placeholder: "例: f(a, [1, 2" })
    ],
    // コードのコメントの除去。言語とコードの本文
    utility_code_comment_strip_op: [
      field("language", "言語", "select", { options: [["python", "Python"], ["javascript", "JavaScript"], ["c", "C"]] }),
      field("text", "コードの本文", "textarea", { placeholder: "例: x = 1  # 注釈" })
    ],
    // コードの字句の分割。コードの本文を一つ入れる
    utility_code_token_split_op: [
      field("text", "コードの本文", "textarea", { placeholder: "例: total = count + 1" })
    ],
    // CSV の列数の検査。CSV の本文と区切り文字（省略可。1 文字）
    utility_csv_column_consistency_op: [
      field("text", "CSV の本文", "textarea", { placeholder: "例: 名前,年齢 の次の行に 太郎,20" }),
      field("delimiter", "区切り文字（省略可。1 文字。既定は ,）", "text", { placeholder: "例: ," })
    ],
    // 日付の日本語表記。年・月・日は整数
    utility_date_format_ja_op: [
      field("year", "年（整数）", "integer", { placeholder: "例: 2026" }),
      field("month", "月（整数）", "integer", { placeholder: "例: 12" }),
      field("day", "日（整数）", "integer", { placeholder: "例: 14" })
    ],
    // 度分秒から十進度へ。度と分は整数、秒は数、方位は一覧から選ぶ
    utility_dms_to_decimal_op: [
      field("degrees", "度（整数）", "integer", { placeholder: "例: 35" }),
      field("minutes", "分（整数。0〜59）", "integer", { placeholder: "例: 40" }),
      field("seconds", "秒（数。0 以上 60 未満）", "number", { placeholder: "例: 12.5" }),
      field("hemisphere", "方位", "select", { options: [["N", "北緯"], ["S", "南緯"], ["E", "東経"], ["W", "西経"]] })
    ],
    // 残り時間の見積もり。完了と全体の段数は整数、経過時間は秒の数
    utility_eta_op: [
      field("done_steps", "完了した段数（整数）", "integer", { placeholder: "例: 30" }),
      field("total_steps", "全体の段数（整数）", "integer", { placeholder: "例: 100" }),
      field("elapsed_s", "経過時間（秒。数）", "number", { placeholder: "例: 120" })
    ],
    // 書出しファイル名の作成。モデルの名前と版
    utility_export_filename_op: [
      field("model", "モデルの名前", "text", { placeholder: "例: my-model" }),
      field("version", "版（バージョン）", "text", { placeholder: "例: v1" })
    ],
    // ごみの収集日。開始日と終了日は日付、収集する曜日は 0（月）〜 6（日）の整数の一覧
    utility_garbage_schedule_op: [
      field("start", "開始日（YYYY-MM-DD）", "text", { placeholder: "例: 2026-12-01" }),
      field("days_of_week", "収集する曜日（JSON の一覧。月曜=0、日曜=6）", "json", { placeholder: "例: [0, 3]" }),
      field("until", "終了日（YYYY-MM-DD）", "text", { placeholder: "例: 2026-12-15" })
    ],
    // 支払い期限の分類。今日の日付と、name・due を持つ項目の一覧
    utility_bill_due_op: [
      field("today", "今日（YYYY-MM-DD）", "text", { placeholder: "例: 2026-12-10" }),
      field("items", "支払い項目（JSON の一覧。name と due を持つ）", "json", { placeholder: "例: [{\"name\": \"電気\", \"due\": \"2026-12-20\"}]" })
    ],
    // 予定の知らせ（U2101）。操作（add・due・list_all）と保存先のパス。add は日時と文言、due は今の時刻を使う
    utility_reminder_op: [
      field("action", "操作（add=追加、due=時刻を過ぎた知らせ、list_all=全件）", "text", { placeholder: "例: list_all" }),
      field("path", "保存ファイルのパス（JSON）", "text", { placeholder: "例: /home/user/reminders.json" }),
      field("at", "日時（YYYY-MM-DDTHH:MM:SS。add のみ）", "text", { placeholder: "例: 2026-12-24T09:00:00" }),
      field("text", "知らせる文言（add のみ）", "text", { placeholder: "例: 資源ごみを出す" }),
      field("now", "今の時刻（YYYY-MM-DDTHH:MM:SS。due のみ）", "text", { placeholder: "例: 2026-12-24T09:30:00" })
    ],
    // 成果物の段階の操作（設計書 8〜10）。操作（promote・rollback・gc_plan・gc_apply）ごとに使う欄が違う（使わない欄は空のままでよい）
    utility_artifact_lifecycle_op: [
      field("action", "操作（promote=昇格、rollback=巻き戻し、gc_plan=整理の計画、gc_apply=整理の実行）", "text", { placeholder: "例: gc_plan" }),
      field("candidate_dir", "候補のフォルダ（promote のみ）", "text", { placeholder: "例: /data/candidate" }),
      field("canonical_dir", "正本のフォルダ（promote・rollback）", "text", { placeholder: "例: /data/canonical" }),
      field("backup_dir", "退避先のフォルダ（rollback は必須、promote は任意）", "text", { placeholder: "例: /data/backup" }),
      field("artifact_dirs", "成果物のフォルダ（JSON の文字列の一覧。gc_plan のみ）", "json", { placeholder: "例: [\"/data/run1\", \"/data/run2\"]" }),
      field("keep_count", "残す件数（整数。gc_plan のみ）", "text", { placeholder: "例: 3" }),
      field("protected", "必ず残すパス（JSON の文字列の一覧。gc_plan のみ・任意）", "json", { placeholder: "例: [\"/data/run1\"]" }),
      field("plan", "整理の計画（JSON のオブジェクト。gc_apply のみ）", "json", { placeholder: "例: {\"keep\": [], \"delete\": []}" }),
      field("root", "削除を許すフォルダ（gc_apply のみ）", "text", { placeholder: "例: /data" })
    ],
    // Task 定義・列の対応・プリセット推薦（U851）。validate・recommend は task の三つの欄、map は rows・mapping・contract の JSON を使う（使わない欄は空のままでよい）
    utility_dataset_mapping: [
      field("action", "操作（validate=Task の検査、recommend=プリセット推薦、map=列の対応と検査）", "select", { options: [["validate", "Task を検査する"], ["recommend", "プリセットを推薦する"], ["map", "列の対応を付けて検査する"]] }),
      field("task_name", "用途の名前（validate・recommend のみ）", "text", { placeholder: "例: 分類" }),
      field("input_kind", "入力の種類（validate・recommend のみ）", "select", { options: [["text", "文章"], ["text_pair", "質問と候補の組"], ["image", "画像"]] }),
      field("output_kind", "出力の種類（validate・recommend のみ）", "select", { options: [["text", "文章"], ["label", "ラベル"], ["ranking", "順位"], ["image", "画像"]] }),
      field("rows", "学習データの行（JSON の一覧。map のみ）", "json", { placeholder: "例: [{\"q\": \"hi\", \"a\": \"yes\"}]" }),
      field("mapping", "列の対応（JSON のオブジェクト。map のみ。元の列 → inputs.名前 か targets.名前）", "json", { placeholder: "例: {\"q\": \"inputs.text\", \"a\": \"targets.label\"}" }),
      field("contract", "Contract（JSON のオブジェクト。map のみ。inputs と targets の列と型）", "json", { placeholder: "例: {\"inputs\": {\"text\": {\"type\": \"string\"}}, \"targets\": {\"label\": {\"type\": \"string\"}}}" })
    ],
    // 予定の ICS 書き出し（U2104）。at と text を持つ予定の一覧と、DTSTAMP に使う今の時刻
    utility_ics_export_op: [
      field("items", "予定（JSON の一覧。at と text を持つ）", "json", { placeholder: "例: [{\"at\": \"2026-12-24T09:00:00\", \"text\": \"資源ごみ\"}]" }),
      field("now", "今の時刻（YYYY-MM-DDTHH:MM:SS）", "text", { placeholder: "例: 2026-12-24T09:30:00" })
    ],
    // 方言から標準語（文と地方）。文は空でない文字列、地方は選択肢
    utility_to_standard_op: [
      field("text", "方言の文", "text", { placeholder: "例: ほんまにええ天気やなあ" }),
      field("region", "地方", "select", { options: [["kansai", "関西"], ["tohoku", "東北"]] })
    ],
    // 割り勘（合計と単位は数、人数は整数、端数の扱いは文字列）
    utility_split_bill_op: [
      field("total", "合計金額（円。0 以上の数）", "number", { placeholder: "例: 1000" }),
      field("people", "人数（整数。1 以上）", "integer", { placeholder: "例: 3" }),
      field("mode", "端数の扱い", "text", { placeholder: "例: 四捨五入" }),
      field("unit", "丸める単位（円。0 より大きい数）", "number", { placeholder: "例: 1" })
    ],
    // 予算内か否か（使った量と予算は整数）
    utility_budget_check_op: [
      field("used", "使った量（整数。0 以上）", "integer", { placeholder: "例: 80" }),
      field("budget", "予算（整数。1 以上）", "integer", { placeholder: "例: 100" })
    ],
    // XML・HTML のタグの対応（文字の欄だけ）
    utility_xml_tag_balance_op: [
      field("text", "XML・HTML の文", "text", { placeholder: "例: <a><b></b></a>" })
    ],
    // Markdown の検査（文字の欄だけ）
    utility_markdown_check_op: [
      field("text", "Markdown の文", "text", { placeholder: "例: # 見出し" })
    ],
    // 語彙の大きさ（整数の欄だけ）
    utility_vocab_size_check_op: [
      field("size", "語彙の大きさ（整数）", "integer", { placeholder: "例: 32000" })
    ],
    // 利用者ごとの保存先（U2102）。操作の種類と保存ファイル、名前（list 以外）、保存先（add のみ）
    utility_local_profiles_op: [
      field("action", "操作（add: 登録・list: 一覧・root_of: 保存先の取り出し）", "text", { placeholder: "例: list" }),
      field("store_path", "保存ファイルのパス", "text", { placeholder: "例: /data/profiles.json" }),
      field("name", "利用者の名前（英数字・日本語、1〜20 文字。list 以外で必要）", "text", { placeholder: "例: 家族A" }),
      field("root", "保存先のフォルダ（add の時に必要）", "text", { placeholder: "例: /data/family_a" })
    ],
    // 保存データの暗号化（U2107）。操作の種類と保存ファイル、パスワード（8 文字以上）、保存する文字列（seal のみ）
    utility_secure_store_op: [
      field("action", "操作（seal: 暗号化して保存・open: 復号して読む）", "text", { placeholder: "例: open" }),
      field("path", "保存ファイルのパス", "text", { placeholder: "例: /data/secret.bin" }),
      field("password", "パスワード（8 文字以上）", "text", { placeholder: "8 文字以上" }),
      field("text", "保存する文字列（seal の時に必要）", "textarea", { placeholder: "例: メモの本文" })
    ],
    // 点字の出力（U2103）。仮名と数字の文字列を点字の文字列にする
    utility_braille_op: [
      field("text", "点字にする文字（仮名・数字）", "text", { placeholder: "例: あいうえお 123" })
    ],
    // 方言の変換（U2105）。文字列・地域（kansai か tohoku）・向き（標準語から方言、方言から標準語）
    utility_dialect_op: [
      field("text", "変換する文", "text", { placeholder: "例: ありがとう" }),
      field("region", "地域", "select", { options: [["kansai", "関西"], ["tohoku", "東北"]] }),
      field("direction", "向き", "select", { options: [["to_dialect", "標準語から方言へ"], ["to_standard", "方言から標準語へ"]] })
    ],
    // 手話の語順（U2106）。対応表の語だけを扱い、ガロス文字列と未対応語を返す
    utility_sign_gloss_op: [
      field("text", "手話にする短文（対応表の語だけ）", "text", { placeholder: "例: こんにちは 私 行く" })
    ],
    // 悪い文の検査（bad_text）。文字列の一覧を入れる
    utility_bad_text: [
      field("lines", "文の列（JSON の文字列の一覧）", "json", { placeholder: "例: [\"一行目\", \"二行目\"]" })
    ],
    // チェックポイントの残す量の計画（checkpoint_keep）。ファイル名から大きさへの辞書と、残す件数・合計の上限
    utility_checkpoint_keep: [
      field("sizes", "ファイルの大きさ（JSON のオブジェクト。ファイル名: バイト数）", "json", { placeholder: "例: {\"ckpt-1.bin\": 1024}" }),
      field("max_count", "残す件数の上限（整数）", "integer", { placeholder: "例: 3" }),
      field("max_bytes", "残す合計バイトの上限（整数）", "integer", { placeholder: "例: 1073741824" })
    ],
    // 画像の指示文（image_prompt）。主題は必須、様式と大きさは省略できる
    utility_image_prompt: [
      field("subject", "主題", "text", { placeholder: "例: 山と川" }),
      field("style", "様式（省略可）", "text", { placeholder: "例: 水彩" }),
      field("size", "大きさ（省略可。JSON の [幅, 高さ]。各 1 以上の整数）", "json", { placeholder: "例: [512, 512]" })
    ],
    // 画像の大きさの調整（image_size）。幅と高さは必須、上限と倍数は省略できる
    utility_image_size: [
      field("width", "幅（整数）", "integer", { placeholder: "例: 1000" }),
      field("height", "高さ（整数）", "integer", { placeholder: "例: 750" }),
      field("max_side", "辺の最大（省略可。整数）", "integer", { placeholder: "例: 2048" }),
      field("multiple_of", "倍数（省略可。整数）", "integer", { placeholder: "例: 8" })
    ],
    // クラス名の検査（label_check）。クラス名の一覧と、名前の文字数の上限（省略可）
    utility_label_check: [
      field("labels", "クラス名（JSON の文字列の一覧）", "json", { placeholder: "例: [\"猫\", \"犬\"]" }),
      field("max_len", "名前の文字数の上限（省略可。既定は 64）", "integer", { placeholder: "例: 64" })
    ],
    // 生成文の長さの分布（length_histogram）。文字列の一覧と区間の幅
    utility_length_histogram: [
      field("texts", "生成文（JSON の文字列の一覧）", "json", { placeholder: "例: [\"こんにちは\", \"さようなら\"]" }),
      field("bin_size", "区間の幅（1 以上の整数）", "integer", { placeholder: "例: 10" })
    ],
    // 長文の段落分け（paragraph_split）。本文と一つの塊の文字数の上限
    utility_paragraph_split: [
      field("text", "本文", "textarea", { placeholder: "分ける本文" }),
      field("max_chars", "一つの塊の文字数の上限（1 以上の整数）", "integer", { placeholder: "例: 500" })
    ],
    // 校正の優先順位（proofread_priority）。指摘の一覧（start・end・priority・rule を持つオブジェクトの列）
    utility_proofread_priority: [
      field("matches", "指摘（JSON の一覧。各件は {\"start\", \"end\", \"priority\", \"rule\"}）", "json", { placeholder: "例: [{\"start\": 0, \"end\": 2, \"priority\": 1, \"rule\": \"誤字\"}]" })
    ],
    // 検索語の正規化（search_normalize）。語句の文字列を一つ入れる
    utility_search_normalize: [
      field("text", "正規化する語句", "text", { placeholder: "例: ＡＢＣ" })
    ],
    // 推論時学習の時間の検査（time_window_check）。ステップ数と学習率は必須、上限は省略できる
    utility_time_window_check: [
      field("steps", "ステップ数（整数）", "integer", { placeholder: "例: 10" }),
      field("lr", "学習率（数）", "number", { placeholder: "例: 0.001" }),
      field("max_steps", "ステップ数の上限（省略可。整数）", "integer", { placeholder: "例: 64" }),
      field("max_lr", "学習率の上限（省略可。数）", "number", { placeholder: "例: 0.01" })
    ],
    // 学習の分厚い検証の報告（validation_report_op）。records は {input・pred・gold} の一覧、reference_inputs は参照の入力文の一覧（どちらも一つ以上）
    utility_validation_report_op: [
      field("records", "検証の記録（JSON の列。各件は {\"input\", \"pred\", \"gold\"}）", "json", { placeholder: "例: [{\"input\": \"猫\", \"pred\": \"cat\", \"gold\": \"cat\"}]" }),
      field("reference_inputs", "参照の入力文（JSON の文字列の列）", "json", { placeholder: "例: [\"猫\", \"犬\"]" })
    ],
    // 馬の体重の換算（horse_weight）。値は数、単位は kg・kan・lb のどれか（空白は除く）
    utility_horse_weight: [
      field("value", "値", "text", { placeholder: "例: 500" }),
      field("src", "元の単位（kg・kan・lb のどれか）", "text", { placeholder: "例: kan" }),
      field("dst", "換算後の単位（kg・kan・lb のどれか）", "text", { placeholder: "例: kg" })
    ],
    // 仕訳の貸借の検査（journal_balance）。lines は {side, amount} の一覧
    utility_journal_balance: [
      field("lines", "仕訳の行（JSON の列。各行は {\"side\", \"amount\"}）", "json", { placeholder: "例: [{\"side\": \"debit\", \"amount\": 1000}, {\"side\": \"credit\", \"amount\": 1000}]" })
    ],
    // 警備の交代の時刻（guard_shift）。shifts は {name, start, end}（分）の一覧。mode は lengths か overlaps
    utility_guard_shift: [
      field("shifts", "交代の一覧（JSON の列。各件は {\"name\", \"start\", \"end\"}。時刻は分）", "json", { placeholder: "例: [{\"name\": \"A\", \"start\": 540, \"end\": 720}]" }),
      field("mode", "計算の種類（lengths＝長さ、overlaps＝重なり）", "text", { placeholder: "例: lengths" })
    ],
    // 訪問の予定の整理（visit_schedule）。visits は {name, start, end} の一覧。mode は arrange・conflicts・gaps のどれか
    utility_visit_schedule: [
      field("visits", "訪問の一覧（JSON の列。各件は {\"name\", \"start\", \"end\"}）", "json", { placeholder: "例: [{\"name\": \"田中宅\", \"start\": 540, \"end\": 600}]" }),
      field("mode", "整理の種類（arrange・conflicts・gaps のどれか）", "text", { placeholder: "例: arrange" })
    ],
    // 以下、画面の無かった学習画面の op（22 個）。省略可の欄は空なら要求に入れず、サーバーの既定に任せる
    // 言語モデルの学習（train）。データと出力先は必須、ほかは省略可（既定は括弧内）
    train: [
      field("dataset", "学習データのパス（テキストのファイル）", "text", { placeholder: "例: /data/train.txt" }),
      field("out_dir", "出力先のフォルダ", "text", { placeholder: "例: /out/run1" }),
      field("steps", "ステップ数（省略可。整数。既定 200）", "integer", { placeholder: "例: 200" }),
      field("lr", "学習率（省略可。数。既定 0.003）", "number", { placeholder: "例: 0.003" }),
      field("batch_size", "バッチの大きさ（省略可。整数。既定 16）", "integer", { placeholder: "例: 16" })
    ],
    // 言語モデルの評価（evaluate）。モデルとデータは必須
    evaluate: [
      field("model_dir", "モデルのフォルダ", "text", { placeholder: "例: /out/run1" }),
      field("dataset", "評価データのパス（テキストのファイル）", "text", { placeholder: "例: /data/valid.txt" })
    ],
    // パッケージの内容の確認（package_describe）。パッケージのフォルダは必須
    package_describe: [
      field("package_dir", "パッケージのフォルダ", "text", { placeholder: "例: /pkg/chat" })
    ],
    // 利用者の既定値（profile_defaults）。意図は選択、型は省略可（L・M・N の一覧）
    profile_defaults: [
      field("intent", "学習の意図", "select", { options: [["none", "none（学習しない）"], ["D", "D"], ["E", "E"], ["F", "F"], ["G", "G"], ["H", "H"]] }),
      field("oversize", "大きいモデルを許すか", "select", { options: [["false", "いいえ（既定）"], ["true", "はい"]] }),
      field("profile_types", "利用者の型（省略可。JSON の一覧。L・M・N）", "json", { placeholder: "例: [\"L\"]" })
    ],
    // プリセットの一覧（preset_list）。入力は無い（読むだけ）
    preset_list: [],
    // パッケージでの文の生成（package_run）。文の生成（text）だけを扱う。最大の長さは省略可（既定 40）
    package_run: [
      field("package_dir", "パッケージのフォルダ", "text", { placeholder: "例: /pkg/chat" }),
      field("text", "生成の入力の文", "textarea", { placeholder: "例: 今日の天気は" }),
      field("max_new_tokens", "最大の長さ（省略可。整数。1〜512。既定 40）", "integer", { placeholder: "例: 40" }),
      field("system_prompt", "SYSTEM の文（省略可）", "textarea", { placeholder: "例: 簡潔に答えてください" })
    ],
    // 学習率の自動調整（auto_tune）。データと出力先は必須、ステップ数と時間枠は省略可
    auto_tune: [
      field("dataset", "学習データのパス（テキストのファイル）", "text", { placeholder: "例: /data/train.txt" }),
      field("out_dir", "出力先のフォルダ", "text", { placeholder: "例: /out/tune" }),
      field("steps", "ステップ数の上限（省略可。整数。1〜500。既定 200）", "integer", { placeholder: "例: 200" }),
      field("budget_seconds", "時間枠（省略可。秒。10〜86400。既定 600）", "number", { placeholder: "例: 600" })
    ],
    // 成果物フォルダの一覧（artifact_list）。置き場のフォルダは必須
    artifact_list: [
      field("root", "成果物の置き場のフォルダ", "text", { placeholder: "例: /work/artifacts" })
    ],
    // 成果物フォルダの削除（artifact_delete）。消すには確認で「はい」を選ぶ
    artifact_delete: [
      field("root", "成果物の置き場のフォルダ", "text", { placeholder: "例: /work/artifacts" }),
      field("name", "成果物フォルダの名前", "text", { placeholder: "例: run1" }),
      field("confirm", "確認（消す時だけ「はい」）", "select", { options: [["no", "いいえ（消さない）"], ["yes", "はい（消す）"]] })
    ],
    // 実行環境の導入（env_setup）。計画は何も変えず、実行は確認で「はい」を選んだ時だけ
    env_setup: [
      field("mode", "操作", "select", { options: [["plan", "計画（何も変えない）"], ["run", "実行（環境を入れる）"]] }),
      field("force", "既存を上書きするか", "select", { options: [["false", "いいえ（既定）"], ["true", "はい"]] }),
      field("confirm", "確認（実行の時だけ「はい」）", "select", { options: [["no", "いいえ"], ["yes", "はい"]] })
    ],
    // 設定の保存（profile_save）。成果物フォルダの profile.json に、設定の辞書を書く
    profile_save: [
      field("root", "成果物の置き場のフォルダ", "text", { placeholder: "例: /work/artifacts" }),
      field("name", "成果物フォルダの名前", "text", { placeholder: "例: run1" }),
      field("profile", "設定（JSON のオブジェクト。{ } で囲む）", "json", { placeholder: "例: {\"threads\": 2}" })
    ],
    // 設定の読込（profile_load）。成果物フォルダの profile.json を読む
    profile_load: [
      field("root", "成果物の置き場のフォルダ", "text", { placeholder: "例: /work/artifacts" }),
      field("name", "成果物フォルダの名前", "text", { placeholder: "例: run1" })
    ],
    // 成果物の中のファイルの削除（artifact_delete_file）。消すには確認で「はい」を選ぶ
    artifact_delete_file: [
      field("root", "成果物の置き場のフォルダ", "text", { placeholder: "例: /work/artifacts" }),
      field("name", "成果物フォルダの名前", "text", { placeholder: "例: run1" }),
      field("path", "消すファイルの相対パス（/ 区切り）", "text", { placeholder: "例: logs/old.txt" }),
      field("confirm", "確認（消す時だけ「はい」）", "select", { options: [["no", "いいえ（消さない）"], ["yes", "はい（消す）"]] })
    ],
    // 成果物の持ち運びの書き出し（bundle_export）
    bundle_export: [
      field("root", "成果物の置き場のフォルダ", "text", { placeholder: "例: /work/artifacts" }),
      field("name", "成果物フォルダの名前", "text", { placeholder: "例: run1" }),
      field("dest", "書き出し先のフォルダ（空のフォルダ）", "text", { placeholder: "例: /work/export" })
    ],
    // 成果物の持ち運びの取り込み（bundle_import）
    bundle_import: [
      field("root", "成果物の置き場のフォルダ", "text", { placeholder: "例: /work/artifacts" }),
      field("name", "取り込み後の成果物フォルダの名前", "text", { placeholder: "例: run1" }),
      field("bundle", "持ち運びのフォルダのパス", "text", { placeholder: "例: /work/export" })
    ],
    // 学習の一時停止（pause）。印のファイルのパスは必須（空の要求は受けないため）
    pause: [
      field("pause_file", "一時停止の印のファイル（パス）", "text", { placeholder: "例: /work/pause.flag" })
    ],
    // 学習の再開（resume）。同じ印のファイルを使う
    resume: [
      field("pause_file", "一時停止の印のファイル（パス）", "text", { placeholder: "例: /work/pause.flag" })
    ],
    // 監査記録の閲覧（audit_view）。絞り込みは全て省略可
    audit_view: [
      field("since", "開始の時刻（省略可。例: 2026-01-01T00:00:00Z）", "text", { placeholder: "例: 2026-01-01T00:00:00Z" }),
      field("until", "終了の時刻（省略可。例: 2026-12-31T23:59:59Z）", "text", { placeholder: "例: 2026-12-31T23:59:59Z" }),
      field("user", "利用者の名前（省略可）", "text", { placeholder: "例: alice" }),
      field("op", "op の名前（省略可）", "text", { placeholder: "例: train" }),
      field("limit", "件数（省略可。整数。1〜1000。既定 100）", "integer", { placeholder: "例: 100" })
    ],
    // 評価の履歴の読取り（benchmark_history_read）。モデルのフォルダは必須、件数は省略可（既定 10）
    benchmark_history_read: [
      field("model_dir", "モデルのフォルダ", "text", { placeholder: "例: /out/run1" }),
      field("limit", "件数（省略可。整数。1〜100。既定 10）", "integer", { placeholder: "例: 10" })
    ],
    // 設定の書き出し（profile_export）。成果物の置き場と名前、書き出し先は必須
    profile_export: [
      field("root", "成果物の置き場のフォルダ", "text", { placeholder: "例: /work/artifacts" }),
      field("name", "成果物フォルダの名前", "text", { placeholder: "例: run1" }),
      field("dest", "書き出し先のフォルダ", "text", { placeholder: "例: /work/export" })
    ],
    // 設定の取り込み（profile_import）。取り込む profile.json のパスは必須
    profile_import: [
      field("root", "成果物の置き場のフォルダ", "text", { placeholder: "例: /work/artifacts" }),
      field("name", "成果物フォルダの名前", "text", { placeholder: "例: run1" }),
      field("source", "取り込む profile.json のパス", "text", { placeholder: "例: /work/export/profile.json" })
    ],
    // 回答の複数案（alternatives_text）。パッケージと入力の文は必須、案の数は省略可（1〜3。既定 1）
    alternatives_text: [
      field("package_dir", "パッケージのフォルダ", "text", { placeholder: "例: /pkg/chat" }),
      field("text", "生成の入力の文", "textarea", { placeholder: "例: 今日の天気は" }),
      field("alternatives", "案の数（省略可。整数。1〜3。既定 1）", "integer", { placeholder: "例: 2" })
    ],
    // 第十陣の補助機能（19 個）の入力欄。種類を選ぶ op は mode の値で使う欄が変わる（使わない欄は空のままでよい）
    utility_causal_check: [
      field("matrix", "因果マスク（JSON の正方行列。数の二次元配列）", "json", { placeholder: "例: [[1, 0], [1, 1]]" })
    ],
    utility_hw_profile: [
      field("profile", "ハードウェア（JSON のオブジェクト。ram_gb・vram_gb・ssd_gb・cpu_cores のうち分かるもの）", "json", { placeholder: "例: {\"ram_gb\": 16, \"vram_gb\": 8}" })
    ],
    utility_resource_budget: [
      field("contract", "資源の契約（JSON のオブジェクト。max_seconds・max_memory_gb・min_accuracy）", "json", { placeholder: "例: {\"max_seconds\": 60, \"max_memory_gb\": 8, \"min_accuracy\": 0.7}" }),
      field("measured", "計測値（JSON のオブジェクト。seconds・memory_gb・accuracy）", "json", { placeholder: "例: {\"seconds\": 42, \"memory_gb\": 6.5, \"accuracy\": 0.75}" })
    ],
    utility_bench_summary: [
      field("records", "評価の記録（JSON の一覧。task・metric・value を持つオブジェクト）", "json", { placeholder: "例: [{\"task\": \"要約\", \"metric\": \"rouge\", \"value\": 0.31}]" })
    ],
    utility_iter_budget: [
      field("mode", "計算の種類", "select", { options: [["estimate", "ピークメモリの見積もり"], ["choose", "上限に収まる保持ステップ数"]] }),
      field("params", "パラメータ数（整数）", "integer", { placeholder: "例: 1000000" }),
      field("bytes_per_param", "パラメータ 1 個のバイト数（整数）", "integer", { placeholder: "例: 4" }),
      field("batch", "バッチ幅（整数）", "integer", { placeholder: "例: 2" }),
      field("seq_len", "系列長（整数）", "integer", { placeholder: "例: 128" }),
      field("hidden", "隠れ層の幅（整数）", "integer", { placeholder: "例: 64" }),
      field("shared_weights", "重みを共有するか", "select", { options: [["false", "共有しない"], ["true", "共有する"]] }),
      field("steps_in_memory", "メモリに保持するステップ数（見積もりのとき。整数）", "integer", { placeholder: "例: 3" }),
      field("limit_bytes", "メモリの上限（バイト。保持ステップ数のとき。整数）", "integer", { placeholder: "例: 8000000000" }),
      field("max_steps", "保持ステップ数の上限（保持ステップ数のとき。整数）", "integer", { placeholder: "例: 8" })
    ],
    utility_ngram_plan: [
      field("mode", "計算の種類", "select", { options: [["plan", "分割の計画と検査"], ["estimate", "索引のバイト数の見積もり"]] }),
      field("total_bytes", "全体のバイト数（計画のとき。整数）", "integer", { placeholder: "例: 1000000" }),
      field("shard_limit_bytes", "1 分割の上限バイト数（計画のとき。整数）", "integer", { placeholder: "例: 300000" }),
      field("n_entries", "項目の数（見積もりのとき。整数）", "integer", { placeholder: "例: 100000" }),
      field("bytes_per_entry", "項目 1 件のバイト数（見積もりのとき。整数）", "integer", { placeholder: "例: 24" }),
      field("overhead_ratio", "管理領域の割合（見積もりのとき。例: 0.2）", "number", { placeholder: "例: 0.2" })
    ],
    utility_op_chain: [
      field("names", "演算の順（JSON の文字列の一覧）", "json", { placeholder: "例: [\"split\", \"count\"]" }),
      field("value", "最初の演算に渡す値", "text", { placeholder: "例: 今日は晴れ" })
    ],
    utility_preset_hw: [
      field("ram_gb", "メモリ容量（GB）", "number", { placeholder: "例: 16" }),
      field("vram_gb", "GPU メモリ容量（GB）", "number", { placeholder: "例: 8" }),
      field("goal", "目的", "select", { options: [["chat", "対話"], ["translate", "翻訳"], ["proofread", "校正"], ["search", "検索"], ["train_small", "小さいモデルの学習"]] })
    ],
    utility_logic_gate: [
      field("n_inputs", "入力ビット数（整数）", "integer", { placeholder: "例: 4" }),
      field("layers", "層ごとのゲート名（JSON の一覧の一覧）", "json", { placeholder: "例: [[\"AND\", \"XOR\"], [\"OR\"]]" }),
      field("seed", "配線を決める種（整数）", "integer", { placeholder: "例: 0" }),
      field("bits", "入力のビット列（JSON の 0 と 1 の一覧）", "json", { placeholder: "例: [1, 0, 1, 1]" })
    ],
    utility_ternary: [
      field("weights", "重み（JSON の数の一覧）", "json", { placeholder: "例: [0.5, -0.2, 0.01]" })
    ],
    utility_hdc: [
      field("mode", "計算の種類", "select", { options: [["record", "記録のベクトルの作成"], ["cleanup", "最も近い記憶の検索"]] }),
      field("pairs", "役割と充填子の組（作成のとき。JSON の [役割, 充填子] の一覧）", "json", { placeholder: "例: [[\"主語\", \"猫\"]]" }),
      field("dim", "次元（作成のとき。整数）", "integer", { placeholder: "例: 1024" }),
      field("seed", "シード（作成のとき。整数）", "integer", { placeholder: "例: 0" }),
      field("query", "問い（検索のとき。JSON の整数の一覧）", "json", { placeholder: "例: [1, -1, 1]" }),
      field("memory", "記憶（検索のとき。JSON のオブジェクト。名前: ベクトル）", "json", { placeholder: "例: {\"猫\": [1, -1, 1]}" })
    ],
    utility_shift: [
      field("mode", "計算の種類", "select", { options: [["matvec", "重みと入力の積"], ["count", "演算数の計算"]] }),
      field("weights", "重み（積のとき。JSON の数の一覧）", "json", { placeholder: "例: [0.5, 2, -1]" }),
      field("x", "入力（積のとき。JSON の数の一覧）", "json", { placeholder: "例: [1, 2, 3]" }),
      field("count_rows", "行数（演算数のとき。整数）", "integer", { placeholder: "例: 4" }),
      field("count_cols", "列数（演算数のとき。整数）", "integer", { placeholder: "例: 8" })
    ],
    utility_contamination: [
      field("train", "学習データ（JSON の文字列の一覧）", "json", { placeholder: "例: [\"今日は晴れです\"]" }),
      field("eval", "評価データ（JSON の文字列の一覧）", "json", { placeholder: "例: [\"今日は晴れです\"]" }),
      field("n", "n（省略可。整数。既定は 8）", "integer", { placeholder: "例: 8" })
    ],
    utility_dedupe: [
      field("texts", "文字列の一覧（JSON。完全一致の重複を除く）", "json", { placeholder: "例: [\"a\", \"a\", \"b\"]" })
    ],
    utility_distill_mix: [
      field("step", "現在のステップ（整数）", "integer", { placeholder: "例: 100" }),
      field("total_steps", "全体のステップ数（整数）", "integer", { placeholder: "例: 1000" }),
      field("teacher_first", "教師を先に使うか", "select", { options: [["yes", "はい（既定）"], ["no", "いいえ"]] })
    ],
    utility_capacity_schedule: [
      field("total_steps", "全体のステップ数（整数）", "integer", { placeholder: "例: 1000" }),
      field("min_width", "幅の下限（整数）", "integer", { placeholder: "例: 64" }),
      field("max_width", "幅の上限（整数）", "integer", { placeholder: "例: 256" })
    ],
    utility_budget_alloc: [
      field("total", "総ステップ数（整数）", "integer", { placeholder: "例: 1000" }),
      field("weights", "重みの一覧（JSON の数の一覧）", "json", { placeholder: "例: [1, 2, 1]" }),
      field("floor", "下限（省略可。整数。既定は 0）", "integer", { placeholder: "例: 10" })
    ],
    utility_entropy: [
      field("probs", "確率の一覧（JSON の数の一覧）", "json", { placeholder: "例: [0.5, 0.25, 0.25]" })
    ],
    utility_adaptive_steps: [
      field("uncertainty", "不確実性（数）", "number", { placeholder: "例: 0.5" }),
      field("budget", "予算（数）", "number", { placeholder: "例: 4" }),
      field("min_steps", "最小ステップ数（省略可。整数。既定は 1）", "integer", { placeholder: "例: 1" }),
      field("max_steps", "最大ステップ数（省略可。整数。既定は 8）", "integer", { placeholder: "例: 8" })
    ],
    // 第十五陣（8 個）。net は concepts と links を持つ JSON のオブジェクト。数の欄は画面の数の入力を使う
    utility_semnet_spread: [
      field("net", "意味ネットワーク（JSON のオブジェクト。concepts と links を持つ）", "json", { placeholder: "例: {\"concepts\": [\"猫\", \"動物\"], \"links\": [{\"from\": \"猫\", \"to\": \"動物\", \"weight\": 1}]}" }),
      field("start", "開始の概念", "text", { placeholder: "例: 猫" }),
      field("steps", "伝播の回数（数。0 以上）", "number", { placeholder: "例: 3" }),
      field("decay", "減衰率（0 から 1）", "number", { placeholder: "例: 0.5" })
    ],
    utility_semnet_top: [
      field("net", "意味ネットワーク（JSON のオブジェクト。concepts と links を持つ）", "json", { placeholder: "例: {\"concepts\": [\"猫\", \"動物\"], \"links\": [{\"from\": \"猫\", \"to\": \"動物\", \"weight\": 1}]}" }),
      field("start", "開始の概念", "text", { placeholder: "例: 猫" }),
      field("steps", "伝播の回数（数。0 以上）", "number", { placeholder: "例: 3" }),
      field("decay", "減衰率（0 から 1）", "number", { placeholder: "例: 0.5" }),
      field("k", "上位の件数（数。1 以上）", "number", { placeholder: "例: 5" })
    ],
    utility_tsn_compare: [
      field("runs", "候補の列（JSON の列。各件は {\"name\", \"score\"}）", "json", { placeholder: "例: [{\"name\": \"a\", \"score\": 0.4}, {\"name\": \"b\", \"score\": 0.7}]" })
    ],
    utility_tsn_plan: [
      field("budget", "予算（数）", "number", { placeholder: "例: 100" }),
      field("layers", "層の数（数。1 以上）", "number", { placeholder: "例: 4" })
    ],
    utility_grid: [
      field("options", "選択肢（JSON のオブジェクト。名前ごとに値の一覧を入れる）", "json", { placeholder: "例: {\"lr\": [0.1, 0.01], \"depth\": [2, 4]}" })
    ],
    utility_combo_top: [
      field("results", "結果の列（JSON の列。各件は {\"config\", \"score\"}）", "json", { placeholder: "例: [{\"config\": \"a\", \"score\": 0.4}, {\"config\": \"b\", \"score\": 0.7}]" }),
      field("k", "上位の件数（数。1 以上）", "number", { placeholder: "例: 1" }),
      field("direction", "並べ方", "select", { options: [["max", "大きい順（最大）"], ["min", "小さい順（最小）"]] })
    ],
    utility_ema: [
      field("state", "現在の状態（数）", "number", { placeholder: "例: 0" }),
      field("x", "今回の値（数）", "number", { placeholder: "例: 1" }),
      field("rate", "更新の割合（0 から 1）", "number", { placeholder: "例: 0.1" })
    ],
    utility_memory_write: [
      field("memory", "記憶（JSON のオブジェクト）", "json", { placeholder: "例: {\"猫\": \"cat\"}" }),
      field("key", "書き込む鍵", "text", { placeholder: "例: 犬" }),
      field("value", "書き込む値", "text", { placeholder: "例: dog" }),
      field("capacity", "容量（数。1 以上）", "number", { placeholder: "例: 10" })
    ],
    // 第十六陣（7 個）。規則は {match, output} の対象の一覧、距離と分割の索引は [キー, 値] の組の一覧
    utility_rule_conflicts: [
      field("rules", "規則（JSON の列。各件は {\"match\", \"output\"}）", "json", { placeholder: "例: [{\"match\": \"猫\", \"output\": \"cat\"}, {\"match\": \"猫\", \"output\": \"kitty\"}]" })
    ],
    utility_weighted_neighbors: [
      field("distances", "近傍と距離（JSON の列。各件は [近傍, 距離]。距離は 0 以上の整数）", "json", { placeholder: "例: [[\"猫\", 1], [\"犬\", 2]]" })
    ],
    utility_shard_lookup: [
      field("entries", "索引の項目（JSON の列。各件は [キー, ID]）", "json", { placeholder: "例: [[\"猫\", 1], [\"犬\", 2]]" }),
      field("key", "検索するキー", "text", { placeholder: "例: 猫" })
    ],
    utility_shard_size: [
      field("lengths", "長さの一覧（JSON の列。1 以上の整数）", "json", { placeholder: "例: [12, 40, 7, 25]" }),
      field("lower", "下限（数）", "number", { placeholder: "例: 8" }),
      field("upper", "上限（数）", "number", { placeholder: "例: 64" }),
      field("quantiles", "分位点（JSON の列。0 より大きく 1 以下の数）", "json", { placeholder: "例: [0.5, 0.9]" })
    ],
    utility_stop_compare: [
      field("losses", "損失の列（JSON の数の列）", "json", { placeholder: "例: [2.0, 1.5, 1.4, 1.45]" }),
      field("max_steps", "最大ステップ数（数）", "number", { placeholder: "例: 1000" }),
      field("patience", "我慢の回数（数）", "number", { placeholder: "例: 2" }),
      field("min_delta", "最小の減少量（数）", "number", { placeholder: "例: 0.01" }),
      field("time_per_step", "1 ステップの時間（数）", "number", { placeholder: "例: 0.5" }),
      field("time_budget", "使える時間（数）", "number", { placeholder: "例: 300" })
    ],
    utility_activation_bytes: [
      field("params_count", "パラメータ数（数）", "number", { placeholder: "例: 1000000" }),
      field("activation_count", "活性化の要素数（数）", "number", { placeholder: "例: 4096" }),
      field("dtype", "型", "select", { options: [["fp32", "fp32"], ["fp16", "fp16"], ["bf16", "bf16"], ["int8", "int8"]] })
    ],
    // 見積もりと実測の組は両方を入れる。記録の一覧を入れる時は組の欄を空にする（どちらか一方）
    utility_estimate_check: [
      field("estimate", "見積もり（数。組で使う）", "number", { placeholder: "例: 1024" }),
      field("measured", "実測（数。組で使う）", "number", { placeholder: "例: 980" }),
      field("records", "記録の一覧（JSON の列。各件は文字列。組の代わりに使う）", "json", { placeholder: "例: [\"見積もり 1024 実測 980\"]" })
    ],
    // 第十七陣の補助機能（8 個）の入力欄。要求の項目の名前は serve_main.py の各 op の引数の名前に合わせる
    utility_action_search: [
      field("text", "検索語", "text", { placeholder: "例: 要約" })
    ],
    utility_action_combine: [
      field("first", "一つ目の操作の名前", "text", { placeholder: "例: summarize" }),
      field("second", "二つ目の操作の名前", "text", { placeholder: "例: translate" })
    ],
    utility_score_aggregate: [
      field("scores", "評価値（JSON のオブジェクト。名前から数）", "json", { placeholder: "例: {\"acc\": 0.9, \"f1\": 0.8}" }),
      field("weights", "重み（JSON のオブジェクト。名前から数）", "json", { placeholder: "例: {\"acc\": 1, \"f1\": 2}" }),
      field("missing", "欠けた評価値の扱い（省略可。skip・zero・error。既定は skip）", "text", { placeholder: "例: skip" })
    ],
    utility_retention_check: [
      field("before", "学習前の評価（JSON のオブジェクト）", "json", { placeholder: "例: {\"acc\": 0.9}" }),
      field("after", "学習後の評価（JSON のオブジェクト）", "json", { placeholder: "例: {\"acc\": 0.88}" }),
      field("tolerance", "許す低下の幅（数）", "number", { placeholder: "例: 0.05" }),
      field("rare", "まれな項目（JSON の列。省略可）", "json", { placeholder: "例: [\"acc\"]" })
    ],
    utility_recycle_plan: [
      field("units", "単位の列（JSON の列）", "json", { placeholder: "例: [{\"name\": \"a\"}]" }),
      field("budget_params", "総パラメータ予算（整数。0 以上）", "integer", { placeholder: "例: 1000" }),
      field("rounds", "回数（整数。1 以上）", "integer", { placeholder: "例: 2" })
    ],
    utility_capability_match: [
      field("records", "モデルの一覧（JSON の列。各件は {\"model\", \"capabilities\"}）", "json", { placeholder: "例: [{\"model\": \"m1\", \"capabilities\": {\"code\": 1}}]" }),
      field("required", "必要な能力（JSON のオブジェクト）", "json", { placeholder: "例: {\"code\": 1}" })
    ],
    utility_usage_profile: [
      field("records", "利用記録（JSON の列。各件は {\"use\", \"count\"}）", "json", { placeholder: "例: [{\"use\": \"要約\", \"count\": 3}]" }),
      field("top", "上位の件数（整数。省略可。既定は 3）", "integer", { placeholder: "例: 3" })
    ],
    utility_export_plan: [
      field("source", "元の形式", "text", { placeholder: "例: safetensors" }),
      field("target", "書き出しの形式", "text", { placeholder: "例: gguf" }),
      field("quant", "量子化の種類", "text", { placeholder: "例: q4_0" })
    ]
  };

  // {"責務":"入力欄の名前を、画面の文言の項目名として返す","引数":{"op":"op の名前","key":"項目の名前"},"戻り値":"画面の名前。見つからなければ項目名そのもの"}
  function labelOf(op, key) {
    var list = UTILITY_FIELDS[op] || [];
    for (var i = 0; i < list.length; i++) {
      if (list[i].key === key) { return list[i].label; }
    }
    return key;
  }

  // {"責務":"値を文字列として取り出す（無ければ空文字。前後の空白は除く）","引数":{"v":"入力の値の辞書","key":"項目の名前"},"戻り値":"文字列"}
  function strOf(v, key) {
    var x = v ? v[key] : undefined;
    return typeof x === "string" ? x.trim() : "";
  }

  // {"責務":"空でない文字列を求める。空（空白だけを含む）なら画面の文言をエラーに入れる。本文は入力のまま返す（前後の空白や改行を消さない）","引数":{"op":"op の名前","v":"入力の値","key":"項目","e":"エラーの辞書"},"戻り値":"入力のままの文字列（空の時は空文字）"}
  function needText(op, v, key, e) {
    var raw = v && typeof v[key] === "string" ? v[key] : "";
    if (raw.trim() === "") { e[key] = labelOf(op, key) + "を入力してください"; }
    return raw;
  }

  // {"責務":"数の欄を検査して数にする（真偽値や空、有限でない値は拒否する）","引数":{"op":"op の名前","v":"入力の値","key":"項目","e":"エラーの辞書"},"戻り値":"数。誤りなら null"}
  function needNumber(op, v, key, e) {
    var s = strOf(v, key);
    if (s === "" || !NUMBER_RE.test(s)) {
      e[key] = labelOf(op, key) + "は数で入力してください";
      return null;
    }
    var n = Number(s);
    if (!isFinite(n)) { e[key] = labelOf(op, key) + "は有限の数で入力してください"; return null; }
    return n;
  }

  // {"責務":"整数の欄を検査して整数にする","引数":{"op":"op の名前","v":"入力の値","key":"項目","e":"エラーの辞書"},"戻り値":"整数。誤りなら null"}
  function needInteger(op, v, key, e) {
    var s = strOf(v, key);
    if (s === "" || !INTEGER_RE.test(s)) {
      e[key] = labelOf(op, key) + "は整数で入力してください";
      return null;
    }
    return Number(s);
  }

  // {"責務":"JSON の欄を検査し、空でない一覧として取り出す","引数":{"op":"op の名前","v":"入力の値","key":"項目","e":"エラーの辞書"},"戻り値":"一覧。誤りや空なら null（エラーに文言を入れる）"}
  function needJsonList(op, v, key, e) {
    var s = strOf(v, key);
    if (s === "") { e[key] = labelOf(op, key) + "を入力してください"; return null; }
    var parsed;
    try { parsed = JSON.parse(s); } catch (err) { e[key] = labelOf(op, key) + "は JSON の形で入力してください"; return null; }
    if (!Array.isArray(parsed)) { e[key] = labelOf(op, key) + "は一覧（[ ]で囲む）で入力してください"; return null; }
    if (parsed.length === 0) { e[key] = labelOf(op, key) + "を一つ以上入力してください"; return null; }
    return parsed;
  }

  // {"責務":"値が空でない文字列かを確かめる（空白だけの文字列は空とみなす）","引数":{"x":"検査する値"},"戻り値":"真偽"}
  function isNonEmptyString(x) { return typeof x === "string" && x.trim() !== ""; }
  // {"責務":"値が有限の数かを確かめる（真偽値や文字列は数としない）","引数":{"x":"検査する値"},"戻り値":"真偽"}
  function isFiniteNumber(x) { return typeof x === "number" && isFinite(x); }

  // {"責務":"YYYY-MM-DD の文字列が実在する日付かを確かめる","引数":{"s":"日付の文字列"},"戻り値":"真偽（形式が正しく、存在する日付なら真）"}
  function isRealDate(s) {
    var m = DATE_RE.exec(s);
    if (!m) { return false; }
    var y = Number(m[1]), mo = Number(m[2]), d = Number(m[3]);
    var dt = new Date(Date.UTC(y, mo - 1, d));
    return dt.getUTCFullYear() === y && dt.getUTCMonth() === mo - 1 && dt.getUTCDate() === d;
  }

  // {"責務":"JSON の欄を検査し、列として取り出す（空の欄は空の列とみなす。休日や必須キーのように空でもよい列に使う）","引数":{"op":"op の名前","v":"入力の値","key":"項目","e":"エラーの辞書"},"戻り値":"列。JSON の形や一覧でなければ null（エラーに文言を入れる）","副作用":"なし","エラー":"なし（誤りは e に入る）"}
  function needJsonArray(op, v, key, e) {
    var s = strOf(v, key);
    if (s === "") { return []; }
    var parsed;
    try { parsed = JSON.parse(s); } catch (err) { e[key] = labelOf(op, key) + "は JSON の形で入力してください"; return null; }
    if (!Array.isArray(parsed)) { e[key] = labelOf(op, key) + "は一覧（[ ]で囲む）で入力してください"; return null; }
    return parsed;
  }

  // {"責務":"JSON の欄を検査し、オブジェクト（{ }で囲んだ辞書）として取り出す","引数":{"op":"op の名前","v":"入力の値","key":"項目","e":"エラーの辞書"},"戻り値":"オブジェクト。誤りなら null（エラーに文言を入れる）","副作用":"なし","エラー":"なし（誤りは e に入る）"}
  function needJsonObject(op, v, key, e) {
    var s = strOf(v, key);
    if (s === "") { e[key] = labelOf(op, key) + "を入力してください"; return null; }
    var parsed;
    try { parsed = JSON.parse(s); } catch (err) { e[key] = labelOf(op, key) + "は JSON の形で入力してください"; return null; }
    if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
      e[key] = labelOf(op, key) + "は { } で囲んだ JSON のオブジェクトで入力してください";
      return null;
    }
    return parsed;
  }

  // {"責務":"行の列が、どの行も n 個の要素の配列かを確かめる","処理":["各行が配列で、要素数が n かを見る"],"引数":{"list":"行の列","n":"各行の要素数"},"戻り値":"真偽（全行が合えば真）","副作用":"なし","エラー":"なし"}
  function rowsShaped(list, n) {
    return list.every(function (r) { return Array.isArray(r) && r.length === n; });
  }

  // {"責務":"行の列が、どの行もオブジェクト（{ }）かを確かめる","処理":["各行が null でない、配列でないオブジェクトかを見る"],"引数":{"list":"行の列"},"戻り値":"真偽（全行が合えば真）","副作用":"なし","エラー":"なし"}
  function objectRows(list) {
    return list.every(function (r) { return !!r && typeof r === "object" && !Array.isArray(r); });
  }

  // {"責務":"選択欄の値を検査する（一覧に無い値や空の値は画面の文言をエラーに入れる）","処理":["値の前後の空白を除いて一覧と比べる","一覧に無ければ誤りを入れる"],"引数":{"op":"op の名前","v":"入力の値","key":"項目","choices":"選べる値の配列","e":"エラーの辞書"},"戻り値":"選ばれた値（誤りなら空文字）","副作用":"なし","エラー":"なし（誤りは e に入る）"}
  function needChoice(op, v, key, choices, e) {
    var s = strOf(v, key);
    if (choices.indexOf(s) < 0) { e[key] = labelOf(op, key) + "は一覧から選んでください"; return ""; }
    return s;
  }

  // 31 個の op ごとの要求の作り方。誤りは e に入れ、要求は返す（誤りが無い時だけ使う）
  // {"責務":"画素の一覧が濃淡の二次元配列（0〜255 の整数・行の長さがそろう・縦横が 4 の倍数）かを確かめる","処理":["一覧が空でなく list の行だけか確かめる","各行の長さが先頭行と同じかを確かめる","各画素が 0〜255 の整数かを確かめる","縦横が 4 の倍数かを確かめる"],"引数":{"pixels":"JSON から読んだ一覧"},"戻り値":"問題が無い時 true、誤りが一つでもあれば false","副作用":"なし","エラー":"なし"}
  function grayPixelsOk(pixels) {
    if (!Array.isArray(pixels) || pixels.length === 0 || !Array.isArray(pixels[0]) || pixels[0].length === 0) { return false; }
    var width = pixels[0].length;
    var rowsOk = pixels.every(function (row) {
      return Array.isArray(row) && row.length === width && row.every(function (px) {
        return typeof px === "number" && Number.isInteger(px) && px >= 0 && px <= 255;
      });
    });
    return rowsOk && pixels.length % 4 === 0 && width % 4 === 0;
  }

  // {"責務":"JSON の欄を検査し、有限の数の一覧として取り出す（空や数でない要素は画面の文言をエラーに入れる）","処理":["needJsonList で一覧の形と空でないことを検査する","全要素が有限の数かを確かめる"],"引数":{"op":"op の名前","v":"入力の値","key":"項目","e":"エラーの辞書"},"戻り値":"数の一覧。誤りなら null（エラーに文言を入れる）","副作用":"なし","エラー":"なし（誤りは e に入る）"}
  function needNumberList(op, v, key, e) {
    var list = needJsonList(op, v, key, e);
    if (list && !list.every(isFiniteNumber)) { e[key] = labelOf(op, key) + "は数の一覧で入力してください"; return null; }
    return list;
  }

  // {"責務":"JSON の欄を検査し、文字列の一覧として取り出す（空や文字列でない要素は画面の文言をエラーに入れる）","処理":["needJsonList で一覧の形と空でないことを検査する","全要素が文字列かを確かめる"],"引数":{"op":"op の名前","v":"入力の値","key":"項目","e":"エラーの辞書"},"戻り値":"文字列の一覧。誤りなら null（エラーに文言を入れる）","副作用":"なし","エラー":"なし（誤りは e に入る）"}
  function needStringList(op, v, key, e) {
    var list = needJsonList(op, v, key, e);
    if (list && !list.every(function (x) { return typeof x === "string"; })) { e[key] = labelOf(op, key) + "は文字列の一覧で入力してください"; return null; }
    return list;
  }

  // {"責務":"JSON の欄を検査し、必要な項目が揃ったオブジェクトとして取り出す","処理":["needJsonObject でオブジェクトの形を検査する","必要な項目が無ければ、どの項目が足りないかを画面の文言にする"],"引数":{"op":"op の名前","v":"入力の値","key":"項目","keys":"必要な項目名の配列","e":"エラーの辞書"},"戻り値":"オブジェクト。誤りなら null（エラーに文言を入れる）","副作用":"なし","エラー":"なし（誤りは e に入る）"}
  function needJsonObjectWith(op, v, key, keys, e) {
    var obj = needJsonObject(op, v, key, e);
    if (!obj) { return null; }
    var missing = keys.filter(function (k) { return !(k in obj); });
    if (missing.length > 0) { e[key] = labelOf(op, key) + "に " + missing.join("・") + " がありません"; return null; }
    return obj;
  }

  // {"責務":"数の欄が下限より小さい時に画面の文言を入れる（空の欄は検査しない）","処理":["n が null なら何もしない","n が lo より小さければ文言を入れる"],"引数":{"n":"検査する数（null 可）","lo":"下限","key":"項目","e":"エラーの辞書"},"戻り値":"なし","副作用":"e に文言を入れることがある","エラー":"なし"}
  function checkMin(n, lo, key, e) {
    if (n === null || n === undefined) { return; }
    if (n < lo) { e[key] = lo + " 以上の数で入力してください"; }
  }

  // {"責務":"JSON の列の各件が、文字列の項目と有限の数の項目を持つオブジェクトかを確かめる（第十五陣の tsn・combo の一覧に使う）","処理":["needJsonList で列の形と空でないことを検査する","各件がオブジェクトで、文字列の項目が空でなく、数の項目が有限の数かを見る","合わなければ画面の文言を入れる"],"引数":{"op":"op の名前","v":"入力の値","key":"項目","strKeys":"空でない文字列の項目の名前の配列","numKeys":"有限の数の項目の名前の配列","e":"エラーの辞書"},"戻り値":"列。誤りなら null（エラーに文言を入れる）","副作用":"なし","エラー":"なし（誤りは e に入る）"}
  function needRecordList(op, v, key, strKeys, numKeys, e) {
    var list = needJsonList(op, v, key, e);
    if (!list) { return null; }
    var ok = list.every(function (r) {
      return !!r && typeof r === "object" && !Array.isArray(r) &&
        strKeys.every(function (k) { return isNonEmptyString(r[k]); }) &&
        numKeys.every(function (k) { return isFiniteNumber(r[k]); });
    });
    if (!ok) {
      e[key] = labelOf(op, key) + "は " + strKeys.concat(numKeys).join("・") + " を持つオブジェクトの一覧で入力してください";
      return null;
    }
    return list;
  }

  // {"責務":"JSON の欄を検査し、[キー, 値] の組の一覧として取り出す（各組は 2 要素で、キーは空でない文字列、値は second が真を返すものに限る）","処理":["needJsonList で一覧の形と空でないことを検査する","各組が 2 要素で、キーが空でない文字列かを確かめる","値を second で確かめる","合わなければ画面の文言を入れる"],"引数":{"op":"op の名前","v":"入力の値","key":"項目の名前","second":"値を確かめる関数（真偽を返す）","e":"エラーの辞書"},"戻り値":"組の一覧。誤りなら null（エラーに文言を入れる）","副作用":"なし","エラー":"なし（誤りは e に入る）"}
  function needPairList(op, v, key, second, e) {
    var list = needJsonList(op, v, key, e);
    if (!list) { return null; }
    var ok = list.every(function (p) {
      return Array.isArray(p) && p.length === 2 && isNonEmptyString(p[0]) && second(p[1]);
    });
    if (!ok) { e[key] = labelOf(op, key) + "は [キー, 値] の組の一覧で入力してください"; return null; }
    return list;
  }

  // op ごとの要求の作り方。誤りは e に入れ、要求は返す（誤りが無い時だけ使う）
  var BUILDERS = {
    // {"責務":"Modelfile の要求を作る（SYSTEM とパラメータは入力がある時だけ送る）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_modelfile: function (v, e) {
      var req = { gguf_path: needText("utility_modelfile", v, "gguf_path", e).trim() };
      var system = v && typeof v.system_prompt === "string" ? v.system_prompt : "";
      // SYSTEM の文は改行を含むので、空白だけの時を除いて本文のまま送る
      if (system.trim() !== "") { req.system_prompt = system; }
      if (strOf(v, "parameters") !== "") {
        var params = needJsonObject("utility_modelfile", v, "parameters", e);
        if (params) { req.parameters = params; }
      }
      return req;
    },
    // {"責務":"モデルカードの要求を作る（五つの項目はすべて空でない文字列）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_model_card_md: function (v, e) {
      var info = {};
      ["name", "base_model", "purpose", "data_summary", "limits"].forEach(function (k) {
        info[k] = needText("utility_model_card_md", v, k, e).trim();
      });
      return { info: info };
    },
    // {"責務":"学習率の候補比較の要求を作る（候補は数の列で 8 件以下、点数は数のオブジェクト）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_lr_pick: function (v, e) {
      var candidates = needJsonList("utility_lr_pick", v, "candidates", e);
      if (candidates && !candidates.every(isFiniteNumber)) { e.candidates = "学習率の候補は数で入力してください"; }
      if (candidates && candidates.length > 8) { e.candidates = "学習率の候補は 8 件以下で入力してください"; }
      var scores = needJsonObject("utility_lr_pick", v, "scores", e);
      if (scores && !Object.keys(scores).every(function (k) { return isFiniteNumber(scores[k]); })) {
        e.scores = "点数は数で入力してください";
      }
      return { candidates: candidates, scores: scores };
    },
    // {"責務":"出力の安定性の要求を作る（出力は文字列の列。比率は入力がある時だけ送り、正の数であることを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_stability: function (v, e) {
      var outputs = needJsonList("utility_stability", v, "outputs", e);
      if (outputs && !outputs.every(function (x) { return typeof x === "string"; })) { e.outputs = "出力は文字列の列で入力してください"; }
      var req = { outputs: outputs };
      if (strOf(v, "max_len_ratio") !== "") {
        var ratio = needNumber("utility_stability", v, "max_len_ratio", e);
        if (ratio !== null && !(ratio > 0)) { e.max_len_ratio = "比率は正の数で入力してください"; }
        req.max_len_ratio = ratio;
      }
      return req;
    },
    // {"責務":"単位換算の要求を作る","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_unit: function (v, e) {
      var value = needNumber("utility_unit", v, "value", e);
      // 単位の名前は前後の空白を除いて送る
      var src = needText("utility_unit", v, "src", e).trim();
      var dst = needText("utility_unit", v, "dst", e).trim();
      return { value: value, src: src, dst: dst };
    },
    // {"責務":"和暦の要求を作る（元号があれば和暦から西暦へ、なければ西暦から和暦へ）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_wareki: function (v, e) {
      var era = strOf(v, "era");
      var month = needInteger("utility_wareki", v, "month", e);
      var day = needInteger("utility_wareki", v, "day", e);
      var req;
      if (era === "") {
        var year = needInteger("utility_wareki", v, "year", e);
        req = { year: year, month: month, day: day };
      } else {
        // 元年は「元」の文字でも送れる（wareki.GANNEN と同じ）。それ以外は整数
        var yearText = strOf(v, "year");
        var yearValue = yearText === "元" ? "元" : needInteger("utility_wareki", v, "year", e);
        req = { era: era, year: yearValue, month: month, day: day };
      }
      return req;
    },
    // {"責務":"禁止語の一覧の要求を作る","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_terms: function (v, e) {
      var text = needText("utility_terms", v, "text", e);
      var pairs = needJsonList("utility_terms", v, "pairs", e);
      if (pairs) {
        var bad = pairs.some(function (p) { return !p || typeof p !== "object" || !isNonEmptyString(p.ban) || !isNonEmptyString(p.prefer); });
        if (bad) { e.pairs = "禁止語と推奨語は、ban と prefer に空でない文字列を入れてください"; }
      }
      return { text: text, pairs: pairs };
    },
    // {"責務":"伏せ字の要求を作る","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_redact: function (v, e) {
      return { text: needText("utility_redact", v, "text", e) };
    },
    // {"責務":"差分の要求を作る","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_diff: function (v, e) {
      var old = needText("utility_diff", v, "old", e);
      var neu = needText("utility_diff", v, "new", e);
      return { old: old, new: neu };
    },
    // {"責務":"位置情報の削除の要求を作る（base64 の形と大きさを先に見る）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_exif: function (v, e) {
      var b64 = needText("utility_exif", v, "data_b64", e);
      if (b64 !== "") {
        if (b64.length > MAX_EXIF_B64) { e.data_b64 = "画像が大きすぎます（base64 で 1 MiB まで）"; }
        else if (!BASE64_RE.test(b64) || b64.length % 4 !== 0) { e.data_b64 = "JPEG は base64 の文字列で入力してください"; }
      }
      return { data_b64: b64 };
    },
    // {"責務":"年表の要求を作る。mode が events なら出来事の一覧、text なら本文から日付を取り出す","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_timeline: function (v, e) {
      var mode = strOf(v, "mode");
      if (mode === "events") {
        var events = needJsonList("utility_timeline", v, "events", e);
        if (events) {
          var badItem = events.some(function (it) { return !it || typeof it !== "object" || !isRealDate(String(it.date)) || !isNonEmptyString(it.text); });
          if (badItem) { e.events = "出来事は date（YYYY-MM-DD の実在する日付）と text（空でない文字列）を入れてください"; }
        }
        return { events: events };
      }
      if (mode !== "text") { e.mode = "入力の種類は本文か出来事のどちらかを選んでください"; return {}; }
      return { text: needText("utility_timeline", v, "text", e) };
    },
    // {"責務":"GeoJSON の要約の要求を作る","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_geojson: function (v, e) {
      return { text: needText("utility_geojson", v, "text", e) };
    },
    // {"責務":"STL の要約の要求を作る","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_stl: function (v, e) {
      return { text: needText("utility_stl", v, "text", e) };
    },
    // {"責務":"発言の区間化の要求を作る（話者・開始秒・本文の形と、開始秒の昇順を確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_speaker_turns: function (v, e) {
      var list = needJsonList("utility_speaker_turns", v, "utterances", e);
      if (!list) { return {}; }
      var out = [];
      var prev = null;
      for (var i = 0; i < list.length; i++) {
        var u = list[i];
        if (!u || typeof u !== "object" || !isNonEmptyString(u.speaker) || !isFiniteNumber(u.start) || u.start < 0 || typeof u.text !== "string") {
          e.utterances = "発言は speaker（空でない文字列）・start（0 以上の数）・text（文字列）を入れてください（" + (i + 1) + " 件目）";
          return {};
        }
        if (prev !== null && u.start < prev) { e.utterances = "開始秒は前の発言より小さくならないように並べてください（" + (i + 1) + " 件目）"; return {}; }
        prev = u.start;
        out.push({ speaker: u.speaker, start: u.start, text: u.text });
      }
      return { utterances: out };
    },
    // {"責務":"片手の操作の並べ替えの要求を作る（name の重複と priority の整数を確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_one_hand_order: function (v, e) {
      var list = needJsonList("utility_one_hand_order", v, "actions", e);
      var hand = strOf(v, "handedness");
      if (hand !== "right" && hand !== "left") { e.handedness = "利き手は右手か左手を選んでください"; }
      if (!list) { return {}; }
      var seen = {};
      var out = [];
      for (var i = 0; i < list.length; i++) {
        var a = list[i];
        if (!a || typeof a !== "object" || !isNonEmptyString(a.name) || !isFiniteNumber(a.priority) || a.priority < 0 || Math.floor(a.priority) !== a.priority) {
          e.actions = "操作は name（空でない文字列）と priority（0 以上の整数）を入れてください（" + (i + 1) + " 件目）";
          return {};
        }
        if (seen[a.name]) { e.actions = "操作の name が重複しています: " + a.name; return {}; }
        seen[a.name] = true;
        out.push({ name: a.name, priority: a.priority });
      }
      return { actions: out, handedness: hand };
    },
    // {"責務":"注釈の配置の要求を作る（画面の大きさ・注釈の形・id の重複を確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_annotation_layout: function (v, e) {
      var width = needNumber("utility_annotation_layout", v, "width", e);
      var height = needNumber("utility_annotation_layout", v, "height", e);
      if (width !== null && width <= 0) { e.width = "画面の幅は正の数で入力してください"; }
      if (height !== null && height <= 0) { e.height = "画面の高さは正の数で入力してください"; }
      var list = needJsonList("utility_annotation_layout", v, "annotations", e);
      if (!list) { return {}; }
      var seen = {};
      var out = [];
      for (var i = 0; i < list.length; i++) {
        var n = list[i];
        var ok = n && typeof n === "object" && isNonEmptyString(n.id) && isFiniteNumber(n.x) && isFiniteNumber(n.y) &&
          isFiniteNumber(n.w) && n.w > 0 && isFiniteNumber(n.h) && n.h > 0;
        if (!ok) { e.annotations = "注釈は id（空でない文字列）・x・y（数）・w・h（正の数）を入れてください（" + (i + 1) + " 件目）"; return {}; }
        if (seen[n.id]) { e.annotations = "注釈の id が重複しています: " + n.id; return {}; }
        seen[n.id] = true;
        out.push({ id: n.id, x: n.x, y: n.y, w: n.w, h: n.h });
      }
      return { width: width, height: height, annotations: out };
    },
    // {"責務":"買い物リストの要求を作る（レシピの一覧と材料の形を確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_shopping: function (v, e) {
      var list = needJsonList("utility_shopping", v, "recipes", e);
      if (!list) { return {}; }
      var bad = list.some(function (r) {
        return !Array.isArray(r) || r.some(function (m) {
          return !m || typeof m !== "object" || !isNonEmptyString(m.name) || !isFiniteNumber(m.amount) || typeof m.unit !== "string";
        });
      });
      if (bad) { e.recipes = "レシピは材料の一覧の一覧で、材料は name（空でない文字列）・amount（数）・unit（文字列）を入れてください"; return {}; }
      return { recipes: list };
    },
    // {"責務":"単語帳の読込の要求を作る（本文は前後の空白を消さずに送る）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_flashcards_parse: function (v, e) {
      return { text: needText("utility_flashcards_parse", v, "text", e) };
    },
    // {"責務":"単語帳の書出しの要求を作る（カードの形を確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_flashcards_write: function (v, e) {
      var cards = needJsonList("utility_flashcards_write", v, "cards", e);
      if (!cards) { return {}; }
      var bad = cards.some(function (c) {
        return !c || typeof c !== "object" || typeof c.front !== "string" || typeof c.back !== "string" ||
          (c.note !== undefined && typeof c.note !== "string");
      });
      if (bad) { e.cards = "カードは front と back（文字列）を入れてください（note は省略できます）"; return {}; }
      return { cards: cards };
    },
    // {"責務":"締め切りまでの日数の要求を作る（日付の実在と休日の形を確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_deadline: function (v, e) {
      var today = strOf(v, "today");
      var deadline = strOf(v, "deadline");
      if (!isRealDate(today)) { e.today = "今日は YYYY-MM-DD の日付で入力してください"; }
      if (!isRealDate(deadline)) { e.deadline = "締め切りは YYYY-MM-DD の日付で入力してください"; }
      var holidays = needJsonArray("utility_deadline", v, "holidays", e);
      if (holidays && holidays.some(function (h) { return typeof h !== "string" || !isRealDate(h); })) {
        e.holidays = "休日は YYYY-MM-DD の文字列の一覧で入力してください";
      }
      if (Object.keys(e).length > 0) { return {}; }
      return { today: today, deadline: deadline, holidays: holidays };
    },
    // {"責務":"目次の要求を作る","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_toc: function (v, e) {
      return { markdown: needText("utility_toc", v, "markdown", e) };
    },
    // {"責務":"読みやすさの要求を作る","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_readability: function (v, e) {
      return { text: needText("utility_readability", v, "text", e) };
    },
    // {"責務":"表の検査の要求を作る","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_table_check: function (v, e) {
      return { markdown: needText("utility_table_check", v, "markdown", e) };
    },
    // {"責務":"長文の分割の要求を作る（字数の範囲と、重ねる字数が最大字数より小さいかを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_chunks: function (v, e) {
      var text = needText("utility_chunks", v, "text", e);
      var maxChars = needInteger("utility_chunks", v, "max_chars", e);
      var overlap = needInteger("utility_chunks", v, "overlap", e);
      if (maxChars !== null && maxChars < 1) { e.max_chars = "1 区間の最大字数は 1 以上で入力してください"; }
      if (overlap !== null && overlap < 0) { e.overlap = "重ねる字数は 0 以上で入力してください"; }
      if (maxChars !== null && overlap !== null && overlap >= maxChars) { e.overlap = "重ねる字数は 1 区間の最大字数より小さくしてください"; }
      return { text: text, max_chars: maxChars, overlap: overlap };
    },
    // {"責務":"JSONL の検査の要求を作る（必須キーの形と文字数の上限を確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_jsonl: function (v, e) {
      var text = needText("utility_jsonl", v, "text", e);
      var keys = needJsonArray("utility_jsonl", v, "required_keys", e);
      if (keys && keys.some(function (k) { return typeof k !== "string" || k === ""; })) {
        e.required_keys = "必須キーは空でない文字列の一覧で入力してください";
      }
      var maxChars = needInteger("utility_jsonl", v, "max_chars", e);
      if (maxChars !== null && maxChars < 1) { e.max_chars = "値の文字数の上限は 1 以上で入力してください"; }
      return { text: text, required_keys: keys || [], max_chars: maxChars };
    },
    // {"責務":"説明文の作成の要求を作る（config の name と metrics の値の数を確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_model_card: function (v, e) {
      var config = needJsonObject("utility_model_card", v, "config", e);
      var metrics = needJsonObject("utility_model_card", v, "metrics", e);
      if (config && !isNonEmptyString(config.name)) { e.config = "学習の設定には name（空でない文字列）を入れてください"; }
      if (metrics && Object.keys(metrics).some(function (k) { return !isFiniteNumber(metrics[k]); })) {
        e.metrics = "評価結果の値は数で入力してください";
      }
      if (Object.keys(e).length > 0) { return {}; }
      return { config: config, metrics: metrics };
    },
    // {"責務":"損失の傾きの要求を作る（損失の数・平均の個数・変化の上限の範囲を確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_loss_trend: function (v, e) {
      var losses = needJsonList("utility_loss_trend", v, "losses", e);
      var windowSize = needInteger("utility_loss_trend", v, "window", e);
      var flat = needNumber("utility_loss_trend", v, "flat_ratio", e);
      if (losses && losses.some(function (x) { return !isFiniteNumber(x); })) { e.losses = "損失は数の一覧で入力してください"; }
      if (windowSize !== null && windowSize < 1) { e.window = "平均を取る個数は 1 以上で入力してください"; }
      if (flat !== null && flat <= 0) { e.flat_ratio = "止まったとみなす変化の上限は 0 より大きい数で入力してください"; }
      if (Object.keys(e).length > 0) { return {}; }
      return { losses: losses, window: windowSize, flat_ratio: flat };
    },
    // {"責務":"反復練習の間隔の要求を作る（直前の間隔・連続正答数の範囲と、正答か誤答かを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_spaced: function (v, e) {
      var prev = needInteger("utility_spaced", v, "prev_interval", e);
      var streak = needInteger("utility_spaced", v, "streak", e);
      var c = strOf(v, "correct");
      if (c !== "true" && c !== "false") { e.correct = "正答か誤答かを選んでください"; }
      if (prev !== null && prev < 0) { e.prev_interval = "直前の間隔は 0（初回）か 1 以上で入力してください"; }
      if (streak !== null && streak < 0) { e.streak = "連続正答数は 0 以上で入力してください"; }
      if (Object.keys(e).length > 0) { return {}; }
      return { prev_interval: prev, correct: c === "true", streak: streak };
    },
    // {"責務":"プリセットの提案の要求を作る（用途と資源の数の範囲を確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_preset: function (v, e) {
      var use = needText("utility_preset", v, "use", e).trim();
      var ram = needNumber("utility_preset", v, "ram_gb", e);
      var vram = needNumber("utility_preset", v, "vram_gb", e);
      if (ram !== null && ram < 0) { e.ram_gb = "メモリは 0 以上の数で入力してください"; }
      if (vram !== null && vram < 0) { e.vram_gb = "VRAM は 0 以上の数で入力してください"; }
      if (Object.keys(e).length > 0) { return {}; }
      return { use: use, ram_gb: ram, vram_gb: vram };
    },
    // {"責務":"文献の検索の要求を作る（検索語と欄の名前を確かめる。本文は前後の空白を消さずに送る）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_biblio_search: function (v, e) {
      var text = needText("utility_biblio_search", v, "text", e);
      var query = needText("utility_biblio_search", v, "query", e).trim();
      var field = strOf(v, "field");
      if (["title", "author", "year"].indexOf(field) < 0) { e.field = "検索する欄は題名・著者・年のどれかを選んでください"; }
      if (Object.keys(e).length > 0) { return {}; }
      return { text: text, query: query, field: field };
    },
    // {"責務":"参考文献の書式の要求を作る（題名・著者の形・発行年の範囲を確かめる。掲載先は空なら送らない）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_biblio_format: function (v, e) {
      var title = needText("utility_biblio_format", v, "title", e).trim();
      var authors = needJsonArray("utility_biblio_format", v, "authors", e);
      if (authors && authors.some(function (a) { return typeof a !== "string"; })) {
        e.authors = "著者は文字列の一覧（[ ]で囲む）で入力してください";
      }
      var year = needInteger("utility_biblio_format", v, "year", e);
      if (year !== null && (year < 1000 || year > 9999)) { e.year = "発行年は 4 桁の数で入力してください"; }
      var venue = strOf(v, "venue");
      if (Object.keys(e).length > 0) { return {}; }
      var item = { title: title, authors: authors, year: year };
      if (venue !== "") { item.venue = venue; }
      return { item: item };
    },
    // {"責務":"番号の検査の要求を作る（本文は前後の空白を消さずに送る）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_code_check: function (v, e) {
      return { text: needText("utility_code_check", v, "text", e) };
    },
    // {"責務":"バーコードの読取の要求を作る（一行の明暗の列を取り、0 と 1 以外の要素を拒否する）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_barcode: function (v, e) {
      var bits = needJsonList("utility_barcode", v, "bits", e);
      if (bits && bits.some(function (x) { return x !== 0 && x !== 1; })) {
        e.bits = "明暗の列は 0 と 1 だけで入力してください";
      }
      return { bits: bits };
    },
    // {"責務":"楽譜の移調の要求を作る（音名の文字列と、-24 から 24 の整数の半音数を確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_transpose: function (v, e) {
      var text = needText("utility_transpose", v, "text", e);
      var semitones = needInteger("utility_transpose", v, "semitones", e);
      if (semitones !== null && (semitones < -24 || semitones > 24)) {
        e.semitones = "移調の半音数は -24 から 24 の整数で入力してください";
      }
      return { text: text, semitones: semitones };
    },
    // {"責務":"字幕の時間割りの要求を作る（訳文は文字列の列、総時間は 0 より大きい数、一行の最大文字数は 1 以上の整数）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_captions: function (v, e) {
      var sentences = needJsonList("utility_captions", v, "sentences", e);
      if (sentences && sentences.some(function (x) { return typeof x !== "string"; })) {
        e.sentences = "訳文は文字列の一覧（[ ]で囲む）で入力してください";
      }
      var total = needNumber("utility_captions", v, "total_seconds", e);
      if (total !== null && total <= 0) { e.total_seconds = "総時間は 0 より大きい数で入力してください"; }
      var maxChars = needInteger("utility_captions", v, "max_chars", e);
      if (maxChars !== null && maxChars < 1) { e.max_chars = "一行の最大文字数は 1 以上で入力してください"; }
      return { sentences: sentences, total_seconds: total, max_chars: maxChars };
    },
    // {"責務":"楽譜の音符の読取の要求を作る（MusicXML の本文は前後の空白を消さずに送る）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_musicxml_read: function (v, e) {
      return { xml_text: needText("utility_musicxml_read", v, "xml_text", e) };
    },
    // {"責務":"文献の検索要求を作る（題名は必須、著者は省略可、件数は 1 から 100 の整数かを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_crossref_query: function (v, e) {
      var title = needText("utility_crossref_query", v, "title", e).trim();
      var author = strOf(v, "author");
      var rows = needInteger("utility_crossref_query", v, "rows", e);
      if (rows !== null && (rows < 1 || rows > 100)) { e.rows = "取得する件数は 1 から 100 の整数で入力してください"; }
      if (Object.keys(e).length > 0) { return {}; }
      return { title: title, author: author, rows: rows };
    },
    // {"責務":"バーコードの行の切出しの要求を作る（行の列は同じ長さで、各値は 0 から 255 の整数かを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_barcode_scan: function (v, e) {
      var gray = needJsonList("utility_barcode_scan", v, "gray", e);
      if (!gray) { return {}; }
      var width = null;
      var bad = gray.some(function (r) {
        if (!Array.isArray(r) || r.length === 0) { return true; }
        if (width === null) { width = r.length; }
        return r.length !== width || r.some(function (x) { return typeof x !== "number" || Math.floor(x) !== x || x < 0 || x > 255; });
      });
      if (bad) { e.gray = "輝度は 0 から 255 の整数の行の列で、行の長さを揃えて入力してください"; return {}; }
      return { gray: gray };
    },
    // {"責務":"MoE の書出し計画の要求を作る（層の番号は 0 以上、expert の数は 1 以上の整数かを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_moe_gguf_plan: function (v, e) {
      var layer = needInteger("utility_moe_gguf_plan", v, "layer", e);
      var count = needInteger("utility_moe_gguf_plan", v, "expert_count", e);
      if (layer !== null && layer < 0) { e.layer = "層の番号は 0 以上の整数で入力してください"; }
      if (count !== null && count < 1) { e.expert_count = "expert の数は 1 以上の整数で入力してください"; }
      if (Object.keys(e).length > 0) { return {}; }
      return { layer: layer, expert_count: count };
    },
    // {"責務":"同時通訳の段の実行の要求を作る（区間の列は空でない一覧かを確かめる。段の関数は画面からは送れない）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_interp_pipeline: function (v, e) {
      var segments = needJsonList("utility_interp_pipeline", v, "segments", e);
      if (!segments) { return {}; }
      return { segments: segments };
    },
    // {"責務":"振付のステップ列の読取の要求を作る（本文は前後の空白を消さずに送る）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_choreo_steps: function (v, e) {
      return { text: needText("utility_choreo_steps", v, "text", e) };
    },
    // {"責務":"楽譜の ABC 変換の要求を作る（音符の列は空でない一覧で、各要素は辞書かを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_musicxml_to_abc: function (v, e) {
      var notes = needJsonList("utility_musicxml_to_abc", v, "notes", e);
      if (!notes) { return {}; }
      if (notes.some(function (n) { return !n || typeof n !== "object" || Array.isArray(n); })) {
        e.notes = "音符は一つずつ { } で囲んだ JSON のオブジェクトで入力してください";
        return {};
      }
      return { notes: notes };
    },
    // {"責務":"文献の BibTeX 変換の要求を作る（項目は { } で囲んだ JSON のオブジェクトかを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_crossref_to_bibtex: function (v, e) {
      var item = needJsonObject("utility_crossref_to_bibtex", v, "item", e);
      if (!item) { return {}; }
      return { item: item };
    },
    // {"責務":"勝敗の集計の要求を作る（勝敗は win・loss・draw の列かを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_win_record: function (v, e) {
      var results = needJsonList("utility_win_record", v, "results", e);
      if (results && results.some(function (x) { return ["win", "loss", "draw"].indexOf(x) < 0; })) {
        e.results = "勝敗は \"win\"・\"loss\"・\"draw\" のいずれかで入力してください";
      }
      return { results: results };
    },
    // {"責務":"風向と風力階級の要求を作る（風向は 0 から 360 の数、風速は 0 以上の数かを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_wind: function (v, e) {
      var deg = needNumber("utility_wind", v, "deg", e);
      if (deg !== null && (deg < 0 || deg > 360)) { e.deg = "風向は 0 から 360 の数で入力してください"; }
      var ms = needNumber("utility_wind", v, "ms", e);
      if (ms !== null && ms < 0) { e.ms = "風速は 0 以上の数で入力してください"; }
      return { deg: deg, ms: ms };
    },
    // {"責務":"出席の集計の要求を作る（出欠は { } で囲んだ JSON のオブジェクトかを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_attendance: function (v, e) {
      return { records: needJsonObject("utility_attendance", v, "records", e) };
    },
    // {"責務":"期間の日数と年月の差の要求を作る（開始日と終了日は実在する日付で、終了日は開始日以降かを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_period_span: function (v, e) {
      var start = needText("utility_period_span", v, "start", e).trim();
      var end = needText("utility_period_span", v, "end", e).trim();
      if (start !== "" && !isRealDate(start)) { e.start = "開始日は実在する YYYY-MM-DD の日付で入力してください"; }
      if (end !== "" && !isRealDate(end)) { e.end = "終了日は実在する YYYY-MM-DD の日付で入力してください"; }
      if (!e.start && !e.end && end < start) { e.end = "終了日は開始日以降で入力してください"; }
      return { start: start, end: end };
    },
    // {"責務":"曲目の並べ替えの要求を作る（各曲は [曲名, 季節, 分数] の三つの要素かを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_setlist: function (v, e) {
      var songs = needJsonList("utility_setlist", v, "songs", e);
      if (songs && !rowsShaped(songs, 3)) { e.songs = "曲は [曲名, 季節, 分数] の列で入力してください"; }
      return { songs: songs };
    },
    // {"責務":"番号の検査と採番の要求を作る（番号は文字列の列、桁数は 1 以上の整数かを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_serial: function (v, e) {
      var items = needJsonList("utility_serial", v, "items", e);
      if (items && items.some(function (x) { return typeof x !== "string"; })) { e.items = "番号は文字列の一覧で入力してください"; }
      var width = needInteger("utility_serial", v, "width", e);
      if (width !== null && width < 1) { e.width = "桁数は 1 以上の整数で入力してください"; }
      return { items: items, width: width };
    },
    // {"責務":"歩留まりの集計の要求を作る（各行は [投入量, 産出量] の二つの数かを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_yield: function (v, e) {
      var items = needJsonList("utility_yield", v, "items", e);
      if (items && !rowsShaped(items, 2)) { e.items = "投入量と産出量は [投入量, 産出量] の数の列で入力してください"; }
      return { items: items };
    },
    // {"責務":"練習のペースの要求を作る（各行は { } で囲んだオブジェクトかを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_sport_pace: function (v, e) {
      var rows = needJsonList("utility_sport_pace", v, "rows", e);
      if (rows && !objectRows(rows)) { e.rows = "練習の行は { } で囲んだオブジェクトの列で入力してください"; }
      return { rows: rows };
    },
    // {"責務":"修理の記録と保証期限の要求を作る（行はオブジェクトの列、基準日は実在する日付かを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_repair_log: function (v, e) {
      var rows = needJsonList("utility_repair_log", v, "rows", e);
      if (rows && !objectRows(rows)) { e.rows = "修理の行は { } で囲んだオブジェクトの列で入力してください"; }
      var asOf = needText("utility_repair_log", v, "as_of", e).trim();
      if (asOf !== "" && !isRealDate(asOf)) { e.as_of = "基準日は実在する YYYY-MM-DD の日付で入力してください"; }
      return { rows: rows, as_of: asOf };
    },
    // {"責務":"読書の一覧の要求を作る（CSV の本文は前後の空白を消さずに送る）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_reading_list: function (v, e) {
      return { text: needText("utility_reading_list", v, "text", e) };
    },
    // {"責務":"額の外寸と材料の要求を作る（作品・マット・見付け・材料は 0 より大きい数、刃の幅は 0 以上の数かを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_frame_size: function (v, e) {
      var op = "utility_frame_size";
      var workW = needNumber(op, v, "work_w_mm", e);
      var workH = needNumber(op, v, "work_h_mm", e);
      var mat = needNumber(op, v, "mat_mm", e);
      var face = needNumber(op, v, "face_mm", e);
      var bar = needNumber(op, v, "bar_mm", e);
      var kerf = needNumber(op, v, "kerf_mm", e);
      [["work_w_mm", workW], ["work_h_mm", workH], ["mat_mm", mat], ["face_mm", face], ["bar_mm", bar]].forEach(function (p) {
        if (p[1] !== null && p[1] <= 0) { e[p[0]] = labelOf(op, p[0]) + "は 0 より大きい数で入力してください"; }
      });
      if (kerf !== null && kerf < 0) { e.kerf_mm = "切断の刃の幅は 0 以上の数で入力してください"; }
      return { work_w_mm: workW, work_h_mm: workH, mat_mm: mat, face_mm: face, bar_mm: bar, kerf_mm: kerf };
    },
    // {"責務":"観測の記録の要求を作る（観測は [日付, 対象名, 天候] の列、確かめたい対象は文字列の列かを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_observation_log: function (v, e) {
      var rows = needJsonList("utility_observation_log", v, "rows", e);
      if (rows && !rowsShaped(rows, 3)) { e.rows = "観測の行は [日付, 対象名, 天候] の列で入力してください"; }
      var targets = needJsonList("utility_observation_log", v, "targets", e);
      if (targets && targets.some(function (x) { return typeof x !== "string"; })) { e.targets = "確かめたい対象は文字列の一覧で入力してください"; }
      return { rows: rows, targets: targets };
    },
    // {"責務":"校正の指摘の一覧の要求を作る（各行は [行番号, 指摘, 状態] の三つの要素かを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_proof_log: function (v, e) {
      var rows = needJsonList("utility_proof_log", v, "rows", e);
      if (rows && !rowsShaped(rows, 3)) { e.rows = "指摘の行は [行番号, 指摘, 状態] の列で入力してください"; }
      return { rows: rows };
    },
    // {"責務":"工程ごとの時間の要求を作る（各行は [工程名, 所要時間（分）] の二つの要素かを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_process_log: function (v, e) {
      var rows = needJsonList("utility_process_log", v, "rows", e);
      if (rows && !rowsShaped(rows, 2)) { e.rows = "工程の行は [工程名, 所要時間（分）] の列で入力してください"; }
      return { rows: rows };
    },
    // {"責務":"発注が必要な品目の要求を作る（各行は [品目, 在庫数, 最低在庫, 発注の単位] の四つの要素かを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_reorder_list: function (v, e) {
      var rows = needJsonList("utility_reorder_list", v, "rows", e);
      if (rows && !rowsShaped(rows, 4)) { e.rows = "在庫の行は [品目, 在庫数, 最低在庫, 発注の単位] の列で入力してください"; }
      return { rows: rows };
    },
    // {"責務":"売上の期間集計の要求を作る（行は [日付, 店, 金額]、期間は [開始日, 終了日] の列かを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_sales_period: function (v, e) {
      var rows = needJsonList("utility_sales_period", v, "rows", e);
      if (rows && !rowsShaped(rows, 3)) { e.rows = "売上の行は [日付, 店, 金額] の列で入力してください"; }
      var current = needJsonList("utility_sales_period", v, "current", e);
      if (current && !rowsShaped([current], 2)) { e.current = "今の期間は [開始日, 終了日] で入力してください"; }
      var previous = needJsonList("utility_sales_period", v, "previous", e);
      if (previous && !rowsShaped([previous], 2)) { e.previous = "前の期間は [開始日, 終了日] で入力してください"; }
      return { rows: rows, current: current, previous: previous };
    },
    // {"責務":"注文の一覧と合計の要求を作る（各行は [番号, 日付, 品目, 数量] の四つの要素かを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_order_slip: function (v, e) {
      var rows = needJsonList("utility_order_slip", v, "rows", e);
      if (rows && !rowsShaped(rows, 4)) { e.rows = "注文の行は [番号, 日付, 品目, 数量] の列で入力してください"; }
      return { rows: rows };
    },
    // {"責務":"文書の区間分けの要求を作る（文書は {name, text} の列。字数は空なら省き、既定の 2000 と 200 で重なりを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_text_chunks: function (v, e) {
      var files = needJsonList("utility_text_chunks", v, "files", e);
      if (files && !objectRows(files)) { e.files = "文書の列は {name, text} のオブジェクトの列で入力してください"; }
      var req = { files: files };
      var maxChars = strOf(v, "max_chars") === "" ? null : needInteger("utility_text_chunks", v, "max_chars", e);
      var overlap = strOf(v, "overlap") === "" ? null : needInteger("utility_text_chunks", v, "overlap", e);
      if (maxChars !== null && maxChars < 1) { e.max_chars = "1 区間の最大字数は 1 以上で入力してください"; }
      if (overlap !== null && overlap < 0) { e.overlap = "重ねる字数は 0 以上で入力してください"; }
      var effMax = maxChars !== null ? maxChars : 2000;
      var effOverlap = overlap !== null ? overlap : 200;
      if (effOverlap >= effMax) { e.overlap = "重ねる字数は 1 区間の最大字数より小さくしてください"; }
      if (maxChars !== null) { req.max_chars = maxChars; }
      if (overlap !== null) { req.overlap = overlap; }
      return req;
    },
    // {"責務":"コードの学習データ化の要求を作る（各要素は {path, text} のオブジェクトかを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_code_records: function (v, e) {
      var files = needJsonList("utility_code_records", v, "files", e);
      if (files && !objectRows(files)) { e.files = "コードの列は {path, text} のオブジェクトの列で入力してください"; }
      return { files: files };
    },
    // {"責務":"ルールの組の要求を作る（各ルールは {rule, examples} のオブジェクトかを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_rule_pairs: function (v, e) {
      var rules = needJsonList("utility_rule_pairs", v, "rules", e);
      if (rules && !objectRows(rules)) { e.rules = "ルールの列は {rule, examples} のオブジェクトの列で入力してください"; }
      return { rules: rules };
    },
    // {"責務":"翻訳の検査の要求を作る（改行で行に分け、末尾の改行による空の行は除く。空行の中の誤りは検査の結果に出す）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書（lines は文字列の列）"}
    utility_translation_check: function (v, e) {
      var raw = needText("utility_translation_check", v, "lines", e);
      var lines = raw.replace(/\r\n/g, "\n").split("\n");
      if (lines.length > 0 && lines[lines.length - 1] === "") { lines.pop(); }
      return { lines: lines };
    },
    // {"責務":"ひな形の差し込みの要求を作る（名前は選択肢の中か、値は文字列の値の辞書かを確かめる）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_template_render: function (v, e) {
      var name = strOf(v, "name");
      if (name === "") { e.name = "ひなを選んでください"; }
      else if (TEMPLATE_NAMES.indexOf(name) < 0) { e.name = "ひなの名前が正しくありません"; }
      var values = needJsonObject("utility_template_render", v, "values", e);
      if (values && !Object.keys(values).every(function (k) { return typeof values[k] === "string"; })) {
        e.values = "差し込みの値は文字列にしてください";
      }
      return { name: name, values: values };
    },
    // {"責務":"ひな形の名前の一覧の要求を作る（入力は無いので、空の要求を返す）","引数":{"v":"入力の値（使わない）","e":"エラーの辞書（使わない）"},"戻り値":"空の要求の辞書"}
    utility_template_names: function () {
      return {};
    },
    // {"責務":"記録の表の要求を作る（records は {列: 値} の列、columns は文字列の列、format は markdown か csv）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_records_table: function (v, e) {
      var records = needJsonList("utility_records_table", v, "records", e);
      if (records && !objectRows(records)) { e.records = "記録は {列の名前: 値} のオブジェクトの列で入力してください"; }
      var columns = needJsonList("utility_records_table", v, "columns", e);
      if (columns && !columns.every(function (c) { return typeof c === "string"; })) {
        e.columns = "列の名前は文字列の列で入力してください";
      }
      var format = strOf(v, "format");
      if (format !== "markdown" && format !== "csv") { e.format = "形式は Markdown か CSV で選んでください"; }
      return { records: records, columns: columns, format: format };
    },
    // {"責務":"用語集の検査の要求を作る（対訳の列は {source, target} の文字列の組、用語集は空でない文字列の辞書）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書（pairs・glossary）","副作用":"なし","エラー":"なし（誤りは e に入る）"}
    utility_glossary_check: function (v, e) {
      var pairs = needJsonList("utility_glossary_check", v, "pairs", e);
      if (pairs) {
        var badPair = pairs.some(function (p) {
          return !p || typeof p !== "object" || Array.isArray(p) || Object.keys(p).sort().join(",") !== "source,target"
            || typeof p.source !== "string" || typeof p.target !== "string";
        });
        if (badPair) { e.pairs = "対訳は source と target の二つの文字列だけを持つ {} で入力してください"; }
      }
      var glossary = needJsonObject("utility_glossary_check", v, "glossary", e);
      if (glossary) {
        var badTerm = Object.keys(glossary).some(function (k) {
          return k === "" || !isNonEmptyString(glossary[k]);
        });
        if (badTerm) { e.glossary = "用語集は、原語と訳語を空でない文字列で入力してください"; }
      }
      return { pairs: pairs, glossary: glossary };
    },
    // {"責務":"校正の差分の要求を作る（原文と修正文の本文を、前後の空白を消さずに送る）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書（original・revised）","副作用":"なし","エラー":"なし（誤りは e に入る）"}
    utility_proofread_diff: function (v, e) {
      var original = needText("utility_proofread_diff", v, "original", e);
      var revised = needText("utility_proofread_diff", v, "revised", e);
      return { original: original, revised: revised };
    },
    // {"責務":"対訳データの統計の要求を作る（対訳の組の列を JSON で受け、各組が二つの文字列であるかを確かめる）","処理":["欄が空なら誤り（空の列は通さない）","JSON として読めて配列か確かめる。読めなければ画面の文言","各組が長さ 2 の配列で、要素が両方とも文字列かを確かめる"],"引数":{"v":"入力の値（pairs の文字列）","e":"エラーの辞書"},"戻り値":"要求の辞書（pairs: 組の配列）","副作用":"なし","エラー":"なし（誤りは e に入る。JSON として読めない時は止める）"}
    utility_pair_stats: function (v, e) {
      var s = strOf(v, "pairs");
      if (s === "") { e.pairs = "対訳の組を入力してください"; return { pairs: null }; }
      var parsed;
      try { parsed = JSON.parse(s); } catch (err) { e.pairs = "対訳の組は JSON の形で入力してください"; return { pairs: null }; }
      if (!Array.isArray(parsed)) { e.pairs = "対訳の組は一覧（[ ]で囲む）で入力してください"; return { pairs: null }; }
      var bad = parsed.some(function (p) {
        return !Array.isArray(p) || p.length !== 2 || typeof p[0] !== "string" || typeof p[1] !== "string";
      });
      if (bad) { e.pairs = "各組は [原文, 訳文] の二つの文字列で入力してください"; }
      return { pairs: parsed };
    },
    // {"責務":"規則表の検査の要求を作る（行の JSON の列を受け、各行がオブジェクトかを確かめる。行の中の空の項目は op の検査の結果に出す）","処理":["JSON の列として読む（空の欄は必須の誤りにする。他の必須の一覧欄と同じ）","各行がオブジェクトかを確かめ、外れたら誤りにする"],"引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書（rows）"}
    utility_rule_table_check: function (v, e) {
      var rows = needJsonList("utility_rule_table_check", v, "rows", e); // 空の欄は要求を作らない（欄がすべて空の時は送らない、の統一規則）
      if (rows && !objectRows(rows)) { e.rows = "各行は { } で囲んだオブジェクトで入力してください"; }
      return { rows: rows };
    },
    // {"責務":"画像から説明文（img2txt）の要求を作る（model_dir は空でない文字列、pixels は濃淡の二次元配列の JSON、max_new_tokens は 1 以上の整数）","処理":["model_dir を空でない文字列として読む","pixels を JSON の一覧として読み、濃淡の画素の形を確かめる","max_new_tokens を整数として読み、1 以上かを確かめる"],"引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書（model_dir・pixels・max_new_tokens）","副作用":"なし","エラー":"誤りは e に入る"}
    utility_img2txt_op: function (v, e) {
      var modelDir = needText("utility_img2txt_op", v, "model_dir", e).trim();
      var pixels = needJsonList("utility_img2txt_op", v, "pixels", e);
      if (pixels && !grayPixelsOk(pixels)) {
        e.pixels = "画素は 0〜255 の整数の二次元配列（縦横は 4 の倍数、行の長さはそろえる）で入力してください";
      }
      var maxTokens = needInteger("utility_img2txt_op", v, "max_new_tokens", e);
      if (maxTokens !== null && maxTokens < 1) { e.max_new_tokens = "1 以上の整数で入力してください"; }
      return { model_dir: modelDir, pixels: pixels, max_new_tokens: maxTokens };
    },
    // ふりがな（U2001）の要求を作る（本文は空でない文字列として受ける）
    utility_ruby_op: function (v, e) {
      var text = needText("utility_ruby_op", v, "text", e);
      return { text: text };
    },
    // 字幕の書き出し（U2003）の要求を作る（区間の列は各件がオブジェクトかを確かめる。時刻の検査は画面の外の処理に任せる）
    utility_srt_out_op: function (v, e) {
      var cues = needJsonList("utility_srt_out_op", v, "cues", e);
      if (cues && !objectRows(cues)) { e.cues = "各区間は { } で囲んだオブジェクトで入力してください"; }
      return { cues: cues };
    },
    // 文献の引用形式（U2004）の要求を作る（文献の列は各件がオブジェクトかを確かめる。key と type の形式は処理の側で検査する）
    utility_bibtex_out_op: function (v, e) {
      var entries = needJsonList("utility_bibtex_out_op", v, "entries", e);
      if (entries && !objectRows(entries)) { e.entries = "各文献は { } で囲んだオブジェクトで入力してください"; }
      return { entries: entries };
    },
    // 段ボール一覧（第百一陣）の要求を作る（行の JSON の列を受け、各行がオブジェクトかを確かめる）
    utility_moving_boxes_op: function (v, e) {
      var rows = needJsonList("utility_moving_boxes_op", v, "rows", e);
      if (rows && !objectRows(rows)) { e.rows = "各行は { } で囲んだオブジェクトで入力してください"; }
      return { rows: rows };
    },
    // 返却期限切れ（第百一陣）の要求を作る（貸し出しの列は各件がオブジェクトかを確かめ、今日の日付は文字列として受ける）
    utility_rental_due_op: function (v, e) {
      var loans = needJsonList("utility_rental_due_op", v, "loans", e);
      if (loans && !objectRows(loans)) { e.loans = "各貸し出しは { } で囲んだオブジェクトで入力してください"; }
      var today = needText("utility_rental_due_op", v, "today", e);
      return { loans: loans, today: today };
    },
    // バッチ幅の見積もりの要求を作る（空きの量と一件の量は整数。予約の量は入力がある時だけ送る）
    utility_batch_fit_op: function (v, e) {
      var req = {
        free_bytes: needInteger("utility_batch_fit_op", v, "free_bytes", e),
        bytes_per_sample: needInteger("utility_batch_fit_op", v, "bytes_per_sample", e)
      };
      if (strOf(v, "reserve_bytes") !== "") { req.reserve_bytes = needInteger("utility_batch_fit_op", v, "reserve_bytes", e); }
      return req;
    },
    // 括弧の釣り合いの要求を作る（本文を入力のまま送る）
    utility_bracket_balance_op: function (v, e) {
      return { text: needText("utility_bracket_balance_op", v, "text", e) };
    },
    // 文字の分割の要求を作る（分け方は split か inventory）
    utility_char_split_op: function (v, e) {
      var text = needText("utility_char_split_op", v, "text", e);
      var mode = needChoice("utility_char_split_op", v, "mode", ["split", "inventory"], e);
      return { text: text, mode: mode };
    },
    // 1 文字の文字種の判定の要求を作る（一文字だけを受け付ける）
    utility_classify_char_op: function (v, e) {
      var ch = needText("utility_classify_char_op", v, "ch", e);
      if (ch !== "" && Array.from(ch).length !== 1) { e.ch = labelOf("utility_classify_char_op", "ch") + "は 1 文字で入力してください"; }
      return { ch: ch };
    },
    // 閉じ括弧の補いの要求を作る（本文を入力のまま送る）
    utility_close_brackets_suffix_op: function (v, e) {
      return { text: needText("utility_close_brackets_suffix_op", v, "text", e) };
    },
    // コメントの除去の要求を作る（言語は python・javascript・c のいずれか）
    utility_code_comment_strip_op: function (v, e) {
      var language = needChoice("utility_code_comment_strip_op", v, "language", ["python", "javascript", "c"], e);
      var text = needText("utility_code_comment_strip_op", v, "text", e);
      return { text: text, language: language };
    },
    // 字句の分割の要求を作る（コードの本文を入力のまま送る）
    utility_code_token_split_op: function (v, e) {
      return { text: needText("utility_code_token_split_op", v, "text", e) };
    },
    // CSV の列数の検査の要求を作る（区切り文字は入力がある時だけ送り、1 文字に限る）
    utility_csv_column_consistency_op: function (v, e) {
      var text = needText("utility_csv_column_consistency_op", v, "text", e);
      var req = { text: text };
      var d = v && typeof v.delimiter === "string" ? v.delimiter : "";
      if (d !== "") {
        if (Array.from(d).length !== 1) { e.delimiter = labelOf("utility_csv_column_consistency_op", "delimiter") + "は 1 文字で入力してください"; }
        else { req.delimiter = d; }
      }
      return req;
    },
    // 日付の日本語表記の要求を作る（年・月・日は整数）
    utility_date_format_ja_op: function (v, e) {
      var year = needInteger("utility_date_format_ja_op", v, "year", e);
      var month = needInteger("utility_date_format_ja_op", v, "month", e);
      var day = needInteger("utility_date_format_ja_op", v, "day", e);
      return { year: year, month: month, day: day };
    },
    // 度分秒から十進度への要求を作る（度と分は整数、秒は数、方位は N・S・E・W のいずれか）
    utility_dms_to_decimal_op: function (v, e) {
      var degrees = needInteger("utility_dms_to_decimal_op", v, "degrees", e);
      var minutes = needInteger("utility_dms_to_decimal_op", v, "minutes", e);
      var seconds = needNumber("utility_dms_to_decimal_op", v, "seconds", e);
      var hemisphere = needChoice("utility_dms_to_decimal_op", v, "hemisphere", ["N", "S", "E", "W"], e);
      return { degrees: degrees, minutes: minutes, seconds: seconds, hemisphere: hemisphere };
    },
    // 残り時間の見積もりの要求を作る（完了と全体の段数は整数、経過時間は数）
    utility_eta_op: function (v, e) {
      var done = needInteger("utility_eta_op", v, "done_steps", e);
      var total = needInteger("utility_eta_op", v, "total_steps", e);
      var elapsed = needNumber("utility_eta_op", v, "elapsed_s", e);
      return { done_steps: done, total_steps: total, elapsed_s: elapsed };
    },
    // 書出しファイル名の要求を作る（モデルの名前と版は前後の空白を除いて送る）
    utility_export_filename_op: function (v, e) {
      var model = needText("utility_export_filename_op", v, "model", e).trim();
      var version = needText("utility_export_filename_op", v, "version", e).trim();
      return { model: model, version: version };
    },
    // {"責務":"利用者の保存先の要求を作る（操作は add・list・root_of のいずれか。list 以外は名前、add は保存先も必要）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書（エラーがあれば空）"}
    utility_local_profiles_op: function (v, e) {
      var action = strOf(v, "action");
      if (["add", "list", "root_of"].indexOf(action) < 0) { e.action = "操作は add・list・root_of のどれかを入力してください"; }
      var req = { action: action, store_path: needText("utility_local_profiles_op", v, "store_path", e) };
      if (action !== "list") { req.name = needText("utility_local_profiles_op", v, "name", e); }
      if (action === "add") { req.root = needText("utility_local_profiles_op", v, "root", e); }
      if (Object.keys(e).length > 0) { return {}; }
      return req;
    },
    // {"責務":"保存データの暗号化の要求を作る（操作は seal か open。パスワードは 8 文字以上、seal の時は保存する文字列も必要）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書（エラーがあれば空）"}
    utility_secure_store_op: function (v, e) {
      var action = strOf(v, "action");
      if (action !== "seal" && action !== "open") { e.action = "操作は seal か open を入力してください"; }
      var path = needText("utility_secure_store_op", v, "path", e);
      var password = needText("utility_secure_store_op", v, "password", e);
      if (password !== "" && Array.from(password).length < 8) { e.password = "パスワードは 8 文字以上にしてください"; }
      var req = { action: action, path: path, password: password };
      if (action === "seal") { req.text = needText("utility_secure_store_op", v, "text", e); }
      if (Object.keys(e).length > 0) { return {}; }
      return req;
    },
    // {"責務":"ごみの収集日の要求を作る（日付は実在を確かめ、曜日は 0〜6 の整数の一覧にする）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_garbage_schedule_op: function (v, e) {
      var start = strOf(v, "start");
      var until = strOf(v, "until");
      if (!isRealDate(start)) { e.start = "開始日は YYYY-MM-DD の日付で入力してください"; }
      if (!isRealDate(until)) { e.until = "終了日は YYYY-MM-DD の日付で入力してください"; }
      var days = needJsonList("utility_garbage_schedule_op", v, "days_of_week", e);
      if (days && days.some(function (d) { return typeof d !== "number" || !Number.isInteger(d) || d < 0 || d > 6; })) {
        e.days_of_week = "曜日は 0（月）〜 6（日）の整数の一覧で入力してください";
      }
      if (Object.keys(e).length > 0) { return {}; }
      return { start: start, days_of_week: days, until: until };
    },
    // {"責務":"支払い期限の分類の要求を作る（今日は実在する日付、項目は name と due を持つ一覧にする）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_bill_due_op: function (v, e) {
      var today = strOf(v, "today");
      if (!isRealDate(today)) { e.today = "今日は YYYY-MM-DD の日付で入力してください"; }
      var items = needJsonList("utility_bill_due_op", v, "items", e);
      if (items && !items.every(function (it) {
        return !!it && typeof it === "object" && !Array.isArray(it) && isNonEmptyString(it.name) && typeof it.due === "string" && isRealDate(it.due);
      })) {
        e.items = "各項目は name（空でない文字列）と due（YYYY-MM-DD）を持つ JSON の一覧で入力してください";
      }
      if (Object.keys(e).length > 0) { return {}; }
      return { items: items, today: today };
    },
    // {"責務":"予定の知らせの要求を作る（操作は add・due・list_all のどれか。add は日時と文言、due は今の時刻を必須にする）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_reminder_op: function (v, e) {
      var action = strOf(v, "action");
      if (["add", "due", "list_all"].indexOf(action) < 0) { e.action = "操作は add・due・list_all のどれかを入力してください"; }
      var path = strOf(v, "path");
      if (path === "") { e.path = labelOf("utility_reminder_op", "path") + "を入力してください"; }
      var req = { action: action, path: path };
      if (action === "add") {
        var at = strOf(v, "at");
        if (!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$/.test(at)) { e.at = "日時は YYYY-MM-DDTHH:MM:SS で入力してください"; }
        var text = strOf(v, "text");
        if (text === "") { e.text = labelOf("utility_reminder_op", "text") + "を入力してください"; }
        req.at = at;
        req.text = text;
      } else if (action === "due") {
        var now = strOf(v, "now");
        if (!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$/.test(now)) { e.now = "今の時刻は YYYY-MM-DDTHH:MM:SS で入力してください"; }
        req.now = now;
      }
      if (Object.keys(e).length > 0) { return {}; }
      return req;
    },
    // {"責務":"予定の ICS 書き出しの要求を作る（予定は at と text を持つ一覧、今の時刻は YYYY-MM-DDTHH:MM:SS）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    // {"責務":"方言から標準語の要求を作る（文は空でない文字列、地方は kansai か tohoku）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書。誤りが一つでもあれば空の辞書"}
    utility_to_standard_op: function (v, e) {
      var text = needText("utility_to_standard_op", v, "text", e);
      var region = needChoice("utility_to_standard_op", v, "region", ["kansai", "tohoku"], e);
      if (Object.keys(e).length > 0) { return {}; }
      return { text: text, region: region };
    },
    // {"責務":"割り勘の要求を作る（合計は 0 以上、人数は 1 以上の整数、単位は 0 より大きい数）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書。誤りが一つでもあれば空の辞書"}
    utility_split_bill_op: function (v, e) {
      var total = needNumber("utility_split_bill_op", v, "total", e);
      var people = needInteger("utility_split_bill_op", v, "people", e);
      var mode = needText("utility_split_bill_op", v, "mode", e);
      var unit = needNumber("utility_split_bill_op", v, "unit", e);
      if (total !== null && total < 0) { e.total = labelOf("utility_split_bill_op", "total") + "は 0 以上で入力してください"; }
      if (people !== null && people < 1) { e.people = labelOf("utility_split_bill_op", "people") + "は 1 以上で入力してください"; }
      if (unit !== null && unit <= 0) { e.unit = labelOf("utility_split_bill_op", "unit") + "は 0 より大きい数で入力してください"; }
      if (Object.keys(e).length > 0) { return {}; }
      return { total: total, people: people, mode: mode, unit: unit };
    },
    // {"責務":"予算内か否かの要求を作る（使った量は 0 以上、予算は 1 以上の整数）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書。誤りが一つでもあれば空の辞書"}
    utility_budget_check_op: function (v, e) {
      var used = needInteger("utility_budget_check_op", v, "used", e);
      var budget = needInteger("utility_budget_check_op", v, "budget", e);
      if (used !== null && used < 0) { e.used = labelOf("utility_budget_check_op", "used") + "は 0 以上で入力してください"; }
      if (budget !== null && budget < 1) { e.budget = labelOf("utility_budget_check_op", "budget") + "は 1 以上で入力してください"; }
      if (Object.keys(e).length > 0) { return {}; }
      return { used: used, budget: budget };
    },
    // {"責務":"XML・HTML のタグの対応の要求を作る（文は空でない文字列）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書。誤りが一つでもあれば空の辞書"}
    utility_xml_tag_balance_op: function (v, e) {
      var text = needText("utility_xml_tag_balance_op", v, "text", e);
      if (Object.keys(e).length > 0) { return {}; }
      return { text: text };
    },
    // {"責務":"Markdown の検査の要求を作る（文は空でない文字列）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書。誤りが一つでもあれば空の辞書"}
    utility_markdown_check_op: function (v, e) {
      var text = needText("utility_markdown_check_op", v, "text", e);
      if (Object.keys(e).length > 0) { return {}; }
      return { text: text };
    },
    // {"責務":"語彙の大きさの要求を作る（整数）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書。誤りが一つでもあれば空の辞書"}
    utility_vocab_size_check_op: function (v, e) {
      var size = needInteger("utility_vocab_size_check_op", v, "size", e);
      if (Object.keys(e).length > 0) { return {}; }
      return { size: size };
    },
    utility_ics_export_op: function (v, e) {
      var items = needJsonList("utility_ics_export_op", v, "items", e);
      if (items && !items.every(function (it) {
        return !!it && typeof it === "object" && !Array.isArray(it) && typeof it.at === "string"
          && /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$/.test(it.at) && isNonEmptyString(it.text);
      })) {
        e.items = "各予定は at（YYYY-MM-DDTHH:MM:SS）と text（空でない文字列）を持つ JSON の一覧で入力してください";
      }
      var now = strOf(v, "now");
      if (!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$/.test(now)) { e.now = "今の時刻は YYYY-MM-DDTHH:MM:SS で入力してください"; }
      if (Object.keys(e).length > 0) { return {}; }
      return { items: items, now: now };
    },
    // 点字の出力（U2103）の要求を作る（文字列の欄は空でないことを確かめる）
    utility_braille_op: function (v, e) {
      var text = needText("utility_braille_op", v, "text", e);
      return { text: text };
    },
    // 方言の変換（U2105）の要求を作る（文字列の欄と、地域・向きの選択を確かめる）
    utility_dialect_op: function (v, e) {
      var text = needText("utility_dialect_op", v, "text", e);
      var region = needChoice("utility_dialect_op", v, "region", ["kansai", "tohoku"], e);
      var direction = needChoice("utility_dialect_op", v, "direction", ["to_dialect", "to_standard"], e);
      return { text: text, region: region, direction: direction };
    },
    // 手話の語順（U2106）の要求を作る（文字列の欄は空でないことを確かめる）
    utility_sign_gloss_op: function (v, e) {
      var text = needText("utility_sign_gloss_op", v, "text", e);
      return { text: text };
    },
    // 成果物の段階の操作（設計書 8〜10）の要求を作る（操作ごとに必要な欄を検査し、使わない欄は要求に入れない）
    utility_artifact_lifecycle_op: function (v, e) {
      var op = "utility_artifact_lifecycle_op";
      var action = strOf(v, "action");
      if (["promote", "rollback", "gc_plan", "gc_apply"].indexOf(action) < 0) {
        e.action = "操作は promote・rollback・gc_plan・gc_apply のどれかを入力してください";
        return {};
      }
      var req = { action: action };
      if (action === "promote") {
        req.candidate_dir = needText(op, v, "candidate_dir", e).trim();
        req.canonical_dir = needText(op, v, "canonical_dir", e).trim();
        var promoteBackup = strOf(v, "backup_dir");
        if (promoteBackup !== "") { req.backup_dir = promoteBackup; }
      } else if (action === "rollback") {
        req.canonical_dir = needText(op, v, "canonical_dir", e).trim();
        req.backup_dir = needText(op, v, "backup_dir", e).trim();
      } else if (action === "gc_plan") {
        var dirs = needJsonList(op, v, "artifact_dirs", e);
        req.artifact_dirs = dirs;
        req.keep_count = needInteger(op, v, "keep_count", e);
        var protectedList = needJsonArray(op, v, "protected", e);
        if (protectedList && protectedList.length > 0) { req.protected = protectedList; }
      } else {
        var plan = needJsonObject(op, v, "plan", e);
        req.plan = plan;
        req.root = needText(op, v, "root", e).trim();
      }
      if (Object.keys(e).length > 0) { return {}; }
      return req;
    },
    // {"責務":"Dataset Mapping（U851）の要求を作る（validate・recommend は Task の三つの欄から task を、map は rows・mapping・contract の JSON から作る）","処理":["action が validate・recommend・map のどれかを確かめる","map は rows を一覧（一つ以上）、mapping と contract をオブジェクトで読む","validate・recommend は task_name と二つの種類を読む","誤りがあれば空の要求を返す"],"引数":{"v":"入力の値の辞書","e":"誤りの辞書（画面の文言を入れる）"},"戻り値":"要求の辞書（誤りが無い時だけ使う）","副作用":"なし","エラー":"誤りは e に画面の文言で入る"}
    utility_dataset_mapping: function (v, e) {
      var op = "utility_dataset_mapping";
      var action = needChoice(op, v, "action", ["validate", "recommend", "map"], e);
      if (action === "") { return {}; }
      var req = { action: action };
      if (action === "map") {
        var rows = needJsonArray(op, v, "rows", e);
        if (rows && rows.length === 0) { e.rows = "学習データの行を一つ以上入力してください"; }
        req.rows = rows;
        req.mapping = needJsonObject(op, v, "mapping", e);
        req.contract = needJsonObject(op, v, "contract", e);
      } else {
        var name = needText(op, v, "task_name", e).trim();
        var inputKind = needChoice(op, v, "input_kind", ["text", "text_pair", "image"], e);
        var outputKind = needChoice(op, v, "output_kind", ["text", "label", "ranking", "image"], e);
        req.task = { name: name, input_kind: inputKind, output_kind: outputKind };
      }
      if (Object.keys(e).length > 0) { return {}; }
      return req;
    },
    // 悪い文の検査（bad_text）の要求を作る（文字列の一覧を必須にする）
    utility_bad_text: function (v, e) {
      var op = "utility_bad_text";
      var lines = needJsonList(op, v, "lines", e);
      if (lines && !lines.every(function (x) { return typeof x === "string"; })) { e.lines = "各行は文字列で入力してください"; }
      if (Object.keys(e).length > 0) { return {}; }
      return { lines: lines };
    },
    // チェックポイントの残す量の計画（checkpoint_keep）の要求を作る（大きさは 0 以上の整数の辞書、上限は整数）
    utility_checkpoint_keep: function (v, e) {
      var op = "utility_checkpoint_keep";
      var sizes = needJsonObject(op, v, "sizes", e);
      if (sizes && !Object.keys(sizes).every(function (k) { return Number.isInteger(sizes[k]) && sizes[k] >= 0; })) {
        e.sizes = "各ファイルの大きさは 0 以上の整数で入力してください";
      }
      var maxCount = needInteger(op, v, "max_count", e);
      if (maxCount !== null && maxCount < 1) { e.max_count = labelOf(op, "max_count") + "は 1 以上で入力してください"; }
      var maxBytes = needInteger(op, v, "max_bytes", e);
      if (maxBytes !== null && maxBytes < 0) { e.max_bytes = labelOf(op, "max_bytes") + "は 0 以上で入力してください"; }
      if (Object.keys(e).length > 0) { return {}; }
      return { sizes: sizes, max_count: maxCount, max_bytes: maxBytes };
    },
    // 画像の指示文（image_prompt）の要求を作る（主題は必須、様式と大きさは空なら要求に入れない）
    utility_image_prompt: function (v, e) {
      var op = "utility_image_prompt";
      var req = { subject: needText(op, v, "subject", e) };
      var style = strOf(v, "style");
      if (style !== "") { req.style = style; }
      if (strOf(v, "size") !== "") {
        var pair = needJsonArray(op, v, "size", e);
        if (pair && !(pair.length === 2 && pair.every(function (x) { return Number.isInteger(x) && x >= 1; }))) {
          e.size = labelOf(op, "size") + "は [幅, 高さ]（各 1 以上の整数）で入力してください";
        }
        req.size = pair;
      }
      if (Object.keys(e).length > 0) { return {}; }
      return req;
    },
    // 画像の大きさの調整（image_size）の要求を作る（幅と高さは 1 以上の整数、上限と倍数は空なら要求に入れない）
    utility_image_size: function (v, e) {
      var op = "utility_image_size";
      var width = needInteger(op, v, "width", e);
      var height = needInteger(op, v, "height", e);
      if (width !== null && width < 1) { e.width = labelOf(op, "width") + "は 1 以上で入力してください"; }
      if (height !== null && height < 1) { e.height = labelOf(op, "height") + "は 1 以上で入力してください"; }
      var req = { width: width, height: height };
      if (strOf(v, "max_side") !== "") { req.max_side = needInteger(op, v, "max_side", e); }
      if (strOf(v, "multiple_of") !== "") { req.multiple_of = needInteger(op, v, "multiple_of", e); }
      if (Object.keys(e).length > 0) { return {}; }
      return req;
    },
    // クラス名の検査（label_check）の要求を作る（名前は空でない文字列の一覧、文字数の上限は省略できる）
    utility_label_check: function (v, e) {
      var op = "utility_label_check";
      var labels = needJsonList(op, v, "labels", e);
      if (labels && !labels.every(function (x) { return isNonEmptyString(x); })) { e.labels = "各クラス名は空でない文字列で入力してください"; }
      var req = { labels: labels };
      if (strOf(v, "max_len") !== "") {
        var maxLen = needInteger(op, v, "max_len", e);
        if (maxLen !== null && maxLen < 1) { e.max_len = labelOf(op, "max_len") + "は 1 以上で入力してください"; }
        req.max_len = maxLen;
      }
      if (Object.keys(e).length > 0) { return {}; }
      return req;
    },
    // 生成文の長さの分布（length_histogram）の要求を作る（生成文は文字列の一覧、区間の幅は 1 以上の整数）
    utility_length_histogram: function (v, e) {
      var op = "utility_length_histogram";
      var texts = needJsonList(op, v, "texts", e);
      if (texts && !texts.every(function (x) { return typeof x === "string"; })) { e.texts = "各生成文は文字列で入力してください"; }
      var binSize = needInteger(op, v, "bin_size", e);
      if (binSize !== null && binSize < 1) { e.bin_size = labelOf(op, "bin_size") + "は 1 以上で入力してください"; }
      if (Object.keys(e).length > 0) { return {}; }
      return { texts: texts, bin_size: binSize };
    },
    // 長文の段落分け（paragraph_split）の要求を作る（本文は空でない文字列、塊の文字数の上限は 1 以上の整数）
    utility_paragraph_split: function (v, e) {
      var op = "utility_paragraph_split";
      var text = needText(op, v, "text", e);
      var maxChars = needInteger(op, v, "max_chars", e);
      if (maxChars !== null && maxChars < 1) { e.max_chars = labelOf(op, "max_chars") + "は 1 以上で入力してください"; }
      if (Object.keys(e).length > 0) { return {}; }
      return { text: text, max_chars: maxChars };
    },
    // 校正の優先順位（proofread_priority）の要求を作る（指摘は { } で囲んだオブジェクトの一覧）
    utility_proofread_priority: function (v, e) {
      var op = "utility_proofread_priority";
      var matches = needJsonList(op, v, "matches", e);
      if (matches && !matches.every(function (m) { return !!m && typeof m === "object" && !Array.isArray(m); })) {
        e.matches = "各指摘は { } で囲んだ JSON のオブジェクトで入力してください";
      }
      if (Object.keys(e).length > 0) { return {}; }
      return { matches: matches };
    },
    // 検索語の正規化（search_normalize）の要求を作る（語句は空でない文字列）
    utility_search_normalize: function (v, e) {
      var op = "utility_search_normalize";
      var text = needText(op, v, "text", e);
      if (Object.keys(e).length > 0) { return {}; }
      return { text: text };
    },
    // 推論時学習の時間の検査（time_window_check）の要求を作る（ステップ数は整数、学習率は数、上限は空なら要求に入れない）
    utility_time_window_check: function (v, e) {
      var op = "utility_time_window_check";
      var steps = needInteger(op, v, "steps", e);
      var lr = needNumber(op, v, "lr", e);
      var req = { steps: steps, lr: lr };
      if (strOf(v, "max_steps") !== "") { req.max_steps = needInteger(op, v, "max_steps", e); }
      if (strOf(v, "max_lr") !== "") { req.max_lr = needNumber(op, v, "max_lr", e); }
      if (Object.keys(e).length > 0) { return {}; }
      return req;
    },
    // {"責務":"学習の分厚い検証の報告の要求を作る（records と reference_inputs は JSON の空でない一覧）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書（誤りが無い時だけ使う）","副作用":"なし","エラー":"誤りは e に入る"}
    utility_validation_report_op: function (v, e) {
      var op = "utility_validation_report_op";
      var records = needJsonList(op, v, "records", e);
      var refs = needJsonList(op, v, "reference_inputs", e);
      if (Object.keys(e).length > 0) { return {}; }
      return { records: records, reference_inputs: refs };
    },
    // {"責務":"馬の体重の換算の要求を作る（値は数、単位は kg・kan・lb のどれか）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書（誤りが無い時だけ使う）","副作用":"なし","エラー":"誤りは e に入る"}
    utility_horse_weight: function (v, e) {
      var op = "utility_horse_weight";
      var value = needNumber(op, v, "value", e);
      var src = needChoice(op, v, "src", ["kg", "kan", "lb"], e);
      var dst = needChoice(op, v, "dst", ["kg", "kan", "lb"], e);
      if (Object.keys(e).length > 0) { return {}; }
      return { value: value, src: src, dst: dst };
    },
    // {"責務":"仕訳の貸借の検査の要求を作る（lines は JSON の空でない一覧）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書（誤りが無い時だけ使う）","副作用":"なし","エラー":"誤りは e に入る"}
    utility_journal_balance: function (v, e) {
      var lines = needJsonList("utility_journal_balance", v, "lines", e);
      if (Object.keys(e).length > 0) { return {}; }
      return { lines: lines };
    },
    // {"責務":"警備の交代の時刻の要求を作る（shifts は JSON の空でない一覧、mode は lengths か overlaps）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書（誤りが無い時だけ使う）","副作用":"なし","エラー":"誤りは e に入る"}
    utility_guard_shift: function (v, e) {
      var op = "utility_guard_shift";
      var shifts = needJsonList(op, v, "shifts", e);
      var mode = needChoice(op, v, "mode", ["lengths", "overlaps"], e);
      if (Object.keys(e).length > 0) { return {}; }
      return { shifts: shifts, mode: mode };
    },
    // {"責務":"訪問の予定の整理の要求を作る（visits は JSON の空でない一覧、mode は arrange・conflicts・gaps のどれか）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書（誤りが無い時だけ使う）","副作用":"なし","エラー":"誤りは e に入る"}
    utility_visit_schedule: function (v, e) {
      var op = "utility_visit_schedule";
      var visits = needJsonList(op, v, "visits", e);
      var mode = needChoice(op, v, "mode", ["arrange", "conflicts", "gaps"], e);
      if (Object.keys(e).length > 0) { return {}; }
      return { visits: visits, mode: mode };
    },
    // ---- 画面の無かった学習画面の op（22 個）。要求の形は serve_main.py の許可リストと各 run() の引数に合わせる ----
    // 言語モデルの学習（train）。データと出力先は必須。ステップ・学習率・バッチは省略でき、省略時はサーバーの既定
    train: function (v, e) {
      var req = { dataset: needText("train", v, "dataset", e).trim(), out_dir: needText("train", v, "out_dir", e).trim() };
      var steps = optInteger("train", v, "steps", e);
      var lr = optNumber("train", v, "lr", e);
      var batch = optInteger("train", v, "batch_size", e);
      if (steps !== null && steps < 1) { e.steps = "1 以上の整数で入力してください"; }
      if (lr !== null && lr <= 0) { e.lr = "0 より大きい数で入力してください"; }
      if (batch !== null && batch < 1) { e.batch_size = "1 以上の整数で入力してください"; }
      if (steps !== null) { req.steps = steps; }
      if (lr !== null) { req.lr = lr; }
      if (batch !== null) { req.batch_size = batch; }
      return req;
    },
    // 言語モデルの評価（evaluate）。モデルのフォルダと評価データは必須
    evaluate: function (v, e) {
      return { model_dir: needText("evaluate", v, "model_dir", e).trim(), dataset: needText("evaluate", v, "dataset", e).trim() };
    },
    // パッケージの内容の確認（package_describe）。パッケージのフォルダは必須
    package_describe: function (v, e) {
      return { package_dir: needText("package_describe", v, "package_dir", e).trim() };
    },
    // 利用者の既定値（profile_defaults）。意図は選択、大きいモデルの可否は選択、型は省略可（L・M・N の一覧）
    profile_defaults: function (v, e) {
      var intent = needChoice("profile_defaults", v, "intent", ["none", "D", "E", "F", "G", "H"], e);
      var oversize = strOf(v, "oversize") === "true";
      var types = needJsonArray("profile_defaults", v, "profile_types", e);
      if (types !== null && types.length > 0) {
        if (!types.every(function (t) { return ["L", "M", "N"].indexOf(t) >= 0; })) { e.profile_types = "利用者の型は L・M・N から選んでください"; }
        else if (types.indexOf("L") >= 0 && intent !== "none") { e.profile_types = "推論のみ（L）と学習の意図（D〜H）は同時に指定できません"; }
      }
      return { intent: intent, oversize: oversize, profile_types: types || [] };
    },
    // プリセットの一覧（preset_list）。入力は無く、読むだけ
    preset_list: function () { return {}; },
    // パッケージでの文の生成（package_run）。文の生成（text）だけを扱う。最大の長さと SYSTEM の文は省略可
    package_run: function (v, e) {
      var req = { package_dir: needText("package_run", v, "package_dir", e).trim(), kind: "text", text: needText("package_run", v, "text", e) };
      var tokens = optInteger("package_run", v, "max_new_tokens", e);
      checkRange(tokens, 1, 512, "max_new_tokens", e);
      if (tokens !== null) { req.max_new_tokens = tokens; }
      if (strOf(v, "system_prompt") !== "") { req.system_prompt = v.system_prompt; }
      return req;
    },
    // 学習率の自動調整（auto_tune）。データと出力先は必須。ステップ数と時間枠は省略可（既定は 200 と 600 秒）
    auto_tune: function (v, e) {
      var req = { dataset: needText("auto_tune", v, "dataset", e).trim(), out_dir: needText("auto_tune", v, "out_dir", e).trim() };
      var steps = optInteger("auto_tune", v, "steps", e);
      var budget = optNumber("auto_tune", v, "budget_seconds", e);
      checkRange(steps, 1, 500, "steps", e);
      checkRange(budget, 10, 86400, "budget_seconds", e);
      if (steps !== null) { req.steps = steps; }
      if (budget !== null) { req.budget_seconds = budget; }
      return req;
    },
    // 成果物フォルダの一覧（artifact_list）。置き場のフォルダは必須
    artifact_list: function (v, e) {
      return { root: needText("artifact_list", v, "root", e).trim() };
    },
    // 成果物フォルダの削除（artifact_delete）。確認で「はい」を選んだ時だけ要求に confirm を入れる
    artifact_delete: function (v, e) {
      var req = { root: needText("artifact_delete", v, "root", e).trim(), name: needText("artifact_delete", v, "name", e).trim() };
      if (needConfirmYes("artifact_delete", v, e)) { req.confirm = true; }
      return req;
    },
    // 実行環境の導入（env_setup）。計画は何も変えず、実行は確認で「はい」を選んだ時だけ
    env_setup: function (v, e) {
      var mode = needChoice("env_setup", v, "mode", ["plan", "run"], e);
      var req = { mode: mode, force: strOf(v, "force") === "true" };
      if (mode === "run" && needConfirmYes("env_setup", v, e)) { req.confirm = true; }
      return req;
    },
    // 設定の保存（profile_save）。成果物フォルダの profile.json に、設定の辞書を書く
    profile_save: function (v, e) {
      return {
        root: needText("profile_save", v, "root", e).trim(),
        name: needText("profile_save", v, "name", e).trim(),
        profile: needJsonObject("profile_save", v, "profile", e)
      };
    },
    // 設定の読込（profile_load）。成果物フォルダの profile.json を読む
    profile_load: function (v, e) {
      return { root: needText("profile_load", v, "root", e).trim(), name: needText("profile_load", v, "name", e).trim() };
    },
    // 成果物の中のファイルの削除（artifact_delete_file）。確認で「はい」を選んだ時だけ confirm を入れる
    artifact_delete_file: function (v, e) {
      var req = {
        root: needText("artifact_delete_file", v, "root", e).trim(),
        name: needText("artifact_delete_file", v, "name", e).trim(),
        path: needText("artifact_delete_file", v, "path", e).trim()
      };
      if (needConfirmYes("artifact_delete_file", v, e)) { req.confirm = true; }
      return req;
    },
    // 成果物の持ち運びの書き出し（bundle_export）
    bundle_export: function (v, e) {
      return {
        root: needText("bundle_export", v, "root", e).trim(),
        name: needText("bundle_export", v, "name", e).trim(),
        dest: needText("bundle_export", v, "dest", e).trim()
      };
    },
    // 成果物の持ち運びの取り込み（bundle_import）
    bundle_import: function (v, e) {
      return {
        root: needText("bundle_import", v, "root", e).trim(),
        name: needText("bundle_import", v, "name", e).trim(),
        bundle: needText("bundle_import", v, "bundle", e).trim()
      };
    },
    // 学習の一時停止（pause）。印のファイルのパスは必須（サーバーは空の要求を受けない）
    pause: function (v, e) {
      return { pause_file: needText("pause", v, "pause_file", e).trim() };
    },
    // 学習の再開（resume）。一時停止と同じ印のファイルを使う
    resume: function (v, e) {
      return { pause_file: needText("resume", v, "pause_file", e).trim() };
    },
    // 監査記録の閲覧（audit_view）。絞り込みは全て省略可。時刻は YYYY-MM-DDTHH:MM:SSZ の形
    audit_view: function (v, e) {
      var req = {};
      ["since", "until"].forEach(function (k) {
        var s = strOf(v, k);
        if (s === "") { return; }
        if (!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$/.test(s)) { e[k] = labelOf("audit_view", k) + "は YYYY-MM-DDTHH:MM:SSZ の形で入力してください"; }
        req[k] = s;
      });
      ["user", "op"].forEach(function (k) { if (strOf(v, k) !== "") { req[k] = strOf(v, k); } });
      var limit = optInteger("audit_view", v, "limit", e);
      checkRange(limit, 1, 1000, "limit", e);
      if (limit !== null) { req.limit = limit; }
      return req;
    },
    // 評価の履歴の読取り（benchmark_history_read）。モデルのフォルダは必須、件数は省略可（既定 10）
    benchmark_history_read: function (v, e) {
      var req = { model_dir: needText("benchmark_history_read", v, "model_dir", e).trim() };
      var limit = optInteger("benchmark_history_read", v, "limit", e);
      checkRange(limit, 1, 100, "limit", e);
      if (limit !== null) { req.limit = limit; }
      return req;
    },
    // 設定の書き出し（profile_export）。成果物の置き場と名前、書き出し先は必須
    profile_export: function (v, e) {
      return {
        root: needText("profile_export", v, "root", e).trim(),
        name: needText("profile_export", v, "name", e).trim(),
        dest: needText("profile_export", v, "dest", e).trim()
      };
    },
    // 設定の取り込み（profile_import）。取り込む profile.json のパスは必須
    profile_import: function (v, e) {
      return {
        root: needText("profile_import", v, "root", e).trim(),
        name: needText("profile_import", v, "name", e).trim(),
        source: needText("profile_import", v, "source", e).trim()
      };
    },
    // 回答の複数案（alternatives_text）。パッケージと入力の文は必須、案の数は省略可（1〜3。省略時は 1）
    alternatives_text: function (v, e) {
      var req = { package_dir: needText("alternatives_text", v, "package_dir", e).trim(), text: needText("alternatives_text", v, "text", e) };
      var n = optInteger("alternatives_text", v, "alternatives", e);
      checkRange(n, 1, 3, "alternatives", e);
      if (n !== null) { req.alternatives = n; }
      return req;
    },
    // {"責務":"因果マスクの検査の要求を作る（行列は数の正方行列）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_causal_check: function (v, e) {
      var matrix = needJsonList("utility_causal_check", v, "matrix", e);
      if (matrix && !matrix.every(function (r) { return Array.isArray(r) && r.length === matrix.length && r.every(isFiniteNumber); })) {
        e.matrix = "因果マスクは数の正方行列で入力してください";
      }
      return { matrix: matrix };
    },
    // {"責務":"ハードウェアの区分の要求を作る（プロファイルは { } で囲んだ JSON のオブジェクト）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_hw_profile: function (v, e) {
      return { profile: needJsonObject("utility_hw_profile", v, "profile", e) };
    },
    // {"責務":"資源の契約と計測値の照合の要求を作る（契約と計測値は必要な項目が揃ったオブジェクト）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_resource_budget: function (v, e) {
      var contract = needJsonObjectWith("utility_resource_budget", v, "contract", ["max_seconds", "max_memory_gb", "min_accuracy"], e);
      var measured = needJsonObjectWith("utility_resource_budget", v, "measured", ["seconds", "memory_gb", "accuracy"], e);
      return { contract: contract, measured: measured };
    },
    // {"責務":"評価の記録の集計の要求を作る（各記録は task・metric・value を持つオブジェクト）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_bench_summary: function (v, e) {
      var records = needJsonList("utility_bench_summary", v, "records", e);
      var good = !!records && records.every(function (r) {
        return !!r && typeof r === "object" && !Array.isArray(r) && ["task", "metric", "value"].every(function (k) { return k in r; });
      });
      if (records && !good) { e.records = "評価の記録は task・metric・value を持つオブジェクトの一覧で入力してください"; }
      return { records: records };
    },
    // {"責務":"反復推論のメモリの要求を作る（種類ごとに使う欄を変え、共有の重みは真偽に直す）","処理":["mode を estimate と choose から選ぶ","estimate なら見積もりの欄、choose なら保持ステップ数の欄を整数で検査する"],"引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_iter_budget: function (v, e) {
      var op = "utility_iter_budget";
      var mode = needChoice(op, v, "mode", ["estimate", "choose"], e);
      var req = { mode: mode };
      if (mode === "estimate" || mode === "choose") {
        req.shared_weights = needChoice(op, v, "shared_weights", ["true", "false"], e) === "true";
      }
      if (mode === "estimate") {
        ["params", "bytes_per_param", "batch", "seq_len", "hidden", "steps_in_memory"].forEach(function (k) { req[k] = needInteger(op, v, k, e); });
      } else if (mode === "choose") {
        ["limit_bytes", "params", "bytes_per_param", "batch", "seq_len", "hidden", "max_steps"].forEach(function (k) { req[k] = needInteger(op, v, k, e); });
      }
      return req;
    },
    // {"責務":"索引の分割計画・バイト数の見積もりの要求を作る（種類ごとに使う欄を変える）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_ngram_plan: function (v, e) {
      var op = "utility_ngram_plan";
      var mode = needChoice(op, v, "mode", ["plan", "estimate"], e);
      var req = { mode: mode };
      if (mode === "plan") {
        req.total_bytes = needInteger(op, v, "total_bytes", e);
        req.shard_limit_bytes = needInteger(op, v, "shard_limit_bytes", e);
      } else if (mode === "estimate") {
        req.n_entries = needInteger(op, v, "n_entries", e);
        req.bytes_per_entry = needInteger(op, v, "bytes_per_entry", e);
        req.overhead_ratio = needNumber(op, v, "overhead_ratio", e);
      }
      return req;
    },
    // {"責務":"基本演算の連結の要求を作る（演算の名前は文字列の一覧。入力の値は本文のまま送る）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_op_chain: function (v, e) {
      var names = needStringList("utility_op_chain", v, "names", e);
      return { names: names, value: needText("utility_op_chain", v, "value", e) };
    },
    // {"責務":"ハードウェアに合うプリセットの推薦の要求を作る（容量は 0 以上の数、目的は一覧から選ぶ）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_preset_hw: function (v, e) {
      var op = "utility_preset_hw";
      var ram = needNumber(op, v, "ram_gb", e);
      if (ram !== null && ram < 0) { e.ram_gb = "メモリ容量は 0 以上の数で入力してください"; }
      var vram = needNumber(op, v, "vram_gb", e);
      if (vram !== null && vram < 0) { e.vram_gb = "GPU メモリ容量は 0 以上の数で入力してください"; }
      var goal = needChoice(op, v, "goal", ["chat", "translate", "proofread", "search", "train_small"], e);
      return { ram_gb: ram, vram_gb: vram, goal: goal };
    },
    // {"責務":"論理ゲートネットの評価の要求を作る（層はゲート名の一覧の一覧、ビットは 0 と 1 の一覧）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_logic_gate: function (v, e) {
      var op = "utility_logic_gate";
      var nInputs = needInteger(op, v, "n_inputs", e);
      var layers = needJsonList(op, v, "layers", e);
      var layersOk = !!layers && layers.every(function (l) {
        return Array.isArray(l) && l.length > 0 && l.every(function (g) { return typeof g === "string"; });
      });
      if (layers && !layersOk) { e.layers = "層は、ゲート名の一覧の一覧で入力してください"; }
      var seed = needInteger(op, v, "seed", e);
      var bits = needJsonList(op, v, "bits", e);
      if (bits && !bits.every(function (x) { return x === 0 || x === 1; })) { e.bits = "入力のビットは 0 と 1 の一覧で入力してください"; }
      return { n_inputs: nInputs, layers: layers, seed: seed, bits: bits };
    },
    // {"責務":"三値量子化の要求を作る（重みは数の一覧）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_ternary: function (v, e) {
      return { weights: needNumberList("utility_ternary", v, "weights", e) };
    },
    // {"責務":"HDC の要求を作る（記録の作成と最も近い記憶の検索で、使う欄を変える）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_hdc: function (v, e) {
      var op = "utility_hdc";
      var mode = needChoice(op, v, "mode", ["record", "cleanup"], e);
      if (mode === "record") {
        var pairs = needJsonList(op, v, "pairs", e);
        if (pairs && !rowsShaped(pairs, 2)) { e.pairs = "役割と充填子の組は [役割, 充填子] の一覧で入力してください"; }
        return { mode: mode, pairs: pairs, dim: needInteger(op, v, "dim", e), seed: needInteger(op, v, "seed", e) };
      }
      if (mode === "cleanup") {
        var query = needNumberList(op, v, "query", e);
        if (query && !query.every(function (x) { return Number.isInteger(x); })) { e.query = "問いは整数の一覧で入力してください"; }
        return { mode: mode, query: query, memory: needJsonObject(op, v, "memory", e) };
      }
      return { mode: mode };
    },
    // {"責務":"シフト重みの要求を作る（積は重みと入力の数の一覧、演算数は行数と列数の整数）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_shift: function (v, e) {
      var op = "utility_shift";
      var mode = needChoice(op, v, "mode", ["matvec", "count"], e);
      if (mode === "matvec") {
        return { weights: needNumberList(op, v, "weights", e), x: needNumberList(op, v, "x", e) };
      }
      if (mode === "count") {
        return { count_rows: needInteger(op, v, "count_rows", e), count_cols: needInteger(op, v, "count_cols", e) };
      }
      return { };
    },
    // {"責務":"学習と評価の汚染率の要求を作る（両方とも文字列の一覧。n は省略可で、1 以上の整数）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_contamination: function (v, e) {
      var op = "utility_contamination";
      var req = { train: needStringList(op, v, "train", e), eval: needStringList(op, v, "eval", e) };
      var n = optInteger(op, v, "n", e);
      if (n !== null) {
        if (n < 1) { e.n = "n は 1 以上の整数で入力してください"; }
        req.n = n;
      }
      return req;
    },
    // {"責務":"完全一致の重複を除く要求を作る（文字列の一覧）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_dedupe: function (v, e) {
      return { texts: needStringList("utility_dedupe", v, "texts", e) };
    },
    // {"責務":"蒸留の教師割合の要求を作る（教師を先に使うかは はい・いいえ の選択を真偽にする）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_distill_mix: function (v, e) {
      var op = "utility_distill_mix";
      return {
        step: needInteger(op, v, "step", e),
        total_steps: needInteger(op, v, "total_steps", e),
        teacher_first: needChoice(op, v, "teacher_first", ["yes", "no"], e) === "yes"
      };
    },
    // {"責務":"可変容量の幅の列の要求を作る（全体のステップ数と幅の上下限は整数）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_capacity_schedule: function (v, e) {
      var op = "utility_capacity_schedule";
      return {
        total_steps: needInteger(op, v, "total_steps", e),
        min_width: needInteger(op, v, "min_width", e),
        max_width: needInteger(op, v, "max_width", e)
      };
    },
    // {"責務":"学習の step 予算の配分の要求を作る（省略可の下限は入力がある時だけ送る）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_budget_alloc: function (v, e) {
      var op = "utility_budget_alloc";
      var req = { total: needInteger(op, v, "total", e), weights: needNumberList(op, v, "weights", e) };
      var floor = optInteger(op, v, "floor", e);
      if (floor !== null) { req.floor = floor; }
      return req;
    },
    // {"責務":"確率分布のエントロピーの要求を作る（確率は数の一覧）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_entropy: function (v, e) {
      return { probs: needNumberList("utility_entropy", v, "probs", e) };
    },
    // {"責務":"不確実性と予算からの実行ステップ数の要求を作る（最小と最大のステップ数は省略可で、入力がある時だけ送る）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_adaptive_steps: function (v, e) {
      var op = "utility_adaptive_steps";
      var req = { uncertainty: needNumber(op, v, "uncertainty", e), budget: needNumber(op, v, "budget", e) };
      ["min_steps", "max_steps"].forEach(function (k) {
        var x = optInteger(op, v, k, e);
        if (x !== null) { req[k] = x; }
      });
      return req;
    },
    // {"責務":"意味ネットワークの活性化の広がりの要求を作る（net は concepts と links を持つオブジェクト、開始の概念は文字列、回数は 0 以上、減衰率は 0 から 1）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_semnet_spread: function (v, e) {
      var op = "utility_semnet_spread";
      var req = {
        net: needJsonObjectWith(op, v, "net", ["concepts", "links"], e),
        start: needText(op, v, "start", e),
        steps: needNumber(op, v, "steps", e),
        decay: needNumber(op, v, "decay", e)
      };
      checkMin(req.steps, 0, "steps", e);
      checkRange(req.decay, 0, 1, "decay", e);
      return req;
    },
    // {"責務":"意味ネットワークの上位の概念の要求を作る（net・開始の概念・回数・減衰率は semnet_spread と同じ。上位の件数 k は 1 以上）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_semnet_top: function (v, e) {
      var op = "utility_semnet_top";
      var req = {
        net: needJsonObjectWith(op, v, "net", ["concepts", "links"], e),
        start: needText(op, v, "start", e),
        steps: needNumber(op, v, "steps", e),
        decay: needNumber(op, v, "decay", e),
        k: needNumber(op, v, "k", e)
      };
      checkMin(req.steps, 0, "steps", e);
      checkRange(req.decay, 0, 1, "decay", e);
      checkMin(req.k, 1, "k", e);
      return req;
    },
    // {"責務":"TSN の候補の比較の要求を作る（各件は名前と点数を持つ）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_tsn_compare: function (v, e) {
      return { runs: needRecordList("utility_tsn_compare", v, "runs", ["name"], ["score"], e) };
    },
    // {"責務":"TSN の計画の要求を作る（予算は数、層の数は 1 以上）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_tsn_plan: function (v, e) {
      var op = "utility_tsn_plan";
      var req = { budget: needNumber(op, v, "budget", e), layers: needNumber(op, v, "layers", e) };
      checkMin(req.layers, 1, "layers", e);
      return req;
    },
    // {"責務":"パラメータの格子の要求を作る（名前から値の一覧への対応。空でない一覧だけを持つオブジェクトに限る）","処理":["needJsonObject でオブジェクトの形を検査する","各名前の値が空でない一覧かを確かめる"],"引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_grid: function (v, e) {
      var op = "utility_grid";
      var options = needJsonObject(op, v, "options", e);
      if (options) {
        var names = Object.keys(options);
        var shaped = names.length > 0 && names.every(function (k) {
          return Array.isArray(options[k]) && options[k].length > 0;
        });
        if (!shaped) {
          e.options = labelOf(op, "options") + "は名前ごとに空でない一覧（[ ]）を入れたオブジェクトで入力してください";
          options = null;
        }
      }
      return { options: options };
    },
    // {"責務":"組み合わせの上位の要求を作る（結果の列は config と score を持つ。上位の件数は 1 以上。並べ方は最大か最小）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_combo_top: function (v, e) {
      var op = "utility_combo_top";
      var req = {
        results: needRecordList(op, v, "results", ["config"], ["score"], e),
        k: needNumber(op, v, "k", e),
        direction: needChoice(op, v, "direction", ["max", "min"], e)
      };
      checkMin(req.k, 1, "k", e);
      return req;
    },
    // {"責務":"指数移動平均の更新の要求を作る（状態・今回の値は数、更新の割合は 0 から 1）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_ema: function (v, e) {
      var op = "utility_ema";
      var req = {
        state: needNumber(op, v, "state", e),
        x: needNumber(op, v, "x", e),
        rate: needNumber(op, v, "rate", e)
      };
      checkRange(req.rate, 0, 1, "rate", e);
      return req;
    },
    // {"責務":"記憶への書込みの要求を作る（記憶はオブジェクト、鍵と値は空でない文字列、容量は 1 以上）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_memory_write: function (v, e) {
      var op = "utility_memory_write";
      var req = {
        memory: needJsonObject(op, v, "memory", e),
        key: needText(op, v, "key", e),
        value: needText(op, v, "value", e),
        capacity: needNumber(op, v, "capacity", e)
      };
      checkMin(req.capacity, 1, "capacity", e);
      return req;
    },
    // {"責務":"規則の衝突と循環の検出の要求を作る（各規則は match と output を持つ文字列。要求は server の形の (パターン, 置換語) の組に直す）","処理":["needRecordList で match と output が空でない文字列のオブジェクトかを検査する","各規則を [match, output] の組に直す"],"引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書（rules は組の一覧）"}
    utility_rule_conflicts: function (v, e) {
      var op = "utility_rule_conflicts";
      var rules = needRecordList(op, v, "rules", ["match", "output"], [], e);
      if (!rules) { return { rules: null }; }
      return { rules: rules.map(function (r) { return [r.match, r.output]; }) };
    },
    // {"責務":"近傍の距離から重みを求める要求を作る（各組は近傍の文字列と 0 以上の整数の距離）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_weighted_neighbors: function (v, e) {
      var distances = needPairList("utility_weighted_neighbors", v, "distances", function (d) { return Number.isInteger(d) && d >= 0; }, e);
      return { distances: distances };
    },
    // {"責務":"分割索引の検索の要求を作る（索引の項目は [キー, ID] の組。検索するキーは空でない文字列）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_shard_lookup: function (v, e) {
      var op = "utility_shard_lookup";
      return {
        entries: needPairList(op, v, "entries", function (id) { return isNonEmptyString(id) || isFiniteNumber(id); }, e),
        key: needText(op, v, "key", e)
      };
    },
    // {"責務":"分割の大きさの提案の要求を作る（長さは 1 以上の整数、分位点は 0 より大きく 1 以下、下限と上限は数）","処理":["長さの一覧が 1 以上の整数かを確かめる","分位点の一覧が 0 より大きく 1 以下かを確かめる","下限と上限を数として検査する"],"引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_shard_size: function (v, e) {
      var op = "utility_shard_size";
      var lengths = needNumberList(op, v, "lengths", e);
      if (lengths && !lengths.every(function (x) { return Number.isInteger(x) && x > 0; })) {
        e.lengths = labelOf(op, "lengths") + "は 1 以上の整数の一覧で入力してください";
        lengths = null;
      }
      var quantiles = needNumberList(op, v, "quantiles", e);
      if (quantiles && !quantiles.every(function (q) { return q > 0 && q <= 1; })) {
        e.quantiles = labelOf(op, "quantiles") + "は 0 より大きく 1 以下の数で入力してください";
        quantiles = null;
      }
      return {
        lengths: lengths,
        lower: needNumber(op, v, "lower", e),
        upper: needNumber(op, v, "upper", e),
        quantiles: quantiles
      };
    },
    // {"責務":"学習の打ち切り方針の比較の要求を作る（損失は数の一覧、他の項目は数）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_stop_compare: function (v, e) {
      var op = "utility_stop_compare";
      return {
        losses: needNumberList(op, v, "losses", e),
        max_steps: needNumber(op, v, "max_steps", e),
        patience: needNumber(op, v, "patience", e),
        min_delta: needNumber(op, v, "min_delta", e),
        time_per_step: needNumber(op, v, "time_per_step", e),
        time_budget: needNumber(op, v, "time_budget", e)
      };
    },
    // {"責務":"活性化のバイト数の見積もりの要求を作る（パラメータ数と活性化の要素数は数、型は四つの選択肢から）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書"}
    utility_activation_bytes: function (v, e) {
      var op = "utility_activation_bytes";
      return {
        params_count: needNumber(op, v, "params_count", e),
        activation_count: needNumber(op, v, "activation_count", e),
        dtype: needChoice(op, v, "dtype", ["fp32", "fp16", "bf16", "int8"], e)
      };
    },
    // {"責務":"見積もりと実測の照合の要求を作る（組は見積もりと実測の両方の数。記録の一覧を入れた時は記録の集計になり、組とは同時に入れられない）","処理":["記録の欄と組の欄のどちらが入っているかを見る","両方入っていれば誤りを入れる","記録の一覧なら文字列の一覧として検査する","組なら両方の数を検査する"],"引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書（{records} か {estimate, measured}）"}
    utility_estimate_check: function (v, e) {
      var op = "utility_estimate_check";
      var hasRecords = strOf(v, "records") !== "";
      var hasPair = strOf(v, "estimate") !== "" || strOf(v, "measured") !== "";
      if (hasRecords && hasPair) {
        e.records = "見積もりと実測の組か、記録の一覧のどちらか一方を入力してください";
        return {};
      }
      if (hasRecords) { return { records: needStringList(op, v, "records", e) }; }
      return {
        estimate: needNumber(op, v, "estimate", e),
        measured: needNumber(op, v, "measured", e)
      };
    },
    // {"責務":"操作の検索の要求を作る（検索語は空でない文字列。前後の空白は除く）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書 {text}"}
    utility_action_search: function (v, e) {
      return { text: needText("utility_action_search", v, "text", e).trim() };
    },
    // {"責務":"二つの操作の組み合わせの検査の要求を作る（両方とも空でない文字列）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書 {first, second}"}
    utility_action_combine: function (v, e) {
      var op = "utility_action_combine";
      return {
        first: needText(op, v, "first", e).trim(),
        second: needText(op, v, "second", e).trim()
      };
    },
    // {"責務":"評価値の重み付き集約の要求を作る（評価値と重みは JSON のオブジェクト。欠けた評価値の扱いは入力がある時だけ送る）","処理":["scores と weights をオブジェクトとして検査する","missing が空でなければ skip・zero・error のどれかを検査して入れる"],"引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書 {scores, weights, missing（任意）}"}
    utility_score_aggregate: function (v, e) {
      var op = "utility_score_aggregate";
      var req = {
        scores: needJsonObject(op, v, "scores", e),
        weights: needJsonObject(op, v, "weights", e)
      };
      if (strOf(v, "missing") !== "") { req.missing = needChoice(op, v, "missing", ["skip", "zero", "error"], e); }
      return req;
    },
    // {"責務":"学習の前後の性能の維持の判定の要求を作る（前後の評価は JSON のオブジェクト、許す幅は数。まれな項目は入力がある時だけ送る）","処理":["before と after をオブジェクトとして検査する","tolerance を数として検査する","rare が空でなければ一覧として検査して入れる"],"引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書 {before, after, tolerance, rare（任意）}"}
    utility_retention_check: function (v, e) {
      var op = "utility_retention_check";
      var req = {
        before: needJsonObject(op, v, "before", e),
        after: needJsonObject(op, v, "after", e),
        tolerance: needNumber(op, v, "tolerance", e)
      };
      if (strOf(v, "rare") !== "") { req.rare = needJsonList(op, v, "rare", e); }
      return req;
    },
    // {"責務":"容量の再利用の計画の要求を作る（単位の一覧、総パラメータ予算は 0 以上の整数、回数は 1 以上の整数）","処理":["units を空でない一覧として検査する","budget_params と rounds を整数として検査し、範囲を確かめる"],"引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書 {units, budget_params, rounds}"}
    utility_recycle_plan: function (v, e) {
      var op = "utility_recycle_plan";
      var req = {
        units: needJsonList(op, v, "units", e),
        budget_params: needInteger(op, v, "budget_params", e),
        rounds: needInteger(op, v, "rounds", e)
      };
      checkMin(req.budget_params, 0, "budget_params", e);
      checkMin(req.rounds, 1, "rounds", e);
      return req;
    },
    // {"責務":"能力に合うモデルの選択の要求を作る（各モデルは model の文字列と capabilities のオブジェクトを持つ。必要な能力はオブジェクト）","処理":["records を空でない一覧として検査する","各件が model の空でない文字列と capabilities のオブジェクトを持つかを確かめる","required をオブジェクトとして検査する"],"引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書 {records, required}"}
    utility_capability_match: function (v, e) {
      var op = "utility_capability_match";
      var records = needJsonList(op, v, "records", e);
      if (records && !records.every(function (r) {
        return !!r && typeof r === "object" && !Array.isArray(r) && isNonEmptyString(r.model) &&
          !!r.capabilities && typeof r.capabilities === "object" && !Array.isArray(r.capabilities);
      })) {
        e.records = labelOf(op, "records") + "は {\"model\", \"capabilities\"} を持つオブジェクトの一覧で入力してください";
        records = null;
      }
      return {
        records: records,
        required: needJsonObject(op, v, "required", e)
      };
    },
    // {"責務":"利用の傾向の集計の要求を作る（利用記録は use の空でない文字列と count の数を持つ。上位の件数は入力がある時だけ整数で送る）","処理":["records を use と count を持つ記録の一覧として検査する","top が空でなければ整数として検査して入れる"],"引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書 {records, top（任意）}"}
    utility_usage_profile: function (v, e) {
      var op = "utility_usage_profile";
      var req = { records: needRecordList(op, v, "records", ["use"], ["count"], e) };
      var top = optInteger(op, v, "top", e);
      if (top !== null) { req.top = top; }
      return req;
    },
    // {"責務":"書き出しの計画の要求を作る（元の形式・書き出しの形式・量子化の種類は空でない文字列。前後の空白は除く）","引数":{"v":"入力の値","e":"エラーの辞書"},"戻り値":"要求の辞書 {source, target, quant}"}
    utility_export_plan: function (v, e) {
      var op = "utility_export_plan";
      return {
        source: needText(op, v, "source", e).trim(),
        target: needText(op, v, "target", e).trim(),
        quant: needText(op, v, "quant", e).trim()
      };
    }
  };

  // {"責務":"省略可の整数の欄を検査する。空なら null を返す（要求に入れず、サーバーの既定に任せる）","処理":["欄が空なら null を返す","空でなければ needInteger で検査する"],"引数":{"op":"op の名前","v":"入力の値","key":"項目","e":"エラーの辞書"},"戻り値":"整数。空や誤りの時は null（誤りは e に入る）","副作用":"なし","エラー":"なし（誤りは e に入る）"}
  function optInteger(op, v, key, e) {
    if (strOf(v, key) === "") { return null; }
    return needInteger(op, v, key, e);
  }

  // {"責務":"省略可の数の欄を検査する。空なら null を返す","処理":["欄が空なら null を返す","空でなければ needNumber で検査する"],"引数":{"op":"op の名前","v":"入力の値","key":"項目","e":"エラーの辞書"},"戻り値":"数。空や誤りの時は null（誤りは e に入る）","副作用":"なし","エラー":"なし（誤りは e に入る）"}
  function optNumber(op, v, key, e) {
    if (strOf(v, key) === "") { return null; }
    return needNumber(op, v, key, e);
  }

  // {"責務":"整数の範囲を確かめ、外れていれば画面の文言を e に入れる","処理":["n が null なら何もしない（省略時と誤りの時）","lo より小さい・hi より大きければ文言を入れる"],"引数":{"n":"検査する数（null 可）","lo":"下限","hi":"上限","key":"項目","e":"エラーの辞書"},"戻り値":"なし","副作用":"e に文言を入れることがある","エラー":"なし"}
  function checkRange(n, lo, hi, key, e) {
    if (n === null || n === undefined) { return; }
    if (n < lo || n > hi) { e[key] = lo + " から " + hi + " までの数で入力してください"; }
  }

  // {"責務":"削除などの確認の欄を検査する。「はい」を選んだ時だけ真を返し、それ以外は確認の文言を e に入れる","処理":["選択の値を一覧（no・yes）と比べる","yes なら真を返す","yes でなく誤りも入っていなければ、確認の文言を入れる"],"引数":{"op":"op の名前","v":"入力の値","e":"エラーの辞書"},"戻り値":"真偽（yes の時だけ真）","副作用":"e に文言を入れることがある","エラー":"なし（誤りは e に入る）"}
  function needConfirmYes(op, v, e) {
    var s = needChoice(op, v, "confirm", ["no", "yes"], e);
    if (s === "yes") { return true; }
    if (!e.confirm) { e.confirm = "実行するには確認で「はい」を選んでください"; }
    return false;
  }

  // {"責務":"補助機能の入力の値を検査し、op の要求を作る。通信や画面には触れない","処理":["op が 12 個のどれかを確かめる（未知の名前は errors.op）","op ごとの作り方で入力を検査し、誤りを errors に画面の文言で入れる","誤りが無ければ ok を真にして要求を返す"],"引数":{"opName":"op の名前","values":"入力欄の値の辞書（文字列。欄の key をキーにする）"},"戻り値":"{ok, req, errors}。ok が真の時だけ req を使う","副作用":"なし","エラー":"誤りは例外にせず errors に入れる"}
  function validateUtility(opName, values) {
    if (!Object.prototype.hasOwnProperty.call(BUILDERS, opName)) {
      return { ok: false, req: {}, errors: { op: "補助機能の名前が正しくありません" } };
    }
    var v = values && typeof values === "object" ? values : {};
    var errors = {};
    var req = BUILDERS[opName](v, errors);
    var ok = Object.keys(errors).length === 0;
    return { ok: ok, req: ok ? req : {}, errors: errors };
  }

  // {"責務":"表示の欄に入れる値を文字列にする（数は文字列にし、有限でない数や欠けた値は空文字にする）","引数":{"x":"表示する値"},"戻り値":"文字列"}
  function cellText(x) {
    if (typeof x === "string") { return x; }
    if (typeof x === "number" && isFinite(x)) { return String(x); }
    return "";
  }

  // {"責務":"話者ごとの区間 1 件を、表の 1 行（話者・開始・終了・本文の 4 個の文字列）にする","引数":{"turn":"区間の辞書 {speaker, start, end, text}"},"戻り値":"4 個の文字列の配列","副作用":"なし","エラー":"なし。辞書でない時や欠けた項目は空文字の行になる"}
  function speakerTurnRow(turn) {
    var t = turn && typeof turn === "object" ? turn : {};
    return [cellText(t.speaker), cellText(t.start), cellText(t.end), cellText(t.text)];
  }

  // {"責務":"op の結果が区間の形（turns の列）なら、その全件を表の行の列にする。区間の形でなければ null を返し、呼び元は JSON 表示のままにする","引数":{"result":"op の結果の辞書（{turns: [...]} を期待する）"},"戻り値":"行（4 個の文字列の配列）の列。区間の形でなければ null","副作用":"なし","エラー":"なし"}
  function speakerTurnRows(result) {
    var turns = result && typeof result === "object" ? result.turns : undefined;
    if (!Array.isArray(turns)) { return null; }
    return turns.map(function (t) { return speakerTurnRow(t); });
  }

  // {"責務":"op の結果（JSON の値）が表の形（同じ項目名の平らなオブジェクトの一覧）なら、列と行に分ける","処理":["空でない配列で、最初の要素が項目を持つオブジェクトかを確かめる","各要素が同じ項目名の集まりで、値が文字列・数・真偽・null かを確かめる","値を文字列にして行にする（null は空文字）"],"引数":{"payload":"JSON として読んだ結果の値"},"戻り値":"{columns, rows}（rows は文字列の配列の配列）。表の形でなければ null","副作用":"なし","エラー":"なし（表の形でない時は null を返す）"}
  function tableFromPayload(payload) {
    if (!Array.isArray(payload) || payload.length === 0) { return null; }
    var first = payload[0];
    if (!isPlainObject(first)) { return null; }
    var columns = Object.keys(first);
    if (columns.length === 0 || columns.some(function (c) { return c.trim() === ""; })) { return null; }
    var rows = [];
    for (var i = 0; i < payload.length; i++) {
      var item = payload[i];
      if (!isPlainObject(item) || Object.keys(item).length !== columns.length) { return null; }
      var cells = [];
      for (var j = 0; j < columns.length; j++) {
        var k = columns[j];
        if (!Object.prototype.hasOwnProperty.call(item, k)) { return null; }
        var v = item[k];
        if (v === null) { cells.push(""); }
        else if (typeof v === "string" || typeof v === "number" || typeof v === "boolean") { cells.push(String(v)); }
        else { return null; }
      }
      rows.push(cells);
    }
    return { columns: columns, rows: rows };
  }

  // {"責務":"値がオブジェクト（配列でなく null でもない）かを確かめる","引数":{"x":"検査する値"},"戻り値":"真偽"}
  function isPlainObject(x) { return x !== null && typeof x === "object" && !Array.isArray(x); }

  // ---- 結果の書き出しボタン（U3307）。画面に要素がある時だけ動く ----
  var doc = typeof document !== "undefined" && document.getElementById ? document : null;
  var exportBox = doc ? doc.getElementById("util-export") : null;

  // {"責務":"Markdown の表の文字列を、表示用の表の形（同じ見出しの辞書の一覧）にする。区切りのパイプは \\| で書かれた値を戻す","処理":["行に分け、先頭の行を見出し、二行目を区切りとして確かめる","見出しの欄を取り出し、重複や空があれば null にする","各データ行を見出しの名前で辞書にし、足りない欄は空文字にする","データ行が無い・形が違う時は null"],"引数":{"text":"Markdown の表の文字列"},"戻り値":"辞書の一覧（値は文字列）。表でなければ null","副作用":"なし","エラー":"なし（形が違えば null）"}
  function markdownTablePayload(text) {
    if (typeof text !== "string") { return null; }
    var lines = text.split("\n").filter(function (l) { return l.trim() !== ""; });
    if (lines.length < 3 || !/^\|/.test(lines[0]) || !/^\|(\s*-+\s*\|)+\s*$/.test(lines[1])) { return null; }
    // 見出しと行の欄は、パイプで分ける（\\| は欄の中のパイプ）
    var splitRow = function (line) {
      var body = line.trim().replace(/^\|/, "").replace(/(^|[^\\])\|$/, "$1");
      return body.split(/(?<!\\)\|/).map(function (c) { return c.trim().replace(/\\\|/g, "|"); });
    };
    var columns = splitRow(lines[0]);
    if (columns.length === 0 || columns.some(function (c) { return c === ""; })) { return null; }
    if (new Set(columns).size !== columns.length) { return null; }
    var rows = [];
    for (var i = 2; i < lines.length; i++) {
      var cells = splitRow(lines[i]);
      var item = {};
      columns.forEach(function (c, j) { item[c] = j < cells.length ? cells[j] : ""; });
      rows.push(item);
    }
    return rows.length > 0 ? rows : null;
  }

  // {"責務":"画面に出ている結果から表を取り出す（util-table の表を優先し、無ければ util-out の JSON を読む）","処理":["util-table の中の table があれば、見出しと本文の行を読む","なければ util-out が見えていて中身があれば JSON として読み、tableFromPayload に渡す","どちらでも無ければ null"],"引数":{},"戻り値":"{columns, rows} か null","副作用":"なし（画面の読み取りだけ）","エラー":"JSON が読めない時は null"}
  function currentTable() {
    var tbl = doc.querySelector("#util-table table");
    if (tbl) {
      var columns = Array.prototype.map.call(tbl.querySelectorAll("thead th"), function (th) { return th.textContent; });
      var rows = Array.prototype.map.call(tbl.querySelectorAll("tbody tr"), function (tr) {
        return Array.prototype.map.call(tr.querySelectorAll("td"), function (td) { return td.textContent; });
      });
      return columns.length > 0 ? { columns: columns, rows: rows } : null;
    }
    var outEl = doc.getElementById("util-out");
    if (!outEl || outEl.hidden || !outEl.textContent) { return null; }
    try {
      var parsed = JSON.parse(outEl.textContent);
      // 表の Markdown の文字列（記録の表の結果）は、表の形に直してから使う
      if (typeof parsed === "string") { parsed = markdownTablePayload(parsed); }
      return tableFromPayload(parsed);
    } catch (e) { return null; }
  }

  // {"責務":"結果の表を表示用の箱（util-table）に、textContent で組んで入れる。表の形でなければ箱を空のままにする","処理":["箱を空にする","tableFromPayload で表の形かを確かめる（表の形でなければ false を返す）","thead に列の見出し（th）、tbody に行（td）を作って箱に入れる"],"引数":{"doc":"要素を作る文書","box":"表を入れる要素（util-table）","payload":"JSON として読んだ結果の値"},"戻り値":"表を出したら真、出さなかったら偽","副作用":{"画面":"box の中身を作り直す"},"エラー":"なし（表の形でない時は偽を返し、箱は空のまま）"}
  function renderResultTable(doc, box, payload) {
    box.textContent = "";
    var t = tableFromPayload(payload);
    if (!t) { return false; }
    var table = doc.createElement("table");
    var thead = doc.createElement("thead");
    var headRow = doc.createElement("tr");
    // 列の見出しは文字として入れる（HTML として解釈させない）
    t.columns.forEach(function (c) {
      var th = doc.createElement("th");
      th.scope = "col";
      th.textContent = c;
      headRow.appendChild(th);
    });
    thead.appendChild(headRow);
    table.appendChild(thead);
    var tbody = doc.createElement("tbody");
    t.rows.forEach(function (cells) {
      var tr = doc.createElement("tr");
      cells.forEach(function (c) {
        var td = doc.createElement("td");
        td.textContent = c;
        tr.appendChild(td);
      });
      tbody.appendChild(tr);
    });
    table.appendChild(tbody);
    box.appendChild(table);
    return true;
  }

  // {"責務":"util-out の JSON が表の形なら util-table に表として出し、JSON の欄は隠す。表の形でなければ JSON の欄をそのまま残す","処理":["util-out が見えていて中身がある時だけ動く（隠れている時は app.js の区間の表などに任せる）","JSON を読み、renderResultTable で表にする","表になれば util-out を隠す。表にならなければ util-table は空のままにする"],"引数":{},"戻り値":"なし","副作用":{"画面":"util-table の中身と util-out の表示を切り替える"},"エラー":"JSON が読めない時は表にしない（util-out はそのまま）"}
  function renderResult() {
    var outEl = doc.getElementById("util-out");
    var box = doc.getElementById("util-table");
    if (!outEl || outEl.hidden || !outEl.textContent) { return; }
    var payload;
    try { payload = JSON.parse(outEl.textContent); } catch (e) { box.textContent = ""; return; }
    // 表の Markdown の文字列は表として出す（表でなければ null になり、JSON の欄がそのまま残る）
    if (typeof payload === "string") { payload = markdownTablePayload(payload); }
    if (renderResultTable(doc, box, payload)) { outEl.hidden = true; } else { box.textContent = ""; }
  }

  // {"責務":"書き出しの文言を状態の欄に出す","引数":{"text":"文言","isError":"誤りの時は真"},"戻り値":"なし","副作用":{"画面":"util-export-status の文を更新する"}}
  function exportStatus(text, isError) {
    var el = doc.getElementById("util-export-status");
    el.textContent = text;
    el.className = isError ? "status error" : "status";
  }

  // {"責務":"表の形の時だけ書き出しボタンを見せる。コピーは navigator.clipboard がある時だけ出す","処理":["現在の結果から表を取り出す","表が無ければ書き出しの箱を隠す","表があれば箱を見せ、コピーのボタンは clipboard の有無で出し分ける"],"引数":{},"戻り値":"なし","副作用":{"画面":"util-export の表示を切り替える"}}
  function refreshExport() {
    if (!exportBox) { return; }
    var t = currentTable();
    exportBox.hidden = t === null;
    doc.getElementById("util-md").hidden = !(typeof navigator !== "undefined" && navigator.clipboard);
  }

  // {"責務":"表を CSV にして端末へ保存する（Blob と a 要素の download。Excel で読めるよう先頭に BOM を付ける）","処理":["表を取り出し、EX.tableToCsv で CSV にする","Blob を作り、object URL を a 要素の href にして click する","object URL を後で解放する"],"引数":{},"戻り値":"なし","副作用":{"画面":"保存の文を更新する","ファイル":"利用者の端末へ CSV を保存する（通信はしない）"},"エラー":"表が無い・形が合わない時は文言を出して止める"}
  function saveCsv() {
    var t = currentTable();
    if (!t) { exportStatus("表がありません", true); return; }
    var csv;
    try { csv = EX.tableToCsv(t.columns, t.rows); } catch (e) { exportStatus("表にできませんでした: " + e.message, true); return; }
    var blob = new Blob(["﻿" + csv], { type: "text/csv;charset=utf-8" });
    var url = URL.createObjectURL(blob);
    var a = doc.createElement("a");
    a.href = url;
    a.download = doc.getElementById("util-op").value + ".csv";
    doc.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
    exportStatus("CSV を保存しました", false);
  }

  // {"責務":"表を Markdown にして clipboard へコピーする","処理":["表を取り出し、EX.tableToMarkdown で Markdown にする","navigator.clipboard.writeText で書き込む","成否の文を出す"],"引数":{},"戻り値":"なし","副作用":{"画面":"コピーの文を更新する","クリップボード":"Markdown の文字列を書き込む"},"エラー":"表が無い・形が合わない・書き込みの失敗は文言を出す"}
  function copyMarkdown() {
    var t = currentTable();
    if (!t) { exportStatus("表がありません", true); return; }
    var md;
    try { md = EX.tableToMarkdown(t.columns, t.rows); } catch (e) { exportStatus("表にできませんでした: " + e.message, true); return; }
    if (!(typeof navigator !== "undefined" && navigator.clipboard)) { exportStatus("この環境ではコピーできません", true); return; }
    navigator.clipboard.writeText(md).then(
      function () { exportStatus("Markdown をコピーしました", false); },
      function () { exportStatus("コピーできませんでした", true); }
    );
  }

  if (exportBox) {
    doc.getElementById("util-csv").addEventListener("click", saveCsv);
    doc.getElementById("util-md").addEventListener("click", copyMarkdown);
    // 結果の欄が変わるたびに、表の形かを見直す（app.js は変えず、欄の変化を見る）
    // 表の形なら util-table に表を出してから、書き出しの箱を見直す（表の出し直しは結果の欄の変化で動く）
    var observer = new MutationObserver(function () { renderResult(); refreshExport(); });
    ["util-out", "util-table"].forEach(function (id) {
      observer.observe(doc.getElementById(id), { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ["hidden"] });
    });
    renderResult();
    refreshExport();
  }

  // {"責務":"学習率の比較の結果（lr_pick の result）を、表の行の一覧（学習率・点数・最良の 3 項目の平らなオブジェクト）にする。点数の小さい順（小さいほど良い）","処理":["scores が項目を持つオブジェクトかを確かめる。違えば空の一覧","有限の数の点数だけを残し、点数の小さい順に並べる","各行の最良の欄は、学習率が best_lr と同じ時だけ「最良」にする"],"引数":{"result":"lr_pick の result（{best_lr, scores} を期待する）"},"戻り値":"平らなオブジェクトの配列（空なら表にしない）","副作用":"なし","エラー":"なし（形が合わない時は空の配列を返す）"}
  function lrResultRows(result) {
    var r = result && typeof result === "object" ? result : {};
    var scores = r.scores;
    if (!isPlainObject(scores)) { return []; }
    var keys = Object.keys(scores).filter(function (k) { return isFiniteNumber(scores[k]); });
    keys.sort(function (a, b) { return scores[a] - scores[b]; });
    return keys.map(function (k) {
      var isBest = isFiniteNumber(r.best_lr) && Number(k) === r.best_lr;
      return { "学習率": k, "点数": String(scores[k]), "最良": isBest ? "最良" : "" };
    });
  }

  // {"責務":"翻訳の検査の結果（{ok, errors}）を、誤りの一覧の表の行にする（行番号と理由の二つの列）","処理":["errors が列でなければ空の列を返す","各誤りを {行番号, 理由} の辞書にする（行番号は文字列）"],"引数":{"result":"check_pairs の戻り値の値"},"戻り値":"表の行の列（{行番号: string, 理由: string} の列）","副作用":"なし","エラー":"なし（形が違う時は空の列）"}
  function translationCheckRows(result) {
    var r = result && typeof result === "object" ? result : {};
    if (!Array.isArray(r.errors)) { return []; }
    return r.errors.filter(isPlainObject).map(function (x) {
      return { "行番号": String(x.line), "理由": String(x.reason) };
    });
  }

  // {"責務":"翻訳の検査の結果から、正しい行の数の文言を作る","引数":{"result":"check_pairs の戻り値の値"},"戻り値":"例: 正しい行 3 件、誤り 1 件","副作用":"なし","エラー":"なし"}
  function translationCheckSummary(result) {
    var r = result && typeof result === "object" ? result : {};
    var ok = isFiniteNumber(r.ok) ? r.ok : 0;
    return "正しい行 " + ok + " 件、誤り " + translationCheckRows(result).length + " 件";
  }

  // {"責務":"対訳データの統計の結果（count・avg_src_len・avg_tgt_len・empty_count）を、項目と値の表の行にする","処理":["結果が辞書でなければ空の配列を返す","四つの項目を決まった順に並べ、値を文字列にする（平均は小数第 2 位まで）","有限でない値は空文字にする"],"引数":{"result":"utility_pair_stats の戻り値（pair_stats の辞書）"},"戻り値":"{項目, 値} の辞書の配列（4 行）。形が違う時は空の配列","副作用":"なし","エラー":"なし"}
  function pairStatsRows(result) {
    var r = result && typeof result === "object" ? result : null;
    if (!r) { return []; }
    // 件数と空の件数は整数の表示、平均は常に小数第 2 位まで（2 と 1.50 を並べても桁がそろうように）
    var items = [["件数", "count", false], ["原文の平均の長さ（文字）", "avg_src_len", true], ["訳文の平均の長さ（文字）", "avg_tgt_len", true], ["空の組の件数", "empty_count", false]];
    return items.map(function (it) {
      var x = r[it[1]];
      var text = "";
      if (isFiniteNumber(x)) { text = it[2] ? x.toFixed(2) : String(x); }
      return { "項目": it[0], "値": text };
    });
  }

  // {"責務":"規則表の検査の結果（{ok, problems}）を、問題の一覧の表の行にする（問題の文を一列にする）","処理":["problems が列でなければ空の列を返す","文字列の問題だけを {問題: 文} の行にする"],"引数":{"result":"utility_rule_table_check の結果"},"戻り値":"表の行の列（問題が無ければ空）","副作用":"なし","エラー":"なし"}
  function ruleTableRows(result) {
    var r = result && typeof result === "object" ? result : {};
    if (!Array.isArray(r.problems)) { return []; }
    return r.problems.filter(function (x) { return typeof x === "string"; }).map(function (x) {
      return { "問題": x };
    });
  }

  // {"責務":"規則表の検査の結果から、画面に出す一行の文を作る","処理":["ok が真なら問題が無い旨を返す","偽なら問題の件数を入れた文を返す"],"引数":{"result":"utility_rule_table_check の結果"},"戻り値":"例: 問題は 2 件あります。（問題が無ければ、問題はありません）","副作用":"なし","エラー":"なし"}
  function ruleTableSummary(result) {
    var r = result && typeof result === "object" ? result : {};
    if (r.ok === true) { return "規則表の検査: 問題はありません"; }
    return "規則表の検査: 問題は " + ruleTableRows(result).length + " 件あります";
  }

  var api = {
    ruleTableRows: ruleTableRows,
    ruleTableSummary: ruleTableSummary,
    pairStatsRows: pairStatsRows,
    translationCheckRows: translationCheckRows,
    translationCheckSummary: translationCheckSummary,
    lrResultRows: lrResultRows,
    UTILITY_OPS: UTILITY_OPS,
    UTILITY_TITLES: UTILITY_TITLES,
    UTILITY_FIELDS: UTILITY_FIELDS,
    labelOf: labelOf,
    validateUtility: validateUtility,
    speakerTurnRow: speakerTurnRow,
    speakerTurnRows: speakerTurnRows,
    tableFromPayload: tableFromPayload,
    markdownTablePayload: markdownTablePayload,
    renderResultTable: renderResultTable
  };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; }
  if (root) { root.OllUtilityPanel = api; }
})(typeof window !== "undefined" ? window : (typeof self !== "undefined" ? self : undefined));
