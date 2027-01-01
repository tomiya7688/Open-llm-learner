# 配信の起動口（U143）。N-gram か神経の成果物を、ループバックの一時または指定のポートで配信する。
# {"責務":{"module":"配信の引数を読み、N-gram または神経の配信サーバーを起動する小さな入口"},
#  "処理":["--kind・--model-dir・--port を読む（host は設定 OLL_SERVE_HOST、既定 127.0.0.1。外部は OLL_SERVE_ALLOW_REMOTE=true と OLL_SERVE_TOKEN が必要）","種類に応じて serve.start か serve_neural.start_neural を呼ぶ","起動した URL を一行の JSON で書き、serve_forever で待つ"],
#  "引数":{"argv":"コマンドライン引数（省略時は sys.argv）"},
#  "戻り値":{"exit":"0 は正常終了、2 は引数の誤り"},"副作用":{"通信":"ループバックのみ","標準出力":"起動した URL を一行書く"},
#  "エラー":"引数の誤り・成果物の誤りは終了コード 2 と理由を標準エラーへ書く"}
import argparse
import hmac
import json
import os
import mimetypes
import signal
import sys
import threading
from http.server import ThreadingHTTPServer

import hardware
import idle_daemon
import user_hints
import resource_modes
import serve
import serve_neural
import serve_package
import serve_openai
import audit_log
import cli_admin
import cli_pipeline
import gpu_queue
import tokens
import user_tokens
import user_quota

HOST = "127.0.0.1"  # 既定の配信先はループバック
TOKEN_ENV = "OLL_SERVE_TOKEN"  # トークンは環境変数（設定の値）から受け取る。保存もログ出力もしない
HOST_ENV = "OLL_SERVE_HOST"  # 待ち受けるアドレスの設定（既定は 127.0.0.1）
MODES_ENV = "OLL_SERVE_RESOURCE_MODES"  # 資源の設定（U450）の JSON。無ければ今と同じ動き
REMOTE_ENV = "OLL_SERVE_ALLOW_REMOTE"  # "true" の時だけ外部のアドレスを許す
AUDIT_ENV = "OLL_SERVE_AUDIT_LOG"  # 監査記録（追記のみの JSONL）のパス。無ければ記録しない（U544）
MIN_TOKEN = 16  # トークンの最短の文字数
GUI_DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "gui", "chat"))  # 配信する画面のフォルダ（リポジトリの gui/chat）
LEARN_DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "gui", "learn"))  # 学習画面のフォルダ（リポジトリの gui/learn。U397）
SERIAL_LOCK = threading.Lock()  # /ops/ 以外の POST（生成など）を一件ずつにする錠。学習中に停止要求を受けるため並行で受けるが、従来の直列の動きは保つ（U482）
AGENT_DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "gui", "agent"))  # エージェント画面のフォルダ（リポジトリの gui/agent。U730）
TRIAL_MAX_TOKENS = 64  # 学習画面の試し打ち（package_run）の続きの長さの上限（U562。gui/learn/app.js と同じ）
TRIAL_MAX_CHARS = 500  # 試し打ちの入力文字数の上限（U562）
LEARN_OPS = ("utility_barcode", "utility_transpose", "utility_captions", "train", "evaluate", "package_describe", "profile_defaults", "preset_list", "package_run", "auto_tune", "artifact_list", "artifact_delete", "env_setup", "profile_save", "profile_load", "artifact_delete_file", "bundle_export", "bundle_import", "pause", "resume", "audit_view", "benchmark_history_read", "profile_export", "profile_import", "utility_unit", "utility_wareki", "utility_terms", "utility_redact", "utility_diff", "utility_exif", "utility_timeline", "utility_geojson", "utility_stl", "alternatives_text", "utility_speaker_turns","utility_one_hand_order", "utility_annotation_layout", "utility_shopping", "utility_flashcards_parse", "utility_flashcards_write", "utility_deadline", "utility_toc", "utility_readability", "utility_table_check", "utility_chunks", "utility_jsonl", "utility_model_card", "utility_loss_trend", "utility_spaced", "utility_preset", "utility_biblio_search", "utility_biblio_format", "utility_code_check", "utility_musicxml_read", "utility_crossref_query", "utility_barcode_scan", "utility_moe_gguf_plan", "utility_interp_pipeline", "utility_choreo_steps", "utility_musicxml_to_abc", "utility_crossref_to_bibtex", "utility_win_record", "utility_wind", "utility_attendance", "utility_period_span", "utility_setlist", "utility_serial", "utility_yield", "utility_sport_pace", "utility_repair_log", "utility_reading_list", "utility_frame_size", "utility_observation_log", "utility_proof_log", "utility_process_log", "utility_reorder_list", "utility_sales_period", "utility_order_slip", "utility_modelfile", "utility_model_card_md", "utility_lr_pick", "utility_stability", "utility_text_chunks", "utility_code_records", "utility_rule_pairs", "utility_translation_check", "utility_template_render", "utility_template_names", "utility_records_table")  # 学習画面から POST /ops/<名前> で呼べる既存の op（trainer.OPS の中の許可リスト。U397。一時停止と再開は U1319。監査の閲覧は読むだけで U1404。評価の履歴の読み取りは U1408。設定の単独ファイルの書き出しと取り込みは U1407。補助機能の九つは U1911。回答の複数案は U2010。補助機能の三つの op（U2804）。第十一陣と第十二陣の十七個（assist_ops3・assist_ops4）。第十三陣の四つ（U3804・U3805・U3807・U3808）は assist_ops3）
LEARN_OPS = LEARN_OPS + ("agent_run", "agent_tools")  # エージェントの画面から道具を呼ぶ op（W8）。trainer.OPS の agent_run を許可リストに足す
LEARN_OPS = LEARN_OPS + ("agent_interrupt",)  # エージェントの画面の中断（W41）。動いている agent_run を次の段の前で止める op
LEARN_OPS = LEARN_OPS + ("runtime_export",)  # 学習画面の「GGUF に書き出す」から呼ぶ op（W20）。trainer.OPS の runtime_export を許可リストに足す
LEARN_OPS = LEARN_OPS + ("diffusion_train",)  # 学習画面の拡散の学習（W21。gui/learn/app.js が POST /ops/diffusion_train を呼ぶ）
LEARN_OPS = LEARN_OPS + ("utility_spec_check", "utility_graph_validate", "utility_graph_cir", "utility_relation_apply", "utility_relation_discover", "utility_propagate", "utility_recompute_count", "utility_memory_run", "utility_hit_rate", "utility_combine_scores", "utility_gap_report", "utility_reuse_plan", "utility_reuse_missing",)  # 利用者の補助機能の第十二陣（13 op）。学習画面の選択欄から POST /ops/<name> で呼ぶ
LEARN_OPS = LEARN_OPS + ("utility_semnet_spread", "utility_semnet_top", "utility_tsn_compare", "utility_tsn_plan", "utility_grid", "utility_combo_top", "utility_ema", "utility_memory_write",)  # 利用者の補助機能の第十三陣（8 op）。学習画面の選択欄から POST /ops/<name> で呼ぶ
LEARN_OPS = LEARN_OPS + ("utility_rule_conflicts", "utility_weighted_neighbors", "utility_shard_lookup", "utility_shard_size", "utility_estimate_check",)  # 利用者の補助機能の第十四陣（5 op）。学習画面の選択欄から POST /ops/<name> で呼ぶ
LEARN_OPS = LEARN_OPS + ("utility_stop_compare", "utility_activation_bytes",)  # 利用者の補助機能の第十四陣の追加（2 op）。学習画面の選択欄から POST /ops/<name> で呼ぶ
LEARN_OPS = LEARN_OPS + ("utility_resource_decide", "utility_task_apply", "utility_stop_plan", "utility_method_recommend", "utility_registry_check", "utility_preset_expand", "utility_flow_order", "utility_contract_check",)  # 利用者の補助機能の第十五陣（8 op）。学習画面の選択欄から POST /ops/<name> で呼ぶ
LEARN_OPS = LEARN_OPS + ("utility_memory_plan",)  # 利用者の補助機能の第十五陣（メモリ計画）。学習画面の選択欄から呼ぶ
LEARN_OPS = LEARN_OPS + ("utility_action_search", "utility_action_combine", "utility_score_aggregate", "utility_retention_check", "utility_recycle_plan", "utility_capability_match", "utility_usage_profile", "utility_export_plan",)  # 利用者の補助機能の第十六陣（8 op）。学習画面の選択欄から POST /ops/<name> で呼ぶ
LEARN_OPS = LEARN_OPS + ("utility_layer_stream", "utility_expert_cache", "utility_lora_plan",)  # 利用者の補助機能の第十六陣（逐次読込の計画・3 op）
LEARN_OPS = LEARN_OPS + ("utility_safetensors_header", "utility_gguf_header", "utility_script_check", "utility_comfy_check", "utility_image_input_check",)  # 利用者の補助機能の第十七陣（5 op）
LEARN_OPS = LEARN_OPS + ("utility_pt_safe_check",)  # 利用者の補助機能の第十七陣（pt の検査・1 op）
LEARN_OPS = LEARN_OPS + ("utility_call",)  # 利用者の計算の関数を一覧から呼ぶ（第十八陣）
LEARN_OPS = LEARN_OPS + ("utility_call_list",)  # 計算の関数の一覧（画面の検索欄用、第十八陣）
LEARN_OPS = LEARN_OPS + ("utility_selective_scan", "utility_delta_update", "utility_weight_share", "utility_early_exit", "utility_apply_rules", "utility_local_next", "utility_strategy", "utility_cache_rate", "utility_pareto", "utility_budget_best", "utility_space_count", "utility_space_mix", "utility_paired_win", "utility_forgetting", "utility_segment", "utility_char_class",)  # 利用者の補助機能の第十一陣（16 op）。学習画面の選択欄から POST /ops/<name> で呼ぶ
LEARN_OPS = LEARN_OPS + ("utility_causal_check", "utility_hw_profile", "utility_resource_budget", "utility_bench_summary", "utility_iter_budget", "utility_ngram_plan", "utility_op_chain", "utility_preset_hw", "utility_logic_gate", "utility_ternary", "utility_hdc", "utility_shift", "utility_contamination", "utility_dedupe", "utility_distill_mix", "utility_capacity_schedule", "utility_budget_alloc", "utility_entropy", "utility_adaptive_steps",)  # 利用者の補助機能の第十陣（19 op）。学習画面の選択欄から POST /ops/<name> で呼ぶ
LEARN_OPS = LEARN_OPS + ("diffusion_generate",)  # 学習画面の拡散の生成（W21。gui/learn/app.js）
LEARN_OPS = LEARN_OPS + ("model_fetch",)  # 学習画面のモデルの取得（W21。gui/learn/app.js）
LEARN_OPS = LEARN_OPS + ("spill_offer",)  # 退避先の提案（W21。gui/learn/app.js が callOp で呼ぶ）
LEARN_OPS = LEARN_OPS + ("spill_choice",)  # 退避先の利用者の選択（W21。gui/learn/app.js が callOp で呼ぶ）
LEARN_OPS = LEARN_OPS + ("preflight",)  # 学習データの事前検査（N205。gui/learn/app.js が callOp("preflight", {dataset}) で呼ぶ）
LEARN_OPS = LEARN_OPS + ("bm25_build",)  # 学習画面の課題欄（gui/learn/tasks.js の task.op）の BM25 の作成（W21）
LEARN_OPS = LEARN_OPS + ("utility_artifact_lifecycle_op",)  # 成果物の昇格・巻き戻し・整理の計画と実行（設計書 8〜10。assist_ops_lifecycle が trainer.OPS に登録する。画面は未実装）
LEARN_OPS = LEARN_OPS + ("wait_estimate_op",)
LEARN_OPS = LEARN_OPS + ("utility_validation_report_op",)  # 学習の分厚い検証の報告（records と reference_inputs から検証の報告を返す。学習画面の結果欄に出す）  # 学習画面の順番待ちの見積もり（推定。gui/learn/app.js が callOp で呼ぶ。assist_ops_wait が登録する）
LEARN_OPS = LEARN_OPS + ("layer_sizes_op",)
LEARN_OPS = LEARN_OPS + ("utility_horse_weight", "utility_journal_balance", "utility_guard_shift", "utility_visit_schedule")
LEARN_OPS = LEARN_OPS + ("utility_label_check", "utility_search_normalize", "utility_image_prompt")  # 画面の補助操作パネルから呼ぶ第九陣の op（assist_ops9）  # 学習済みモデルの層ごとの大きさ（model_dir 直下の通常ファイルを名前順に返す。読むだけ。assist_ops_layers が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("progress_status_op",)  # 学習画面の評価の進み具合（gui/learn/app.js が 2 秒ごとに呼ぶ。assist_ops_progress が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_dataset_mapping",)  # Task 定義・Dataset Mapping・プリセット推薦（U851。validate・recommend・map。assist_ops_task が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("judgment_train",)  # 学習画面の課題欄の判断（judgment）の学習（W21）
LEARN_OPS = LEARN_OPS + ("utility_sign_gloss_op",)  # 学習画面の補助機能の手話の語順（U2106。gui/learn/utility_panel.js から callOp で呼ぶ）
LEARN_OPS = LEARN_OPS + ("utility_local_profiles_op",)  # 学習画面の補助機能の利用者ごとの保存先（U2102）
LEARN_OPS = LEARN_OPS + ("utility_secure_store_op",)  # 学習画面の補助機能の保存データの暗号化（U2107）。秘密の値は結果に出さない
LEARN_OPS = LEARN_OPS + ("utility_braille_op",)  # 学習画面の補助機能の点字の出力（U2103）
LEARN_OPS = LEARN_OPS + ("utility_dialect_op",)  # 学習画面の補助機能の方言の変換（U2105）
LEARN_OPS = LEARN_OPS + ("utility_config_resolve_op",)  # 実行前の設定の解決（N311）。既定値に利用者の指定を重ねた結果と変わった項目を返す（assist_ops_config が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_consent_op",)  # 保護者の同意の判定（U2008）。画面の表示は未実装で、op の呼び出しだけ許可する
LEARN_OPS = LEARN_OPS + ("ranker_train",)  # 学習画面の課題欄の規則・検索（ranker）の学習（W21）
LEARN_OPS = LEARN_OPS + ("seq2seq_train",)  # 学習画面の課題欄の翻訳・校正・補足（seq2seq）の学習（W21）
LEARN_OPS = LEARN_OPS + ("img2txt_train",)  # 学習画面の課題欄の画像説明（img2txt）の学習（W21）
LEARN_OPS = LEARN_OPS + ("train_all",)  # 学習画面の「train-all を実行」から呼ぶ op（W25）。cli_pipeline.train_all_op を trainer.OPS に登録する
LEARN_OPS = LEARN_OPS + ("txt2img_train",)  # 学習画面の課題欄の画像生成（txt2img）の学習（W21）
LEARN_OPS = LEARN_OPS + ("checkpoint_status",)  # 学習画面のチェックポイントの件数・容量・上限の欄（Z116）。読むだけの op
LEARN_OPS = LEARN_OPS + ("checkpoint_retention_op",)  # 学習画面の保持の結果（retention summary）の計画。読むだけ（checkpoint_retention_op.py が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("neo_call",)  # 学習画面から呼ぶ Neo の学習操作 neo_call（Z141）。許可リストの neo_*_text 関数だけを名前と引数で呼ぶ
LEARN_OPS = LEARN_OPS + ("resume_state_check",)  # 学習画面の再開ボタン（G14）が呼ぶ再開状態の検査。resume_state_op が trainer.OPS に登録する
LEARN_OPS = LEARN_OPS + ("utility_glossary_check", "utility_proofread_diff")  # 用語集の検査（glossary_check）と校正の差分（proofread_diff）の二つ（W05。assist_ops8 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_annotation_position",)  # 補足説明の挿入位置（annotation_position）の op（W10。assist_ops9 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_pair_stats",)  # 対訳データの統計（pair_stats）の op（H06。画面の補助機能から呼ぶ。assist_ops9 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_time_window_check",)  # 推論時学習の上限の検査（time_train_limits.check_limits）の op（H05。assist_ops9 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_paragraph_split",)  # 長文の段落の境界での分割（paragraph_split）の op（P01。assist_ops9 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_batch_fit_op", "utility_grad_accum_op", "utility_lr_scale_op", "utility_ckpt_name_op", "utility_prompt_render_op", "utility_license_check_op", "utility_display_format_op", "utility_model_slug_op")  # 第十九陣の配信 op（W20〜W27。assist_ops10 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_eta_op", "utility_loss_summary_op", "utility_output_name_op", "utility_line_filter_op", "utility_eval_split_op", "utility_inference_stop_op", "utility_storage_plan_op", "utility_run_compare_op")  # 第二十二陣の配信 op（W28〜W35。assist_ops11 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_resource_summary_op", "utility_hardware_tier_op", "utility_preset_recommend_op", "utility_resource_contract_op", "utility_eval_overlap_op", "utility_data_mix_plan_op", "utility_lang_code_op", "utility_width_normalize_op")  # 第二十三陣の配信 op（W37〜W44。assist_ops12 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_corpus_dedupe_op", "utility_markdown_check_op", "utility_bad_text_repair_op", "utility_check_report_op", "utility_rule_table_sort_op", "utility_storage_warning_op", "utility_checkpoint_list_op", "utility_checkpoint_budget_op")  # 第二十四陣の配信 op（W45〜W52。assist_ops13 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_eviction_read",)  # GPU 退避の計画の記録の読取り（W13。eviction_read_op が trainer.OPS に登録する。読むだけ）
LEARN_OPS = LEARN_OPS + ("utility_evacuation_plan", "utility_rule_table_check", "utility_bad_text", "utility_length_histogram", "utility_checkpoint_keep", "utility_proofread_priority", "utility_image_size")  # 第十六陣（W16〜W19）の七つの op。assist_ops9 が trainer.OPS に登録する（読むだけ・計画だけで、ファイルは消さない）
LEARN_OPS = LEARN_OPS + ("utility_parallel_pair_op", "utility_search_terms_op", "utility_image_filename_op", "utility_keep_plan_op")  # 第二十五陣の配信 op（W53〜W56。assist_ops14 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_chat_export_op", "utility_doc_search_op", "utility_dataset_split_op", "utility_csv_profile_op", "utility_bilingual_pair_op", "utility_dedupe_check_op", "utility_date_format_ja_op", "utility_dataset_normalize_op")  # 第二十六陣の配信 op（W57〜W64。assist_ops15 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_code_comment_strip_op", "utility_csv_quote_balance_op", "utility_detect_structured_format_op", "utility_decision_extract_op", "utility_doc_diff_op", "utility_bracket_balance_op", "utility_data_contamination_op", "utility_char_split_op")  # 第二十七陣の配信 op（W65〜W72。assist_ops16 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_close_brackets_suffix_op", "utility_code_fence_extract_op", "utility_code_token_split_op", "utility_csv_column_consistency_op", "utility_curriculum_order_op", "utility_daily_totals_op", "utility_document_structure_summary_op", "utility_child_terms_op")  # 第二十八陣の配信 op（W73〜W80。assist_ops17 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_bench_record_op", "utility_adaptive_halt_op", "utility_bitnet_quant_op")  # 第二十九陣の配信 op（W95〜W97。assist_ops18 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_hf_token_source_op", "utility_hf_token_display_op", "utility_hf_cli_args_op")  # 第三十陣の配信 op（W98〜W100。assist_ops19 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_hf_fetch_plan_op", "utility_hf_live_check_op")  # 第三十一陣の配信 op（W101〜W102。assist_ops20 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_unchecked_items_op", "utility_unread_members_op")  # 第三十二陣の配信 op（W81〜W82。assist_ops21 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_token_window_split_op", "utility_trim_context_op")  # 第三十三陣の配信 op（W83〜W84。assist_ops22 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_split_bill_op", "utility_dms_to_decimal_op")  # 第三十四陣の配信 op（W85〜W86。assist_ops23 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_to_standard_op",)  # 第三十五陣の配信 op（W87。assist_ops24 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_list_format_names_op",)  # 第三十六陣の配信 op（W88。assist_ops25 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_iter_lines_op", "utility_external_send_warning_op", "utility_classify_char_op", "utility_xml_tag_balance_op", "utility_latex_math_delimiter_check_op", "utility_neo_chat_history_count_check_op",)  # 第三十七陣の配信 op（W89〜W94。assist_ops26 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_model_fit_check_op", "utility_eval_gate_op", "utility_checkpoint_resume_point_op", "utility_chat_image_prompt_check_op", "utility_chat_image_seed_check_op", "utility_dataset_split_ratio_check_op", "utility_model_license_check_op", "utility_export_filename_op",)  # 第三十八陣の配信 op（W105〜W112。assist_ops27 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_context_fit_check_op", "utility_eval_regress_check_op", "utility_chat_image_steps_check_op", "utility_chat_image_resolution_check_op", "utility_dataset_format_check_op", "utility_vocab_size_check_op", "utility_train_eval_every_check_op", "utility_agent_step_limit_check_op",)  # 第三十九陣の配信 op（W113〜W120。assist_ops28 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_chat_image_negative_check_op", "utility_chat_image_quality_check_op", "utility_checkpoint_keep_check_op", "utility_checkpoint_interval_check_op", "utility_model_param_check_op", "utility_dataset_split_sum_check_op", "utility_eval_pass_check_op", "utility_agent_timeout_check_op",)  # 第四十陣の配信 op（W121〜W128）。学習の状態には触れない
LEARN_OPS = LEARN_OPS + ("utility_agent_pause_check_op", "utility_agent_retry_check_op", "utility_agent_memory_limit_check_op", "utility_agent_input_size_check_op", "utility_agent_log_size_check_op", "utility_agent_handoff_limit_check_op", "utility_agent_timeout_mode_check_op", "utility_agent_tool_count_check_op",)  # 第四十一陣の配信 op（W129〜W136）。学習の状態には触れない
LEARN_OPS = LEARN_OPS + ("utility_agent_scope_check_op", "utility_agent_role_name_check_op", "utility_agent_tool_arg_count_check_op", "utility_agent_memory_key_check_op", "utility_agent_result_format_check_op", "utility_agent_done_ratio_check_op", "utility_agent_error_check_op", "utility_agent_plan_title_check_op",)  # 第四十二陣の配信 op（W137〜W144）。学習の状態には触れない
LEARN_OPS = LEARN_OPS + ("utility_agent_step_name_check_op", "utility_agent_step_order_check_op", "utility_agent_resume_check_op", "utility_agent_retry_count_check_op", "utility_agent_budget_money_check_op", "utility_agent_cost_guard_check_op", "utility_agent_confirm_needed_check_op", "utility_agent_output_size_check_op",)  # 第四十三陣の配信 op（W145〜W152）。学習の状態には触れない
LEARN_OPS = LEARN_OPS + ("utility_agent_step_check_op", "utility_agent_step_state_check_op", "utility_agent_tool_name_check_op", "utility_agent_memory_check_op", "utility_agent_memory_scope_check_op", "utility_agent_scope_list_check_op", "utility_action_confirm_check_op", "utility_bench_pick_check_op",)  # 第四十四陣の配信 op（W153〜W160。assist_ops33 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_batch_mem_check_op", "utility_batch_size_fit_check_op", "utility_batch_size_check_op", "utility_ascii_ratio_check_op", "utility_bpe_merge_count_check_op", "utility_bench_tasks_check_op", "utility_alt_text_len_check_op", "utility_agent_trace_line_check_op",)  # 第四十五陣の配信 op（W161〜W168。assist_ops34 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_agent_backoff_ms_check_op", "utility_api_key_present_check_op", "utility_ascii_check_op", "utility_bench_name_check_op", "utility_best_metric_mode_check_op", "utility_beta_pair_check_op", "utility_blank_line_check_op", "utility_bubble_width_check_op",)  # 第四十六陣（W169〜W176）
LEARN_OPS = LEARN_OPS + ("utility_budget_check_op", "utility_busy_pause_check_op", "utility_caption_length_check_op", "utility_char_ratio_check_op", "utility_chat_attachment_kind_check_op", "utility_chat_attachment_name_check_op", "utility_chat_audio_length_check_op", "utility_chat_bubble_width_check_op",)  # 第四十七陣（W177〜W184）
LEARN_OPS = LEARN_OPS + ("utility_chat_code_block_lang_check_op", "utility_chat_code_fence_check_op", "utility_chat_context_fill_check_op", "utility_chat_context_used_check_op", "utility_chat_copy_format_check_op", "utility_chat_edit_check_op", "utility_chat_edit_state_check_op", "utility_chat_empty_input_check_op",)  # 第四十八陣（W185〜W192）
LEARN_OPS = LEARN_OPS + ("utility_chat_export_name_check_op", "utility_chat_folder_name_check_op", "utility_chat_font_size_check_op", "utility_chat_history_trim_check_op", "utility_chat_image_aspect_check_op", "utility_chat_image_batch_check_op", "utility_chat_image_type_check_op", "utility_chat_import_format_check_op",)  # 第四十九陣（W193〜W200）
LEARN_OPS = LEARN_OPS + ("utility_chat_keep_alive_check_op", "utility_chat_keyboard_shortcut_check_op", "utility_chat_language_code_check_op", "utility_chat_markdown_heading_check_op", "utility_chat_max_tokens_check_op", "utility_chat_message_id_check_op", "utility_chat_message_len_check_op", "utility_chat_mic_state_check_op")  # 第五十陣（W201〜W208）の配信 op。学習の状態には触れない
LEARN_OPS = LEARN_OPS + ("utility_chat_mode_cores_check_op", "utility_chat_mode_yield_check_op", "utility_chat_name_check_op", "utility_chat_newline_check_op", "utility_chat_notify_check_op", "utility_chat_pin_count_check_op", "utility_chat_quiet_hours_check_op", "utility_chat_reaction_check_op")  # 第五十一陣（W209〜W216）の配信 op。学習の状態には触れない
LEARN_OPS = LEARN_OPS + ("utility_ckpt_count_check_op", "utility_ckpt_disk_check_op", "utility_ckpt_file_check_op", "utility_ckpt_interval_check_op", "utility_checkpoint_every_check_op", "utility_checkpoint_size_check_op", "utility_cli_flag_name_check_op", "utility_cmd_safety_check_op")  # 第五十二陣（W217〜W224）の配信 op。学習の状態には触れない
LEARN_OPS = LEARN_OPS + ("utility_chat_draft_save_check_op", "utility_chat_history_count_check_op", "utility_chat_image_attach_check_op", "utility_chat_image_count_check_op", "utility_chat_image_guidance_check_op", "utility_chat_regen_count_check_op", "utility_chat_reply_length_check_op", "utility_chat_role_check_op")  # 第五十三陣（W225〜W232）の配信 op。学習の状態には触れない
LEARN_OPS = LEARN_OPS + ("utility_chat_search_query_check_op", "utility_chat_search_scope_check_op", "utility_chat_session_limit_check_op", "utility_chat_session_name_check_op", "utility_chat_share_expiry_check_op", "utility_chat_share_guard_check_op", "utility_chat_speed_tps_check_op", "utility_chat_stop_state_check_op")  # 第五十四陣の配信 op（W233〜W240。assist_ops43 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_chat_stream_delay_ms_check_op", "utility_chat_system_prompt_check_op", "utility_chat_temperature_check_op", "utility_chat_top_p_check_op", "utility_agent_trace_count_check_op", "utility_char_class_check_op", "utility_chat_theme_check_op", "utility_chat_tokens_per_sec_check_op")  # 第五十五陣の配信 op（W241〜W248。assist_ops44 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_chat_ttft_ms_check_op", "utility_chat_unread_count_check_op", "utility_chat_voice_speed_check_op", "utility_click_target_check_op", "utility_clip_norm_check_op", "utility_clock_slot_check_op", "utility_color_hex_check_op", "utility_composition_check_op")  # 第五十六陣の配信 op（W249〜W256。assist_ops45 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_data_dup_check_op", "utility_data_dup_ratio_check_op", "utility_data_empty_check_op", "utility_data_empty_ratio_check_op", "utility_data_encoding_check_op", "utility_data_file_kind_check_op", "utility_data_label_count_check_op", "utility_data_license_check_op","utility_data_line_count_check_op", "utility_data_line_length_check_op", "utility_data_long_row_check_op", "utility_data_min_len_check_op", "utility_data_name_check_op", "utility_data_pii_count_check_op", "utility_data_sample_check_op", "utility_data_schema_check_op", "utility_data_seed_check_op", "utility_data_source_kind_check_op", "utility_data_split_check_op", "utility_data_split_ratio_check_op", "utility_data_token_count_check_op", "utility_data_version_check_op", "utility_dataset_dup_rate_check_op", "utility_dataset_empty_check_op", "utility_dropout_check_op", "utility_dropout_range_check_op", "utility_dtype_fallback_check_op", "utility_early_stop_check_op", "utility_encoding_name_check_op", "utility_env_name_check_op", "utility_env_var_name_check_op", "utility_epoch_count_check_op", "utility_disk_free_check_op", "utility_disk_io_warn_check_op", "utility_download_resume_check_op", "utility_eval_sample_count_check_op", "utility_eval_score_check_op", "utility_eval_seconds_check_op", "utility_eval_set_name_check_op", "utility_eval_split_check_op", "utility_dataset_split_names_check_op", "utility_default_check_op", "utility_dim_check_op", "utility_eps_check_op", "utility_eta_hours_check_op", "utility_eval_gap_check_op", "utility_eval_metric_name_check_op", "utility_eval_ppl_check_op", "utility_error_retry_check_op", "utility_eval_repeat_check_op", "utility_eval_report_name_check_op", "utility_evict_order_check_op", "utility_export_format_check_op", "utility_export_name_check_op", "utility_export_ready_check_op", "utility_export_target_check_op", "utility_field_name_check_op", "utility_file_ext_check_op", "utility_file_stem_check_op", "utility_first_token_check_op", "utility_float_range_check_op", "utility_focus_ring_check_op", "utility_font_scale_check_op", "utility_font_size_check_op", "utility_fan_percent_check_op", "utility_footnote_count_check_op", "utility_generate_length_check_op", "utility_glossary_term_check_op", "utility_gpu_clock_check_op", "utility_gpu_index_check_op", "utility_gpu_mem_ratio_check_op", "utility_gpu_name_check_op", "utility_dataset_long_row_check_op", "utility_dataset_name_check_op", "utility_gpu_percent_check_op", "utility_gpu_share_check_op", "utility_gpu_util_check_op", "utility_grad_clip_check_op", "utility_grad_clip_status_check_op", "utility_grad_norm_check_op", "utility_label_count_check_op", "utility_label_smoothing_check_op", "utility_lang_code_check_op", "utility_layer_count_check_op", "utility_layer_name_check_op", "utility_learning_rate_check_op", "utility_license_accept_check_op", "utility_license_id_check_op", "utility_list_count_check_op", "utility_locale_check_op", "utility_log_level_check_op", "utility_lora_rank_check_op", "utility_loss_delta_check_op", "utility_loss_spike_check_op", "utility_lr_warn_check_op", "utility_manifest_key_check_op", "utility_handoff_needed_check_op", "utility_hash_format_check_op", "utility_head_divisible_check_op", "utility_help_topic_check_op", "utility_hf_file_name_check_op", "utility_hf_repo_id_check_op", "utility_hf_revision_check_op", "utility_hf_token_shape_check_op", "utility_hidden_size_check_op", "utility_history_limit_check_op", "utility_holdout_ratio_check_op", "utility_hour_in_window_check_op", "utility_hours_text_check_op", "utility_hub_repo_check_op", "utility_hub_repo_id_check_op", "utility_idle_detect_check_op", "utility_idle_percent_check_op", "utility_idle_window_check_op", "utility_idle_yield_check_op", "utility_image_attach_check_op", "utility_max_length_check_op", "utility_max_new_tokens_check_op", "utility_max_tokens_check_op", "utility_mem_release_check_op", "utility_image_attach_limit_check_op", "utility_image_ext_check_op", "utility_image_format_check_op", "utility_image_prompt_check_op", "utility_image_prompt_len_check_op", "utility_image_ratio_check_op", "utility_image_seed_check_op", "utility_image_size_check_op", "utility_import_limit_check_op", "utility_int_range_check_op", "utility_json_indent_check_op", "utility_json_key_check_op", "utility_jsonl_line_check_op", "utility_keep_bytes_check_op", "utility_keep_count_check_op", "utility_memory_slot_check_op", "utility_merge_base_check_op", "utility_message_role_check_op", "utility_mime_image_check_op", "utility_min_length_check_op", "utility_model_card_field_check_op", "utility_model_card_section_check_op", "utility_model_family_check_op", "utility_model_name_check_op", "utility_momentum_check_op", "utility_name_length_check_op", "utility_nice_level_check_op", "utility_nonempty_str_check_op", "utility_note_text_check_op", "utility_notify_quota_check_op", "utility_offload_check_op", "utility_offload_mode_check_op", "utility_offload_need_check_op", "utility_offload_plan_check_op", "utility_ollama_modelfile_check_op", "utility_ollama_name_check_op", "utility_oov_rate_check_op", "utility_openai_model_id_check_op", "utility_overfit_gap_check_op", "utility_overlap_check_op", "utility_page_index_check_op", "utility_path_ascii_check_op", "utility_path_join_check_op", "utility_path_safe_check_op", "utility_path_traversal_check_op", "utility_pii_warn_check_op", "utility_plateau_check_op", "utility_port_check_op", "utility_port_range_check_op", "utility_power_cap_check_op", "utility_power_limit_check_op", "utility_prefetch_check_op", "utility_profile_limit_check_op", "utility_profile_name_check_op", "utility_prompt_empty_check_op", "utility_prompt_len_check_op", "utility_prompt_set_size_check_op", "utility_prompt_template_check_op", "utility_prompt_tokens_fit_check_op", "utility_quant_bits_check_op", "utility_quant_name_check_op", "utility_quiet_hours_check_op", "utility_ram_free_check_op", "utility_ram_reserve_check_op", "utility_registry_check_op", "utility_relpath_check_op", "utility_repeat_penalty_check_op", "utility_resume_check_op", "utility_resume_compat_check_op", "utility_resume_download_check_op", "utility_resume_gap_check_op", "utility_resume_offset_check_op", "utility_resume_point_check_op", "utility_resume_step_check_op", "utility_retry_budget_check_op", "utility_retry_count_check_op", "utility_role_prompt_check_op", "utility_rounding_digits_check_op", "utility_run_note_check_op", "utility_safetensors_ext_check_op", "utility_sample_count_check_op", "utility_sample_min_check_op", "utility_sample_pick_check_op", "utility_sample_weight_check_op", "utility_save_due_check_op", "utility_schedule_slot_check_op", "utility_schema_column_count_check_op", "utility_script_run_confirm_check_op", "utility_search_query_check_op", "utility_seed_check_op", "utility_seed_range_check_op", "utility_semver_check_op", "utility_seq_len_check_op", "utility_series_check_op", "utility_server_host_check_op", "utility_session_title_check_op", "utility_setting_int_range_check_op", "utility_setting_name_check_op", "utility_settings_key_check_op", "utility_settings_value_range_check_op", "utility_sha256_format_check_op", "utility_shard_count_check_op", "utility_shard_index_check_op", "utility_shard_order_check_op", "utility_share_name_check_op", "utility_shortcut_key_check_op", "utility_shuffle_seed_check_op", "utility_sleep_window_check_op", "utility_sort_key_check_op", "utility_special_token_check_op", "utility_speech_rate_check_op", "utility_speed_mode_threads_check_op", "utility_split_balance_check_op", "utility_split_ratio_check_op", "utility_stop_seq_check_op", "utility_stop_word_check_op", "utility_stop_seq_count_check_op", "utility_system_prompt_len_check_op", "utility_strata_port_check_op", "utility_storage_cap_check_op", "utility_storage_free_check_op", "utility_style_guide_check_op", "utility_summary_ratio_check_op", "utility_swap_limit_check_op", "utility_swap_mb_check_op", "utility_tag_check_op", "utility_tag_list_check_op", "utility_temp_celsius_check_op", "utility_temp_limit_check_op", "utility_temperature_check_op", "utility_temperature_range_check_op", "utility_text_ext_check_op", "utility_text_fit_check_op", "utility_tab_order_check_op", "utility_temp_check_op", "utility_theme_check_op", "utility_thermal_limit_check_op", "utility_threads_check_op", "utility_threshold_check_op", "utility_throttle_ratio_check_op", "utility_timeout_check_op", "utility_timeout_range_check_op", "utility_toast_duration_check_op", "utility_tool_call_pick_check_op", "utility_tool_name_check_op", "utility_tooltip_len_check_op", "utility_tooltip_length_check_op", "utility_top_k_check_op", "utility_top_p_check_op", "utility_top_p_range_check_op", "utility_train_batch_size_check_op", "utility_train_budget_check_op", "utility_train_clip_norm_check_op", "utility_train_dropout_check_op", "utility_train_epoch_check_op", "utility_train_log_every_check_op", "utility_train_offload_check_op", "utility_train_precision_check_op", "utility_train_grad_accum_check_op", "utility_train_resume_state_check_op", "utility_url_path_check_op", "utility_unit_ratio_check_op", "utility_translate_length_check_op", "utility_train_weight_decay_check_op", "utility_train_warmup_steps_check_op", "utility_trial_budget_check_op", "utility_upload_limit_check_op")  # 第六十三陣〜第九十五陣の配信 op（W305〜W533・画像系 8 件・検査の配線 158 件。assist_ops52〜84 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_cpu_name_check_op", "utility_cpu_percent_check_op", "utility_cpu_share_check_op", "utility_cpu_threads_check_op", "utility_crlf_check_op", "utility_cron_field_check_op", "utility_csv_header_check_op", "utility_data_contract_version_check_op",)  # 第五十八陣の配信 op（W265〜W272。assist_ops47 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_cli_flag_check_op", "utility_cmd_check_op", "utility_concurrency_check_op", "utility_context_budget_check_op", "utility_context_len_check_op", "utility_contrast_ratio_check_op", "utility_cooldown_check_op", "utility_copy_ok_check_op",)  # 第五十七陣の配信 op（W257〜W264。assist_ops46 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_url_scheme_check_op", "utility_vocab_check_op", "utility_vram_fit_check_op", "utility_vram_reserve_check_op", "utility_warmup_ratio_check_op", "utility_warmup_steps_check_op", "utility_weight_decay_check_op", "utility_window_hour_check_op", "utility_window_open_check_op")  # 第九十六陣の配信 op（検査の配線 9 件。assist_ops85 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_window_range_check_op", "utility_window_wrap_check_op", "utility_yaml_key_check_op", "utility_zip_entry_check_op", "utility_zip_name_check_op", "utility_zoom_range_check_op")  # 第九十七陣の配信 op（検査の配線 6 件。assist_ops86 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_subtitle_timecode_order_check_op", "utility_translation_length_ratio_check_op", "utility_image_pixel_budget_check_op", "utility_audio_duration_limit_check_op", "utility_date_range_order_check_op", "utility_sentence_count_range_check_op", "utility_csv_header_unique_check_op", "utility_md_table_column_match_check_op")  # 第九十八陣の配信 op（検査の新規 8 件。assist_ops87 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_improve_check_op",)  # 第九十九陣の配信 op（既存検査 1 件。assist_ops88 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_garbage_schedule_op", "utility_bill_due_op",)  # 第百陣の配信 op（ごみの収集日・支払い期限。assist_ops89 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_moving_boxes_op", "utility_rental_due_op")  # 第百一陣の配信 op（既存の純粋関数 2 件。assist_ops90 が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_ruby_op", "utility_srt_out_op", "utility_bibtex_out_op")  # 文章の書式の既存の純粋関数（ふりがな・字幕 SRT・BibTeX）。assist_ops_writing が trainer.OPS に登録し、学習画面の補助機能から呼ぶ（保護者の同意は画面に出さないので含めない）
LEARN_OPS = LEARN_OPS + ("utility_img2txt_op",)  # 画像から説明文（img2txt の既存の関数を配線。学習済み model_dir と画素が必要）。assist_ops_image が登録する
LEARN_OPS = LEARN_OPS + ("utility_reminder_op", "utility_ics_export_op")  # 予定の知らせ（U2101）と ICS 書き出し（U2104）。assist_ops_reminder が trainer.OPS に登録する
LEARN_OPS = LEARN_OPS + ("utility_vram_record_op",)  # GPU の退避記録（summarize と plan）の配信 op。assist_ops_vram が trainer.OPS に登録する
LEARN_OPS = LEARN_OPS + ("utility_user_preset_op",)  #利用者の Preset の保存・読込・一覧（N310。assist_ops_preset が trainer.OPS に登録する）
LEARN_OPS = LEARN_OPS + ("utility_agent_config_op",)  # エージェント設定の要求（A101。assist_ops_agent が trainer.OPS に登録する）
CONTENT_TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8"}


# {"責務":{"check_bind":"待ち受け先とトークンの組み合わせを検査する"},
#  "処理":["ループバックなら通す","それ以外は allow_remote が true かを確かめる","トークンが 16 文字以上かを確かめる"],
#  "引数":{"host":"待ち受けるアドレス","allow_remote":"外部のアドレスを許すか","token":"認証トークン（無ければ None）"},
#  "戻り値":[],"エラー":{"ValueError":"外部バインドで allow_remote が無い、またはトークンが無い・16 文字未満"}}
def check_bind(host, allow_remote=False, token=None, token_store=None):
    if host == HOST:
        return
    if allow_remote is not True:
        raise ValueError("外部のアドレスで待ち受けるには allow_remote が必要です")
    if token is None and token_store:  # ハッシュ保存先だけの認証（U700）。有効な利用者が 1 人以上必要
        if any(r["status"] == user_tokens.ACTIVE for r in user_tokens.load(token_store).values()):
            return
        raise ValueError("外部のアドレスで待ち受けるには有効なトークンが必要です")
    if isinstance(token, dict):  # 利用者ごとの表（U543）。空でなければ、各トークンは tokens 側で 16 文字以上を確認済み
        if token and all(isinstance(t, str) and len(t) >= MIN_TOKEN for t in token.values()):
            return
        raise ValueError(f"外部のアドレスで待ち受けるには {MIN_TOKEN} 文字以上のトークンが必要です")
    if not isinstance(token, str) or len(token) < MIN_TOKEN:
        raise ValueError(f"外部のアドレスで待ち受けるには {MIN_TOKEN} 文字以上のトークンが必要です")


# {"責務":{"token_ok":"Authorization ヘッダの Bearer トークンを定数時間で照合する"},
#  "引数":{"header":"Authorization ヘッダの値（無ければ None）","token":"設定のトークン"},
#  "戻り値":{"ok":"一致すれば True"},"補足":["hmac.compare_digest を使う"]}
def token_ok(header, token):
    if not isinstance(header, str) or not header.startswith("Bearer "):
        return False
    return hmac.compare_digest(header[7:].encode("utf-8"), token.encode("utf-8"))


# {"責務":{"trial_limit_error":"学習画面の試し打ち（/ops/package_run）の要求が、長さ・文脈・種類の上限に収まるかを調べる（U562）"},
#  "処理":["kind は text だけ許す（画像の種類はファイルを書くため、この入口では使わせない）","text が空・非文字列・TRIAL_MAX_CHARS 超なら理由を返す","max_new_tokens が整数でない・1 未満・TRIAL_MAX_TOKENS 超なら理由を返す"],
#  "引数":{"req":"要求の辞書"},"戻り値":"日本語の理由の文字列。収まっていれば None","副作用":{},"エラー":{}}
def trial_limit_error(req):
    if req.get("kind", "text") != "text":
        return "試し打ちでは文章（text）だけ使えます"
    text = req.get("text")
    if not isinstance(text, str) or not text.strip():
        return "入力する文を書いてください"
    if len(text) > TRIAL_MAX_CHARS:
        return f"入力する文が長すぎます（{len(text)} 文字。{TRIAL_MAX_CHARS} 文字までです）"
    max_new = req.get("max_new_tokens", 16)
    if isinstance(max_new, bool) or not isinstance(max_new, int) or max_new < 1:
        return "続きの長さ（max_new_tokens）は 1 以上の整数にしてください"
    if max_new > TRIAL_MAX_TOKENS:
        return f"続きの長さが上限を超えています（{TRIAL_MAX_TOKENS} トークンまでです）"
    return None


# {"責務":{"audit_op_name":"POST の経路から、監査記録に書く操作名を作る（U544）"},
#  "処理":["/ops/ の許可済みの名前（stop を含む）はそのまま /ops/<名前>","許可外の /ops/ は /ops/? にまとめる","それ以外は先頭の 1 区間（/package など）だけにして、クエリ・長い文字列を落とす"],
#  "引数":{"path":"要求のパス"},"戻り値":{"op":"/ で始まる 64 文字以内の操作名"},"補足":["利用者の入力をそのまま記録へ入れないための絞り込み"]}
def audit_op_name(path):
    clean = path.split("?", 1)[0]
    if clean.startswith("/ops/"):
        name = clean[len("/ops/"):]
        return "/ops/" + name if name in ("stop", "idle_start", "idle_stop") or name in LEARN_OPS else "/ops/?"
    head = "/" + clean.lstrip("/").split("/", 1)[0]
    return head[:64] if head.replace("/", "").replace("_", "").replace("-", "").isalnum() else "/?"


# {"責務":{"scope_search":"監査検索の条件を、認証された利用者の role に合わせて絞る（U832）"},
#  "処理":["admin は条件をそのまま返す（全件）","user で user 条件が無い（None）なら、自分の名前を入れる","user で他の利用者の名前を指定したら PermissionError"],
#  "引数":{"req":"本文の条件の辞書","caller":"認証された利用者名","role":"admin か user"},
#  "戻り値":{"req":"絞った後の条件の辞書"},"副作用":"なし",
#  "エラー":{"PermissionError":"user が他の利用者の名前を指定した（403 にする）"},
#  "補足":["audit_log.search_records は変えず、呼び出し側でだけ絞る","role の無い既存のトークンは user として渡される"]}
def scope_search(req, caller, role):
    if role == user_tokens.ROLE_ADMIN:
        return req
    if req.get("user") is None:
        return {**req, "user": caller}
    if req["user"] != caller:
        raise PermissionError("他の利用者の記録は検索できません")
    return req


# {"責務":{"with_auth":"既存の要求処理に、トークンの検査と（あれば）監査の記録を足した派生クラスを返す"},
#  "処理":["token が文字列なら従来の 1 つの照合（利用者名は default）、辞書なら利用者ごとに照合する","不一致は 401 を返し、元の処理は呼ばない","audit があれば、実行前に 開始 を追記し、書けなければ 503 で実行しない","応答のヘッダを送る前（送らずに終わった時は実行後）に、応答の状態から 成功（400 未満）か 失敗 を追記する"],
#  "引数":{"base":"既存の要求処理クラス","token":"設定のトークン（文字列）または {名前: トークン} の辞書（None なら token_store だけで認証）","token_store":"user_tokens のハッシュ保存先のパス（無ければ None。U700）","audit":"audit_log.AuditLog（無ければ None で記録しない）","expiry":"{名前: 期限（YYYY-MM-DDTHH:MM:SSZ）}（無ければ無期限。U560）","quota_path":"利用者ごとの上限の設定ファイル（無ければ上限を使わない。U945）","queue_path":"社内 GPU の待ち行列の状態ファイル（無ければ待ち行列を使わない。U944）"},"戻り値":"認証付きの要求処理クラス",
#  "副作用":{"ファイル":"audit があれば監査記録へ追記する"},
#  "補足":["トークンが無い・違う時は 401 を返し、元の処理は呼ばない","最後の 成功・失敗 の追記が失敗しても、実行済みの操作は戻せないため標準エラーへ書くだけにする。開始の記録が先に残る","stream の操作は応答の先頭で 200 を送るため、始めた後の失敗は 成功 と記録される","期限を過ぎたトークンは 401 を返し、audit があれば 結果 期限切れ を 1 行だけ残す（U560）","POST /audit/search は認証後に監査記録を検索して返す（audit が無ければ 404。この読み出し自体は記録しない。U559）"]}
def with_auth(base, token, audit=None, expiry=None, token_store=None, quota_path=None, queue_path=None):
    table = token if isinstance(token, dict) else ({tokens.DEFAULT_NAME: token} if token is not None else {})

    class AuthHandler(base):
        # 利用者の表。SIGHUP の読み直しでは、完成した新しい表をクラスの属性へ一度に入れ替える（U569）
        token_table = table

        # {"責務":{"_quota_denied":"学習の開始の前に利用者の上限を調べ、超えていれば 拒否 の行を監査に残して 429 を返す（U945）"},
        #  "処理":["上限の設定を読む（読めなければ安全側で拒否する）","admin と上限の無い利用者は通す","今日の受理回数と成果物の合計を求め、user_quota.check_quota で判定する","拒否の時は /quota/train の 失敗 を 1 行追記してから 429 の JSON を返す"],
        #  "引数":{"user":"認証された利用者名"},"戻り値":{"denied":"拒否して応答を返した時 True"},
        #  "副作用":{"ファイル":"拒否の時、監査に 1 行追記する","通信":"拒否の時 429（設定が読めない時も 503）を返す"},
        #  "エラー":"監査が書けなくても拒否は変えない（標準エラーへ出す）",
        #  "補足":["既存の成果物は消さない","要求の 開始 と 失敗 は呼び出し側の do_POST が既に扱う"]}
        def _quota_denied(self, user):
            try:
                quotas = user_quota.load_quota(quota_path)
            except ValueError:
                self._auth_json(503, {"error": "上限の設定を読めないため、学習を始めません。管理者に連絡してください。"})
                return True
            if self._auth_role == user_tokens.ROLE_ADMIN or user not in quotas:
                return False
            rec = quotas[user]
            starts = user_quota.accepted_starts_today(audit.path, user)
            size = user_quota.artifact_bytes(rec)
            allowed, reason = user_quota.check_quota(user, self._auth_role, starts, size, quotas)
            if allowed:
                return False
            try:
                audit.append(user, user_quota.REJECT_OP, "失敗")  # 拒否の事実だけを残す（token・本文は書かない）
            except audit_log.AuditError as exc:
                print(f"監査記録の追記に失敗しました: {exc}", file=sys.stderr)
            self._auth_json(429, {"error": reason})
            return True

        # {"責務":{"_queue_enter":"学習の開始を社内 GPU の待ち行列に通す（U944）。取れなければ順番待ちの位置を 429 で返す"},
        #  "処理":["gpu_queue.try_acquire で占有を試みる","取れたら True（学習の終了で release する）","取れなければ 順番待ちの行を監査に残し（回数に数えない）、位置と占有者の名前を 429 で返す","状態が読めない時は安全側で 503 を返す"],
        #  "引数":{"user":"認証された利用者名"},"戻り値":{"entered":"占有して進めるなら True"},
        #  "副作用":{"ファイル":"待ち行列の状態ファイルを書くことがある。順番待ちの時は監査に 1 行追記する","通信":"取れない時は 429、読めない時は 503 を返す"},
        #  "エラー":"監査が書けなくても順番は変えない（標準エラーへ出す）。応答には token を含めない"}
        def _queue_enter(self, user):
            try:
                got = gpu_queue.try_acquire(queue_path, user)
            except gpu_queue.GpuQueueError:
                self._auth_json(503, {"error": "順番待ちの状態を読めないため、学習を始めません。管理者に連絡してください。"})
                return False
            if got["acquired"]:
                return True
            try:
                audit.append(user, gpu_queue.WAIT_OP, "失敗")  # 順番待ちの事実だけを残す（1 日の回数には数えない）
            except audit_log.AuditError as exc:
                print(f"監査記録の追記に失敗しました: {exc}", file=sys.stderr)
            self._auth_json(429, {"error": f"順番待ち（位置 {got['position']}）です。占有中の学習が終わってから、もう一度送ってください。",
                                  "position": got["position"], "holder": got["holder"]})
            return False

        store_path = token_store  # ハッシュ保存先（U700）。None なら使わない。要求ごとに読むので失効は直ちに効く
        token_expiry = dict(expiry or {})  # 名前ごとの期限。読み直しでは表と同時に入れ替える（U560）

        # {"責務":{"_auth_json":"認証・検索の JSON 応答を送って接続を閉じる"},"引数":{"code":"HTTP の状態","doc":"応答の辞書","www":"True なら WWW-Authenticate を付ける"},"戻り値":"なし","エラー":"なし"}
        def _auth_json(self, code, doc, www=False):
            body = json.dumps(doc, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            if www:
                self.send_header("WWW-Authenticate", "Bearer")
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(body)
            self.close_connection = True

        # {"責務":{"_audit_search":"POST /audit/search の本文の条件で監査記録を検索して返す（U559）"},
        #  "処理":["本文を JSON の辞書として読む（1 MiB まで）","許可した条件の名前だけを AuditLog.search へ渡す","不正な条件・本文は 400、読めない時は 500"],
        #  "引数":{},"戻り値":"なし","副作用":{"通信":"検索結果を返す"},"エラー":"400・500 の JSON"}
        def _audit_search(self):
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 <= length <= 1 << 20:
                    raise ValueError("長さ")
                req = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
                if not isinstance(req, dict) or not set(req) <= {"user", "op", "result", "since", "until", "limit"}:
                    raise ValueError("辞書")
            except (ValueError, UnicodeDecodeError):
                return self._auth_json(400, {"error": "本文は user・op・result・since・until・limit だけの JSON の辞書にしてください"})
            try:
                req = scope_search(req, self._auth_user, self._auth_role)  # user は自分の記録だけ（U832）
            except PermissionError as exc:
                return self._auth_json(403, {"error": str(exc)})
            try:
                records = audit.search(**req)
            except audit_log.AuditError as exc:
                return self._auth_json(400 if "読めません" not in str(exc) else 500, {"error": str(exc)})
            self._auth_json(200, {"records": records})

        # {"責務":{"_audit_unavailable":"監査を書けない時の 503 を返す"},"引数":{},"戻り値":"なし","エラー":"なし"}
        def _audit_unavailable(self):
            body = json.dumps({"error": "監査記録を書けないため実行しません"}, ensure_ascii=False).encode("utf-8")
            self.send_response(503)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(body)
            self.close_connection = True

        # {"責務":{"send_response":"監査のために応答の状態を覚えて、元の send_response を呼ぶ"},"引数":{"code":"HTTP の状態","message":"理由句"},"戻り値":"なし","エラー":"なし"}
        def send_response(self, code, message=None):
            self._audit_status = code
            return super().send_response(code, message)

        # {"責務":{"_audit_finish":"保留中の 成功/失敗 の行を 1 回だけ追記する"},"処理":["保留でなければ何もしない","応答の状態が 400 未満なら 成功、それ以外は 失敗"],"引数":{},"戻り値":"なし","副作用":{"ファイル":"監査記録へ追記する"},"エラー":"追記に失敗しても例外にせず標準エラーへ出す","補足":"応答の先頭（end_headers）より前に呼ぶので、応答を受けた時点で行が存在する"}
        def _audit_finish(self):
            pending = getattr(self, "_audit_pending", None)
            if pending is None:
                return
            self._audit_pending = None
            ok = 0 < getattr(self, "_audit_status", 0) < 400
            try:
                audit.append(pending[0], pending[1], "成功" if ok else "失敗")
            except audit_log.AuditError as exc:
                print(f"監査記録の追記に失敗しました: {exc}", file=sys.stderr)

        # {"責務":{"end_headers":"応答のヘッダを送る直前に、監査の 成功/失敗 の行を書く"},"引数":{},"戻り値":"なし","エラー":"なし","補足":"stream は先頭で 200 を返すので、始めた後の失敗も 成功 と記録される（設計どおり）"}
        def end_headers(self):
            self._audit_finish()
            return super().end_headers()

        # {"責務":{"_authenticate":"Authorization を照合し、利用者名を返す。無い・違う・期限切れは 401 を送って None を返す"},"引数":{},"戻り値":"利用者名（失敗時は None）","副作用":{"通信":"失敗時に 401 を書く","ファイル":"期限切れは audit があれば記録する"}}
        def _authenticate(self):
            user = tokens.identify(self.headers.get("Authorization"), self.token_table)
            role = user_tokens.ROLE_USER  # 表のトークン（OLL_SERVE_TOKENS）は role を持たず user とみなす（U832）
            if user is None and self.store_path:  # 従来の表に無ければ、有効なトークンのハッシュとの一致を見る（U700）
                found = user_tokens.identify_user(self.headers.get("Authorization"), self.store_path)
                if found is not None:
                    user, role = found
            self._auth_user, self._auth_role = user, role  # 監査検索の絞り込みに使う（U832）
            if user is not None and tokens.is_expired(user, self.token_expiry):
                if audit is not None:  # 期限切れは利用者が分かるので記録する。書けなくても 401 は変わらない
                    try:
                        audit.append(user, audit_op_name(self.path), "期限切れ")
                    except audit_log.AuditError as exc:
                        print(f"監査記録の追記に失敗しました: {exc}", file=sys.stderr)
                user = None
            if user is None:
                body = json.dumps({"error": "認証が必要です"}, ensure_ascii=False).encode("utf-8")
                self.send_response(401)
                self.send_header("WWW-Authenticate", "Bearer")
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Connection", "close")
                self.end_headers()
                self.wfile.write(body)
                self.close_connection = True
                return None
            return user

        # {"責務":{"do_GET":"/v1/ の GET（OpenAI 互換の一覧。U715）だけ認証を要求し、他の GET は従来どおり元へ渡す"},"引数":{},"戻り値":"なし","エラー":"認証の失敗は 401"}
        def do_GET(self):
            if self.path.split("?", 1)[0].startswith("/v1/") and self._authenticate() is None:
                return
            return super().do_GET()

        # {"責務":{"do_POST":"認証を確かめ、監査を記録してから、学習の開始の上限を調べ（U945）、元の do_POST へ渡す"},"引数":{},"戻り値":"なし","エラー":"認証の失敗は 401、監査を書けない時は 503、上限で拒否した時は 429"}
        def do_POST(self):
            user = self._authenticate()
            if user is None:
                return
            if audit is None:
                return super().do_POST()
            if self.path.split("?", 1)[0] == "/audit/search":
                return self._audit_search()
            op = audit_op_name(self.path)
            try:
                audit.append(user, op, "開始")
            except audit_log.AuditError:
                return self._audit_unavailable()
            self._audit_status = 0
            self._audit_pending = (user, op)
            if quota_path and op == user_quota.START_OP and self._quota_denied(user):  # 学習の開始の上限（U945）。拒否なら元の処理へ渡さない
                return self._audit_finish()
            queued = bool(queue_path) and op == user_quota.START_OP  # 社内 GPU の順番待ち（U944）。学習の開始だけを通す
            if queued and not self._queue_enter(user):
                return self._audit_finish()
            try:
                return super().do_POST()
            finally:
                if queued:
                    gpu_queue.release(queue_path, user)  # 学習の終了で占有を解放する（占有者本人の時だけ）
                self._audit_finish()  # 応答のヘッダを送らずに終わった時の取りこぼしを防ぐ

    return AuthHandler


# {"責務":{"gui_file":"GET のパスを、gui/chat の中の実在するファイルの実パスに解く"},
#  "処理":["/ は index.html にする","/agent・/agent/static/ は gui/agent、/learn・/learn/static/ は gui/learn の直下に切り替える（U730）","/static/ の後ろだけを取り、クエリを除く","区切り・.. ・NUL・隠しファイルを含む名前を拒否する","実パスが gui/chat の直下にあるかを確かめる"],
#  "引数":{"path":"要求のパス","gui_dir":"画面のフォルダ"},"戻り値":{"path":"ファイルの実パス（配信できなければ None）"},
#  "補足":["配信するのは gui/chat 直下の通常ファイルだけ（サブフォルダ・シンボリックリンクの脱出は不可）"]}
def gui_file(path, gui_dir=GUI_DIR, learn_dir=LEARN_DIR, agent_dir=AGENT_DIR):
    path = path.split("?", 1)[0].split("#", 1)[0]
    if path in ("/agent", "/agent/"):  # エージェント画面（U730）。/agent/static/<file> は gui/agent の直下だけ
        path, gui_dir = "/", agent_dir
    elif path.startswith("/agent/static/"):
        path, gui_dir = path[len("/agent"):], agent_dir
    elif path in ("/learn", "/learn/"):  # 学習画面（U397）。/learn/static/<file> は gui/learn の直下だけ
        path, gui_dir = "/", learn_dir
    elif path.startswith("/learn/static/"):
        path, gui_dir = path[len("/learn"):], learn_dir
    if path == "/":
        name = "index.html"
    elif path.startswith("/static/"):
        name = path[len("/static/"):]
    else:
        return None
    if not name or "/" in name or "\\" in name or "\0" in name or name.startswith("."):
        return None
    full = os.path.realpath(os.path.join(gui_dir, name))
    if os.path.dirname(full) != os.path.realpath(gui_dir) or not os.path.isfile(full):
        return None
    return full


# {"責務":{"with_gui":"既存の要求処理に、画面の配信（GET / と GET /static/<file>）を足した派生クラスを返す"},
#  "引数":{"base":"既存の要求処理クラス","gui_dir":"画面のフォルダ"},"戻り値":"画面付きの要求処理クラス",
#  "補足":["認証は要らない（画面は静的なファイルだけ）。POST は元の処理と認証のまま","見つからない・脱出するパスは 404"]}
def with_gui(base, gui_dir=GUI_DIR):
    class GuiHandler(base):
        # {"責務":{"do_GET":"画面のファイルを返す。対象外は 404"},"引数":{},"戻り値":"なし","エラー":"404"}
        def do_GET(self):
            full = gui_file(self.path, gui_dir)
            if full is None:
                body = json.dumps({"error": "見つかりません"}, ensure_ascii=False).encode("utf-8")
                ctype, status = "application/json; charset=utf-8", 404
            else:
                with open(full, "rb") as f:
                    body = f.read()
                ext = os.path.splitext(full)[1]
                ctype = CONTENT_TYPES.get(ext) or mimetypes.guess_type(full)[0] or "application/octet-stream"
                status = 200
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

    return GuiHandler


# {"責務":{"resources_doc":"GET /resources の本文（RAM・VRAM の空きと、小さいモデルの候補）を作る"},
#  "処理":["hardware.detect を呼ぶ（失敗しても落とさない）","RAM が取れない時は null、VRAM は 0（GPU なし）または取れない時を null にする","hardware.alternatives の id に、presets の用途の説明を添えて候補にする"],
#  "引数":{},"戻り値":{"doc":"ram_free_bytes・vram_free_bytes・cores・alternatives と、アイドル監視の状態 idle_monitor（U515。止まっていれば running が偽）を持つ辞書"},
#  "補足":["VRAM が 0 は GPU が無い扱いのため null で返す"]}
def resources_doc():
    try:
        hw = hardware.detect()
    except Exception:  # 資源が読めない時は、すべて不明として返す
        hw = {}
    ram = hw.get("ram_bytes")
    vram = hw.get("vram_bytes")
    ram = ram if isinstance(ram, int) and ram > 0 else None
    vram = vram if isinstance(vram, int) and vram > 0 else None
    try:
        import presets
        purposes = {p["id"]: p["purpose"] for p in presets.PRESETS}
        ids = hardware.alternatives({}, {"ram_bytes": ram, "vram_bytes": vram or 0})
        alts = [{"id": i, "purpose": purposes.get(i, "")} for i in ids]
    except Exception:
        alts = []
    try:
        import idle_daemon
        monitor = idle_daemon.status()
    except Exception:  # 監視の状態が読めなくても、既存のキーは返す
        monitor = None
    return {"ram_free_bytes": ram, "vram_free_bytes": vram, "cores": hw.get("cores"), "alternatives": alts, "idle_monitor": monitor}


# {"責務":{"parse_event_line":"標準出力の一行が EVENT 行なら、JSON の辞書として読む（U478）"},
#  "引数":{"line":"標準出力の一行"},"戻り値":{"event":"EVENT: の後ろの JSON。EVENT 行でない・JSON として読めない時は None"}}
def parse_event_line(line):
    if not line.startswith("EVENT: "):
        return None
    try:
        return json.loads(line[7:])
    except ValueError:
        return None


# {"責務":{"LineSink":"書かれた文字列を行に分け、一行そろうたびに callback へ渡す標準出力の代わり（U478）"},
#  "フィールド":{"_cb":"一行ごとに呼ぶ関数","_buf":"改行までの未完の文字列"},"補足":["flush は呼ばない限り未完の行を渡さない。close の呼出しでは何もしない"]}
class LineSink:
    # {"責務":{"__init__":"callback を覚える"},"引数":{"callback":"一行（改行なし）を受ける関数"},"戻り値":"なし"}
    def __init__(self, callback):
        self._cb = callback
        self._buf = ""

    # {"責務":{"write":"文字列を溜め、完成した行を callback へ渡す"},"引数":{"text":"書かれた文字列"},"戻り値":{"n":"文字数"}}
    def write(self, text):
        self._buf += text
        while "\n" in self._buf:
            line, self._buf = self._buf.split("\n", 1)
            self._cb(line)
        return len(text)

    # {"責務":{"flush":"未完の行が残っていれば callback へ渡す"},"引数":{},"戻り値":"なし"}
    def flush(self):
        if self._buf:
            line, self._buf = self._buf, ""
            self._cb(line)


# {"責務":{"dir_size_bytes":"フォルダ以下のファイルの大きさの合計（バイト）を返す（U483。成果物の大きさの表示用）"},
#  "処理":["os.walk で下りる（リンク先へは下りない）","読めないファイルは数えない"],
#  "引数":{"path":"フォルダ"},"戻り値":{"size":"合計バイト。フォルダでなければ 0"},"副作用":{}}
def dir_size_bytes(path):
    total = 0
    if not isinstance(path, str) or not os.path.isdir(path):
        return 0
    for root, _dirs, files in os.walk(path):
        for name in files:
            try:
                total += os.path.getsize(os.path.join(root, name))
            except OSError:
                pass  # 消えた・読めないファイルは数えない
    return total


# {"責務":{"with_ops":"POST /ops/<名前> で、許可した既存の op（trainer.OPS の train・evaluate・package_describe）を呼ぶ入口を足した派生クラスを返す（U397）"},
#  "処理":["/ops/ で始まらない POST は元の処理へ渡す","許可リストに無い名前は 404、本文が JSON の辞書でなければ 400","trainer.OPS の関数を呼び、標準出力の EVENT 行を events に集めて result と一緒に返す（stream: true の時は EVENT 行を NDJSON で逐次流し、最後に done の行。U478）"],
#  "引数":{"base":"既存の要求処理クラス"},"戻り値":"op の入口付きの要求処理クラス",
#  "補足":["認証は with_auth が外側で行う（トークンを設定した配信では Bearer が要る）。値の検査は op 自身（trainer.settings）が行う","入力の誤りは 400、それ以外の失敗は 500 と理由を返す"]}
def with_ops(base):
    class OpsHandler(base):
        # {"責務":{"_ops_json":"JSON の応答を返す"},"引数":{"status":"HTTP の状態","doc":"JSON にできる辞書"},"戻り値":"なし","エラー":"なし"}
        def _ops_json(self, status, doc):
            body = json.dumps(doc, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        # {"責務":{"_ops_stop":"POST /ops/stop（U482）。実行中の学習へ停止を要求する"},
        #  "処理":["本文の out_dir を読む（文字列でなければ 400）","trainer.request_stop を呼び、実行中の学習にだけ印を立てる"],
        #  "引数":{},"戻り値":"なし","エラー":"400 の JSON",
        #  "補足":["実行中でない out_dir への要求は accepted: false を返すだけで、次の学習には持ち越さない"]}
        def _ops_stop(self):
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 <= length <= 1 << 20:
                    raise ValueError("長さ")
                req = json.loads(self.rfile.read(length).decode("utf-8"))
                if not isinstance(req, dict) or not isinstance(req.get("out_dir"), str) or not req["out_dir"]:
                    raise ValueError("out_dir")
            except (ValueError, UnicodeDecodeError):
                return self._ops_json(400, {"error": "本文は out_dir を持つ JSON の辞書にしてください"})
            import trainer
            self._ops_json(200, {"accepted": trainer.request_stop(req["out_dir"])})

        # {"責務":{"_ops_idle":"POST /ops/idle_start・/ops/idle_stop（U541）。待機中だけ学習する常駐監視を始める・止める"},
        #  "処理":["本文（省略可）の interval_seconds・idle_threshold_seconds・idle_cpu_threshold_percent・os_readers だけを検査して使う","idle_start は enabled と os_readers を真にした要求で常駐を作り直して始める（pause_file は使わない）","idle_stop は常駐を止める","応答は idle_daemon.status() の状態"],
        #  "引数":{"name":"idle_start か idle_stop"},"戻り値":"なし（状態の JSON を返す）","エラー":"本文や値の誤りは 400",
        #  "副作用":{"スレッド":"idle_start で常駐の daemon スレッドを 1 本作る。idle_stop で止める"},
        #  "補足":["既定は停止のまま。画面の開始操作だけが動かす。値は保存しない"]}
        def _ops_idle(self, name):
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 <= length <= 1 << 20:
                    raise ValueError("長さ")
                raw = self.rfile.read(length).decode("utf-8")
                req = json.loads(raw) if raw.strip() else {}
                if not isinstance(req, dict):
                    raise ValueError("辞書")
            except (ValueError, UnicodeDecodeError):
                return self._ops_json(400, {"error": "本文は JSON の辞書にしてください"})
            if name == "idle_stop":
                return self._ops_json(200, idle_daemon.stop_default())
            try:
                state = idle_daemon.start_from_request(req)  # CLI の idle_start と同じ処理（U603）
            except ValueError as exc:
                return self._ops_json(400, {"error": str(exc)})
            self._ops_json(200, state)

        # {"責務":{"do_POST":"/ops/<名前> を処理し、他の POST は元の do_POST へ渡す"},"引数":{},"戻り値":"なし","エラー":"400・404・500 の JSON"}
        def do_POST(self):
            if not self.path.startswith("/ops/"):
                with SERIAL_LOCK:  # 従来どおり一件ずつ処理する
                    return super().do_POST()
            name = self.path[len("/ops/"):]
            if name == "stop":
                return self._ops_stop()
            if name in ("idle_start", "idle_stop"):
                return self._ops_idle(name)
            if name not in LEARN_OPS:
                return self._ops_json(404, {"error": "許可されていない op です"})
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 <= length <= 1 << 20:
                    raise ValueError("長さ")
                req = json.loads(self.rfile.read(length).decode("utf-8"))
                if not isinstance(req, dict):
                    raise ValueError("辞書")
            except (ValueError, UnicodeDecodeError):
                return self._ops_json(400, {"error": "本文は JSON の辞書にしてください"})
            if name == "package_run":  # 試し打ちの上限（U562）。op へ渡す前に日本語で拒否する
                limit_msg = trial_limit_error(req)
                if limit_msg is not None:
                    return self._ops_json(400, {"error": limit_msg})
            stream = req.pop("stream", False)  # 進捗の段階応答を求める印（op には渡さない）
            if not isinstance(stream, bool):
                return self._ops_json(400, {"error": "stream は true か false にしてください"})
            import contextlib
            import io
            import trainer  # 重い読込みは最初の呼び出しまで遅らせる
            import auto_tune
            trainer.OPS.setdefault("auto_tune", auto_tune.auto_tune_op)  # 自動調整の op（U570）。trainer を変えずに登録する
            import learn_files
            trainer.OPS.setdefault("artifact_list", learn_files.artifact_list_op)  # 成果物フォルダの一覧・削除の op（U553）。trainer を変えずに登録する
            trainer.OPS.setdefault("artifact_delete", learn_files.artifact_delete_op)
            import resume_state_op
            trainer.OPS.setdefault("resume_state_check", resume_state_op.resume_state_check_op)  # 再開状態の検査の op（G14）。trainer を変えずに登録する
            import profile_store, artifact_delete, artifact_bundle
            trainer.OPS.setdefault("profile_save", profile_store.profile_save_op)  # 設定の保存・読込の op（U1203）。profile.json のみ
            trainer.OPS.setdefault("profile_load", profile_store.profile_load_op)
            trainer.OPS.setdefault("artifact_delete_file", artifact_delete.artifact_delete_file_op)  # 成果物の中のファイル一つの削除（U1204・確認つき・監査記録）
            trainer.OPS.setdefault("bundle_export", artifact_bundle.bundle_export_op)  # 持ち運びの書き出し・取り込み（U1204）
            trainer.OPS.setdefault("bundle_import", artifact_bundle.bundle_import_op)
            trainer.OPS.setdefault("train_all", cli_pipeline.train_all_op)  # 学習・パッケージ化・配信を一度に実行する op（W25）
            import env_setup
            trainer.OPS.setdefault("env_setup", env_setup.env_setup_op)  # 環境導入の op（U561）。計画は dry-run、実行は confirm つき
            import utility_ops
            for util_name, util_func in utility_ops.OPS.items():  # 補助機能の九つの op（U1911）。学習の状態には触れない
                trainer.OPS.setdefault(util_name, util_func)
            import assist_ops
            for assist_name, assist_func in assist_ops.OPS.items():  # 補助機能の三つの op（U2804）。学習の状態には触れない
                trainer.OPS.setdefault(assist_name, assist_func)
            import assist_ops2
            for assist2_name, assist2_func in assist_ops2.OPS.items():  # 補助機能の第八陣の op（U3301・U3304・U3305）。学習の状態には触れない
                trainer.OPS.setdefault(assist2_name, assist2_func)
            import assist_ops3
            for assist3_name, assist3_func in assist_ops3.OPS.items():  # 補助機能の第十一陣の op（U3601〜U3609）。学習の状態には触れない
                trainer.OPS.setdefault(assist3_name, assist3_func)
            import assist_ops4
            for assist4_name, assist4_func in assist_ops4.OPS.items():  # 補助機能の第十二陣の op（U3610〜U3617）。学習の状態には触れない
                trainer.OPS.setdefault(assist4_name, assist4_func)
            import assist_ops6
            for assist6_name, assist6_func in assist_ops6.OPS.items():  # 学習データの作成の四つの op（U4001・U4002）。学習の状態には触れない
                trainer.OPS.setdefault(assist6_name, assist6_func)
            import checkpoint_status  # チェックポイントの件数・容量・上限の op（Z116）
            trainer.OPS.setdefault("checkpoint_status", checkpoint_status.checkpoint_status_op)
            import checkpoint_retention_op  # 保持の結果の op（学習画面の保持の結果の欄から呼ぶ。読むだけ）
            trainer.OPS.setdefault("checkpoint_retention_op", checkpoint_retention_op.checkpoint_retention_op)
            import assist_ops7
            for assist7_name, assist7_func in assist_ops7.OPS.items():  # 書式のひな形と記録の表の三つの op（U4111・U4112）。学習の状態には触れない
                trainer.OPS.setdefault(assist7_name, assist7_func)
            import assist_ops8
            for assist8_name, assist8_func in assist_ops8.OPS.items():  # 用語集の検査と校正の差分の二つの op（W05）。学習の状態には触れない
                trainer.OPS.setdefault(assist8_name, assist8_func)
            import assist_ops9
            for assist9_name, assist9_func in assist_ops9.OPS.items():  # 補足説明の挿入位置の op（W10）。学習の状態には触れない
                trainer.OPS.setdefault(assist9_name, assist9_func)
            import assist_ops10
            for assist10_name, assist10_func in assist_ops10.OPS.items():  # 第十九陣の配信 op（W20〜W27）。学習の状態には触れない
                trainer.OPS.setdefault(assist10_name, assist10_func)
            import assist_ops11
            for assist11_name, assist11_func in assist_ops11.OPS.items():  # 第二十二陣の配信 op（W28〜W35）。学習の状態には触れない
                trainer.OPS.setdefault(assist11_name, assist11_func)
            import assist_ops12
            for assist12_name, assist12_func in assist_ops12.OPS.items():  # 第二十三陣の配信 op（W37〜W44）。学習の状態には触れない
                trainer.OPS.setdefault(assist12_name, assist12_func)
            import assist_ops13
            for assist13_name, assist13_func in assist_ops13.OPS.items():  # 第二十四陣の配信 op（W45〜W52）。学習の状態には触れない
                trainer.OPS.setdefault(assist13_name, assist13_func)
            import assist_ops14
            for assist14_name, assist14_func in assist_ops14.OPS.items():  # 第二十五陣の配信 op（W53〜W56）。学習の状態には触れない
                trainer.OPS.setdefault(assist14_name, assist14_func)
            import assist_ops15
            for assist15_name, assist15_func in assist_ops15.OPS.items():  # 第二十六陣の配信 op（W57〜W64）。学習の状態には触れない
                trainer.OPS.setdefault(assist15_name, assist15_func)
            import assist_ops16
            for assist16_name, assist16_func in assist_ops16.OPS.items():  # 第二十七陣の配信 op（W65〜W72）。学習の状態には触れない
                trainer.OPS.setdefault(assist16_name, assist16_func)
            import assist_ops17
            for assist17_name, assist17_func in assist_ops17.OPS.items():  # 第二十八陣の配信 op（W73〜W80）。学習の状態には触れない
                trainer.OPS.setdefault(assist17_name, assist17_func)
            import assist_ops18
            for assist18_name, assist18_func in assist_ops18.OPS.items():  # 第二十九陣の配信 op（W95〜W97）。学習の状態には触れない
                trainer.OPS.setdefault(assist18_name, assist18_func)
            import assist_ops19
            for assist19_name, assist19_func in assist_ops19.OPS.items():  # 第三十陣の配信 op（W98〜W100）。学習の状態には触れない
                trainer.OPS.setdefault(assist19_name, assist19_func)
            import assist_ops20
            for assist20_name, assist20_func in assist_ops20.OPS.items():  # 第三十一陣の配信 op（W101〜W102）。学習の状態には触れない
                trainer.OPS.setdefault(assist20_name, assist20_func)
            import assist_ops21
            for assist21_name, assist21_func in assist_ops21.OPS.items():  # 第三十二陣の配信 op（W81〜W82）。学習の状態には触れない
                trainer.OPS.setdefault(assist21_name, assist21_func)
            import assist_ops22
            for assist22_name, assist22_func in assist_ops22.OPS.items():  # 第三十三陣の配信 op（W83〜W84）。学習の状態には触れない
                trainer.OPS.setdefault(assist22_name, assist22_func)
            import assist_ops23
            for assist23_name, assist23_func in assist_ops23.OPS.items():  # 第三十四陣の配信 op（W85〜W86）。学習の状態には触れない
                trainer.OPS.setdefault(assist23_name, assist23_func)
            import assist_ops24
            for assist24_name, assist24_func in assist_ops24.OPS.items():  # 第三十五陣の配信 op（W87）。学習の状態には触れない
                trainer.OPS.setdefault(assist24_name, assist24_func)
            import assist_ops25
            for assist25_name, assist25_func in assist_ops25.OPS.items():  # 第三十六陣の配信 op（W88）。学習の状態には触れない
                trainer.OPS.setdefault(assist25_name, assist25_func)
            import assist_ops26
            for assist26_name, assist26_func in assist_ops26.OPS.items():  # 第三十七陣の配信 op（W89〜W94）。学習の状態には触れない
                trainer.OPS.setdefault(assist26_name, assist26_func)
            import assist_ops27
            for assist27_name, assist27_func in assist_ops27.OPS.items():  # 第三十八陣の配信 op（W105〜W112）。学習の状態には触れない
                trainer.OPS.setdefault(assist27_name, assist27_func)
            import assist_ops28
            for assist28_name, assist28_func in assist_ops28.OPS.items():  # 第三十九陣の配信 op（W113〜W120）。学習の状態には触れない
                trainer.OPS.setdefault(assist28_name, assist28_func)
            import assist_ops29
            for assist29_name, assist29_func in assist_ops29.OPS.items():  # 第四十陣の配信 op（W121〜W128）。学習の状態には触れない
                trainer.OPS.setdefault(assist29_name, assist29_func)
            import assist_ops30
            for assist30_name, assist30_func in assist_ops30.OPS.items():  # 第四十一陣の配信 op（W129〜W136）。学習の状態には触れない
                trainer.OPS.setdefault(assist30_name, assist30_func)
            import assist_ops31
            for assist31_name, assist31_func in assist_ops31.OPS.items():  # 第四十二陣の配信 op（W137〜W144）。学習の状態には触れない
                trainer.OPS.setdefault(assist31_name, assist31_func)
            import assist_ops32
            for assist32_name, assist32_func in assist_ops32.OPS.items():  # 第四十三陣の配信 op（W145〜W152）。学習の状態には触れない
                trainer.OPS.setdefault(assist32_name, assist32_func)
            import assist_ops33
            for assist33_name, assist33_func in assist_ops33.OPS.items():  # 第四十四陣の配信 op（W153〜W160）。学習の状態には触れない
                trainer.OPS.setdefault(assist33_name, assist33_func)
            import assist_ops34
            for assist34_name, assist34_func in assist_ops34.OPS.items():  # 第四十五陣の配信 op（W161〜W168）。学習の状態には触れない
                trainer.OPS.setdefault(assist34_name, assist34_func)
            import assist_ops35
            for assist35_name, assist35_func in assist_ops35.OPS.items():  # 第四十六陣の配信 op（W169〜W176）。学習の状態には触れない
                trainer.OPS.setdefault(assist35_name, assist35_func)
            import assist_ops36
            for assist36_name, assist36_func in assist_ops36.OPS.items():  # 第四十七陣の配信 op（W177〜W184）。学習の状態には触れない
                trainer.OPS.setdefault(assist36_name, assist36_func)
            import assist_ops37
            for assist37_name, assist37_func in assist_ops37.OPS.items():  # 第四十八陣の配信 op（W185〜W192）。学習の状態には触れない
                trainer.OPS.setdefault(assist37_name, assist37_func)
            import assist_ops38
            for assist38_name, assist38_func in assist_ops38.OPS.items():  # 第四十九陣の配信 op（W193〜W200）。学習の状態には触れない
                trainer.OPS.setdefault(assist38_name, assist38_func)
            import assist_ops39
            for assist39_name, assist39_func in assist_ops39.OPS.items():  # 第五十陣の配信 op（W201〜W208）。学習の状態には触れない
                trainer.OPS.setdefault(assist39_name, assist39_func)
            import assist_ops40
            for assist40_name, assist40_func in assist_ops40.OPS.items():  # 第五十一陣の配信 op（W209〜W216）。学習の状態には触れない
                trainer.OPS.setdefault(assist40_name, assist40_func)
            import assist_ops41
            for assist41_name, assist41_func in assist_ops41.OPS.items():  # 第五十二陣の配信 op（W217〜W224）。学習の状態には触れない
                trainer.OPS.setdefault(assist41_name, assist41_func)
            import assist_ops42
            for assist42_name, assist42_func in assist_ops42.OPS.items():  # 第五十三陣の配信 op（W225〜W232）。学習の状態には触れない
                trainer.OPS.setdefault(assist42_name, assist42_func)
            import assist_ops43
            for assist43_name, assist43_func in assist_ops43.OPS.items():  # 第五十四陣の配信 op（W233〜W240）
                trainer.OPS.setdefault(assist43_name, assist43_func)
            import assist_ops44
            for assist44_name, assist44_func in assist_ops44.OPS.items():  # 第五十五陣の配信 op（W241〜W248）
                trainer.OPS.setdefault(assist44_name, assist44_func)
            import assist_ops45
            for assist45_name, assist45_func in assist_ops45.OPS.items():  # 第五十六陣の配信 op（W249〜W256）
                trainer.OPS.setdefault(assist45_name, assist45_func)
            import assist_ops46
            for assist46_name, assist46_func in assist_ops46.OPS.items():  # 第五十七陣の配信 op（W257〜W264）
                trainer.OPS.setdefault(assist46_name, assist46_func)
            import assist_ops47
            for assist47_name, assist47_func in assist_ops47.OPS.items():  # 第五十八陣の配信 op（W265〜W272）
                trainer.OPS.setdefault(assist47_name, assist47_func)
            import assist_ops48
            for assist48_name, assist48_func in assist_ops48.OPS.items():  # 第五十九陣の配信 op（W273〜W280）
                trainer.OPS.setdefault(assist48_name, assist48_func)
            import assist_ops49
            for assist49_name, assist49_func in assist_ops49.OPS.items():  # 第六十陣の配信 op（W281〜W288）
                trainer.OPS.setdefault(assist49_name, assist49_func)
            import assist_ops50
            for assist50_name, assist50_func in assist_ops50.OPS.items():  # 第六十一陣の配信 op（W289〜W296）
                trainer.OPS.setdefault(assist50_name, assist50_func)
            import assist_ops51
            for assist51_name, assist51_func in assist_ops51.OPS.items():  # 第六十二陣の配信 op（W297〜W304）
                trainer.OPS.setdefault(assist51_name, assist51_func)
            import assist_ops52
            for assist52_name, assist52_func in assist_ops52.OPS.items():  # 第六十三陣の配信 op（W305〜W312）
                trainer.OPS.setdefault(assist52_name, assist52_func)
            import assist_ops53
            for assist53_name, assist53_func in assist_ops53.OPS.items():  # 第六十四陣の配信 op（W313〜W320）
                trainer.OPS.setdefault(assist53_name, assist53_func)
            import assist_ops54
            for assist54_name, assist54_func in assist_ops54.OPS.items():  # 第六十五陣の配信 op（W441〜W448）
                trainer.OPS.setdefault(assist54_name, assist54_func)
            import assist_ops55
            for assist55_name, assist55_func in assist_ops55.OPS.items():  # 第六十六陣の配信 op（W451〜W458）
                trainer.OPS.setdefault(assist55_name, assist55_func)
            import assist_ops56
            for assist56_name, assist56_func in assist_ops56.OPS.items():  # 第六十七陣の配信 op（W461〜W468）
                trainer.OPS.setdefault(assist56_name, assist56_func)
            import assist_ops57
            for assist57_name, assist57_func in assist_ops57.OPS.items():  # 第六十八陣の配信 op（W470〜W477）
                trainer.OPS.setdefault(assist57_name, assist57_func)
            import assist_ops58
            for assist58_name, assist58_func in assist_ops58.OPS.items():  # 第六十九陣の配信 op（W498〜W505）
                trainer.OPS.setdefault(assist58_name, assist58_func)
            import assist_ops59
            for assist59_name, assist59_func in assist_ops59.OPS.items():  # 第七十陣の配信 op（W506〜W513）
                trainer.OPS.setdefault(assist59_name, assist59_func)
            import assist_ops60
            for assist60_name, assist60_func in assist_ops60.OPS.items():  # 第七十一陣の配信 op（W478〜W485）
                trainer.OPS.setdefault(assist60_name, assist60_func)
            import assist_ops61
            for assist61_name, assist61_func in assist_ops61.OPS.items():  # 第七十二陣の配信 op（W486〜W493）
                trainer.OPS.setdefault(assist61_name, assist61_func)
            import assist_ops62
            for assist62_name, assist62_func in assist_ops62.OPS.items():  # 第七十三陣の配信 op（W494〜W497、W530〜W533）
                trainer.OPS.setdefault(assist62_name, assist62_func)
            import assist_ops63
            for assist63_name, assist63_func in assist_ops63.OPS.items():  # 第七十四陣の配信 op（画像系の検査 8 件）
                trainer.OPS.setdefault(assist63_name, assist63_func)
            import assist_ops64
            for assist64_name, assist64_func in assist_ops64.OPS.items():  # 第七十五陣の配信 op（検査の配線 9 件）
                trainer.OPS.setdefault(assist64_name, assist64_func)
            import assist_ops65
            for assist65_name, assist65_func in assist_ops65.OPS.items():  # 第七十六陣の配信 op（検査の配線 7 件）
                trainer.OPS.setdefault(assist65_name, assist65_func)
            import assist_ops66
            for assist66_name, assist66_func in assist_ops66.OPS.items():  # 第七十七陣の配信 op（検査の配線 9 件）
                trainer.OPS.setdefault(assist66_name, assist66_func)
            import assist_ops67
            for assist67_name, assist67_func in assist_ops67.OPS.items():  # 第七十八陣の配信 op（検査の配線 9 件）
                trainer.OPS.setdefault(assist67_name, assist67_func)
            import assist_ops68
            for assist68_name, assist68_func in assist_ops68.OPS.items():  # 第七十九陣の配信 op（検査の配線 9 件）
                trainer.OPS.setdefault(assist68_name, assist68_func)
            import assist_ops69
            for assist69_name, assist69_func in assist_ops69.OPS.items():  # 第八十陣の配信 op（検査の配線 9 件）
                trainer.OPS.setdefault(assist69_name, assist69_func)
            import assist_ops70
            for assist70_name, assist70_func in assist_ops70.OPS.items():  # 第八十一陣の配信 op（検査の配線 9 件）
                trainer.OPS.setdefault(assist70_name, assist70_func)
            import assist_ops71
            for assist71_name, assist71_func in assist_ops71.OPS.items():  # 第八十二陣の配信 op（検査の配線 9 件）
                trainer.OPS.setdefault(assist71_name, assist71_func)
            import assist_ops72
            for assist72_name, assist72_func in assist_ops72.OPS.items():  # 第八十三陣の配信 op（検査の配線 8 件）
                trainer.OPS.setdefault(assist72_name, assist72_func)
            import assist_ops73
            for assist73_name, assist73_func in assist_ops73.OPS.items():  # 第八十四陣の配信 op（検査の配線 8 件）
                trainer.OPS.setdefault(assist73_name, assist73_func)
            import assist_ops74
            for assist74_name, assist74_func in assist_ops74.OPS.items():  # 第八十五陣の配信 op（検査の配線 8 件）
                trainer.OPS.setdefault(assist74_name, assist74_func)
            import assist_ops75
            for assist75_name, assist75_func in assist_ops75.OPS.items():  # 第八十六陣の配信 op（検査の配線 9 件）
                trainer.OPS.setdefault(assist75_name, assist75_func)
            import assist_ops76
            for assist76_name, assist76_func in assist_ops76.OPS.items():  # 第八十七陣の配信 op（検査の配線 8 件）
                trainer.OPS.setdefault(assist76_name, assist76_func)
            import assist_ops77
            for assist77_name, assist77_func in assist_ops77.OPS.items():  # 第八十八陣の配信 op（検査の配線 10 件）
                trainer.OPS.setdefault(assist77_name, assist77_func)
            import assist_ops78
            for assist78_name, assist78_func in assist_ops78.OPS.items():  # 第八十九陣の配信 op（検査の配線 8 件）
                trainer.OPS.setdefault(assist78_name, assist78_func)
            import assist_ops79
            for assist79_name, assist79_func in assist_ops79.OPS.items():  # 第九十陣の配信 op（検査の配線 2 件）
                trainer.OPS.setdefault(assist79_name, assist79_func)
            import assist_ops80
            for assist80_name, assist80_func in assist_ops80.OPS.items():  # 第九十一陣の配信 op（検査の配線 8 件）
                trainer.OPS.setdefault(assist80_name, assist80_func)
            import assist_ops81
            for assist81_name, assist81_func in assist_ops81.OPS.items():  # 第九十二陣の配信 op（検査の配線 8 件）
                trainer.OPS.setdefault(assist81_name, assist81_func)
            import assist_ops82
            for assist82_name, assist82_func in assist_ops82.OPS.items():  # 第九十三陣の配信 op（検査の配線 7 件）
                trainer.OPS.setdefault(assist82_name, assist82_func)
            import assist_ops83
            for assist83_name, assist83_func in assist_ops83.OPS.items():  # 第九十四陣の配信 op（検査の配線 5 件）
                trainer.OPS.setdefault(assist83_name, assist83_func)
            import assist_ops84
            for assist84_name, assist84_func in assist_ops84.OPS.items():  # 第九十五陣の配信 op（検査の配線 4 件）
                trainer.OPS.setdefault(assist84_name, assist84_func)
            import assist_ops85
            for assist85_name, assist85_func in assist_ops85.OPS.items():  # 第九十六陣の配信 op（検査の配線 9 件）
                trainer.OPS.setdefault(assist85_name, assist85_func)
            import assist_ops86
            for assist86_name, assist86_func in assist_ops86.OPS.items():  # 第九十七陣の配信 op（検査の配線 6 件）
                trainer.OPS.setdefault(assist86_name, assist86_func)
            import assist_ops87
            import assist_ops88
            for assist87_name, assist87_func in assist_ops87.OPS.items():  # 第九十八陣の配信 op（検査の新規 8 件）
                trainer.OPS.setdefault(assist87_name, assist87_func)
            for assist88_name, assist88_func in assist_ops88.OPS.items():  # 第九十九陣の配信 op（既存検査 1 件: 改善判定）
                trainer.OPS.setdefault(assist88_name, assist88_func)
            import assist_ops89
            for assist89_name, assist89_func in assist_ops89.OPS.items():  # 第百陣の配信 op（ごみの収集日・支払い期限の 2 件）。assist_ops89 が登録する
                trainer.OPS.setdefault(assist89_name, assist89_func)
            import assist_ops90
            for assist90_name, assist90_func in assist_ops90.OPS.items():  # 第百一陣の配信 op（既存の純粋関数 2 件: 段ボール一覧・返却期限）
                trainer.OPS.setdefault(assist90_name, assist90_func)
            import assist_ops_writing
            for writing_name, writing_func in assist_ops_writing.OPS.items():  # 文章の書式の既存の純粋関数 4 件（ふりがな・字幕 SRT・BibTeX・保護者の同意）。assist_ops_writing が登録する
                trainer.OPS.setdefault(writing_name, writing_func)
            import assist_ops_vram
            for assist_vram_name, assist_vram_func in assist_ops_vram.OPS.items():  # GPU の退避記録（summarize と plan。1 件: utility_vram_record_op）
                trainer.OPS.setdefault(assist_vram_name, assist_vram_func)
            import assist_ops9
            for assist9_name, assist9_func in assist_ops9.OPS.items():  # 補助機能の第九陣の op（ラベル検査・検索の正規化・画像の指示文など）。学習の状態には触れない
                trainer.OPS.setdefault(assist9_name, assist9_func)
            import assist_ops_calc
            for assist_calc_name, assist_calc_func in assist_ops_calc.OPS.items():  # 既存の純粋な計算 4 件（馬の体重換算・仕訳の貸借一致・警備の交代・見守りの訪問予定）
                trainer.OPS.setdefault(assist_calc_name, assist_calc_func)
            import assist_ops_validation
            for assist_validation_name, assist_validation_func in assist_ops_validation.OPS.items():  # 学習の分厚い検証の報告（utility_validation_report_op）
                trainer.OPS.setdefault(assist_validation_name, assist_validation_func)
            import assist_ops_layers
            for assist_layers_name, assist_layers_func in assist_ops_layers.OPS.items():  # 学習済みモデルの層ごとの大きさ（layer_sizes_op。model_dir 直下の通常ファイル）
                trainer.OPS.setdefault(assist_layers_name, assist_layers_func)
            import assist_ops_issue_a
            for assist_issue_a_name, assist_issue_a_func in assist_ops_issue_a.OPS.items():  # 利用者の補助機能の第十陣（a組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_a_name, assist_issue_a_func)
            import assist_ops_issue_b
            for assist_issue_b_name, assist_issue_b_func in assist_ops_issue_b.OPS.items():  # 利用者の補助機能の第十陣（b組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_b_name, assist_issue_b_func)
            import assist_ops_issue_c
            for assist_issue_c_name, assist_issue_c_func in assist_ops_issue_c.OPS.items():  # 利用者の補助機能の第十陣（c組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_c_name, assist_issue_c_func)
            import assist_ops_issue_d
            for assist_issue_d_name, assist_issue_d_func in assist_ops_issue_d.OPS.items():  # 利用者の補助機能の第十陣（d組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_d_name, assist_issue_d_func)
            import assist_ops_issue_e
            for assist_issue_e_name, assist_issue_e_func in assist_ops_issue_e.OPS.items():  # 利用者の補助機能の第十陣（e組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_e_name, assist_issue_e_func)
            import assist_ops_issue_f
            for assist_issue_f_name, assist_issue_f_func in assist_ops_issue_f.OPS.items():  # 利用者の補助機能の第十陣（f組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_f_name, assist_issue_f_func)
            import assist_ops_issue_g
            for assist_issue_g_name, assist_issue_g_func in assist_ops_issue_g.OPS.items():  # 利用者の補助機能の第十陣（g組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_g_name, assist_issue_g_func)
            import assist_ops_issue_h
            for assist_issue_h_name, assist_issue_h_func in assist_ops_issue_h.OPS.items():  # 利用者の補助機能の第十陣（h組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_h_name, assist_issue_h_func)
            import assist_ops_issue_i
            for assist_issue_i_name, assist_issue_i_func in assist_ops_issue_i.OPS.items():  # 利用者の補助機能の第十一陣（i組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_i_name, assist_issue_i_func)
            import assist_ops_issue_j
            for assist_issue_j_name, assist_issue_j_func in assist_ops_issue_j.OPS.items():  # 利用者の補助機能の第十一陣（j組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_j_name, assist_issue_j_func)
            import assist_ops_issue_k
            for assist_issue_k_name, assist_issue_k_func in assist_ops_issue_k.OPS.items():  # 利用者の補助機能の第十一陣（k組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_k_name, assist_issue_k_func)
            import assist_ops_issue_l
            for assist_issue_l_name, assist_issue_l_func in assist_ops_issue_l.OPS.items():  # 利用者の補助機能の第十一陣（l組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_l_name, assist_issue_l_func)
            import assist_ops_issue_m
            for assist_issue_m_name, assist_issue_m_func in assist_ops_issue_m.OPS.items():  # 利用者の補助機能の第十一陣（m組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_m_name, assist_issue_m_func)
            import assist_ops_issue_n
            for assist_issue_n_name, assist_issue_n_func in assist_ops_issue_n.OPS.items():  # 利用者の補助機能の第十一陣（n組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_n_name, assist_issue_n_func)
            import assist_ops_issue_o
            for assist_issue_o_name, assist_issue_o_func in assist_ops_issue_o.OPS.items():  # 利用者の補助機能の第十一陣（o組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_o_name, assist_issue_o_func)
            import assist_ops_issue_p
            for assist_issue_p_name, assist_issue_p_func in assist_ops_issue_p.OPS.items():  # 利用者の補助機能の第十一陣（p組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_p_name, assist_issue_p_func)
            import assist_ops_issue_q
            for assist_issue_q_name, assist_issue_q_func in assist_ops_issue_q.OPS.items():  # 利用者の補助機能の第十二陣（q組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_q_name, assist_issue_q_func)
            import assist_ops_issue_r
            for assist_issue_r_name, assist_issue_r_func in assist_ops_issue_r.OPS.items():  # 利用者の補助機能の第十二陣（r組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_r_name, assist_issue_r_func)
            import assist_ops_issue_s
            for assist_issue_s_name, assist_issue_s_func in assist_ops_issue_s.OPS.items():  # 利用者の補助機能の第十二陣（s組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_s_name, assist_issue_s_func)
            import assist_ops_issue_t
            for assist_issue_t_name, assist_issue_t_func in assist_ops_issue_t.OPS.items():  # 利用者の補助機能の第十二陣（t組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_t_name, assist_issue_t_func)
            import assist_ops_issue_u
            for assist_issue_u_name, assist_issue_u_func in assist_ops_issue_u.OPS.items():  # 利用者の補助機能の第十二陣（u組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_u_name, assist_issue_u_func)
            import assist_ops_issue_v
            for assist_issue_v_name, assist_issue_v_func in assist_ops_issue_v.OPS.items():  # 利用者の補助機能の第十二陣（v組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_v_name, assist_issue_v_func)
            import assist_ops_issue_w
            for assist_issue_w_name, assist_issue_w_func in assist_ops_issue_w.OPS.items():  # 利用者の補助機能の第十二陣（w組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_w_name, assist_issue_w_func)
            import assist_ops_issue_x
            for assist_issue_x_name, assist_issue_x_func in assist_ops_issue_x.OPS.items():  # 利用者の補助機能の第十三陣（x組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_x_name, assist_issue_x_func)
            import assist_ops_issue_y
            for assist_issue_y_name, assist_issue_y_func in assist_ops_issue_y.OPS.items():  # 利用者の補助機能の第十三陣（y組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_y_name, assist_issue_y_func)
            import assist_ops_issue_z
            for assist_issue_z_name, assist_issue_z_func in assist_ops_issue_z.OPS.items():  # 利用者の補助機能の第十三陣（z組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_z_name, assist_issue_z_func)
            import assist_ops_issue_aa
            for assist_issue_aa_name, assist_issue_aa_func in assist_ops_issue_aa.OPS.items():  # 利用者の補助機能の第十三陣（aa組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_aa_name, assist_issue_aa_func)
            import assist_ops_issue_ab
            for assist_issue_ab_name, assist_issue_ab_func in assist_ops_issue_ab.OPS.items():  # 利用者の補助機能の第十四陣（ab組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_ab_name, assist_issue_ab_func)
            import assist_ops_issue_ac
            for assist_issue_ac_name, assist_issue_ac_func in assist_ops_issue_ac.OPS.items():  # 利用者の補助機能の第十四陣（ac組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_ac_name, assist_issue_ac_func)
            import assist_ops_issue_ae
            for assist_issue_ae_name, assist_issue_ae_func in assist_ops_issue_ae.OPS.items():  # 利用者の補助機能の第十四陣（ae組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_ae_name, assist_issue_ae_func)
            import assist_ops_issue_af
            for assist_issue_af_name, assist_issue_af_func in assist_ops_issue_af.OPS.items():  # 利用者の補助機能の第十五陣（af組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_af_name, assist_issue_af_func)
            import assist_ops_issue_ah
            for assist_issue_ah_name, assist_issue_ah_func in assist_ops_issue_ah.OPS.items():  # 利用者の補助機能の第十五陣（ah組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_ah_name, assist_issue_ah_func)
            import assist_ops_issue_ai
            for assist_issue_ai_name, assist_issue_ai_func in assist_ops_issue_ai.OPS.items():  # 利用者の補助機能の第十五陣（ai組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_ai_name, assist_issue_ai_func)
            import assist_ops_issue_aj
            for assist_issue_aj_name, assist_issue_aj_func in assist_ops_issue_aj.OPS.items():  # 利用者の補助機能の第十五陣（aj組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_aj_name, assist_issue_aj_func)
            import assist_ops_issue_ak
            for assist_issue_ak_name, assist_issue_ak_func in assist_ops_issue_ak.OPS.items():  # 利用者の補助機能の第十五陣（ak組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_ak_name, assist_issue_ak_func)
            import assist_ops_issue_al
            for assist_issue_al_name, assist_issue_al_func in assist_ops_issue_al.OPS.items():  # 利用者の補助機能の第十五陣（al組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_al_name, assist_issue_al_func)
            import assist_ops_issue_am
            for assist_issue_am_name, assist_issue_am_func in assist_ops_issue_am.OPS.items():  # 利用者の補助機能の第十五陣（am組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_am_name, assist_issue_am_func)
            import assist_ops_issue_ag
            for assist_issue_ag_name, assist_issue_ag_func in assist_ops_issue_ag.OPS.items():  # 利用者の補助機能の第十五陣（ag組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_ag_name, assist_issue_ag_func)
            import assist_ops_issue_ba
            for assist_issue_ba_name, assist_issue_ba_func in assist_ops_issue_ba.OPS.items():  # 利用者の補助機能の第十六陣（ba組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_ba_name, assist_issue_ba_func)
            import assist_ops_issue_bb
            for assist_issue_bb_name, assist_issue_bb_func in assist_ops_issue_bb.OPS.items():  # 利用者の補助機能の第十六陣（bb組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_bb_name, assist_issue_bb_func)
            import assist_ops_issue_bc
            for assist_issue_bc_name, assist_issue_bc_func in assist_ops_issue_bc.OPS.items():  # 利用者の補助機能の第十六陣（bc組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_bc_name, assist_issue_bc_func)
            import assist_ops_issue_bd
            for assist_issue_bd_name, assist_issue_bd_func in assist_ops_issue_bd.OPS.items():  # 利用者の補助機能の第十六陣（bd組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_bd_name, assist_issue_bd_func)
            import assist_ops_issue_bf
            for assist_issue_bf_name, assist_issue_bf_func in assist_ops_issue_bf.OPS.items():  # 利用者の補助機能の第十六陣（bf組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_bf_name, assist_issue_bf_func)
            import assist_ops_issue_bg
            for assist_issue_bg_name, assist_issue_bg_func in assist_ops_issue_bg.OPS.items():  # 利用者の補助機能の第十六陣（bg組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_bg_name, assist_issue_bg_func)
            import assist_ops_issue_bh
            for assist_issue_bh_name, assist_issue_bh_func in assist_ops_issue_bh.OPS.items():  # 利用者の補助機能の第十六陣（bh組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_bh_name, assist_issue_bh_func)
            import assist_ops_issue_be
            for assist_issue_be_name, assist_issue_be_func in assist_ops_issue_be.OPS.items():  # 利用者の補助機能の第十六陣（be組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_be_name, assist_issue_be_func)
            import assist_ops_issue_bi
            for assist_issue_bi_name, assist_issue_bi_func in assist_ops_issue_bi.OPS.items():  # 利用者の補助機能の第十七陣（bi組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_bi_name, assist_issue_bi_func)
            import assist_ops_issue_bj
            for assist_issue_bj_name, assist_issue_bj_func in assist_ops_issue_bj.OPS.items():  # 利用者の補助機能の第十七陣（bj組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_bj_name, assist_issue_bj_func)
            import assist_ops_issue_bl
            for assist_issue_bl_name, assist_issue_bl_func in assist_ops_issue_bl.OPS.items():  # 利用者の補助機能の第十七陣（bl組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_bl_name, assist_issue_bl_func)
            import assist_ops_issue_bm
            for assist_issue_bm_name, assist_issue_bm_func in assist_ops_issue_bm.OPS.items():  # 利用者の補助機能の第十七陣（bm組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_bm_name, assist_issue_bm_func)
            import assist_ops_issue_bn
            for assist_issue_bn_name, assist_issue_bn_func in assist_ops_issue_bn.OPS.items():  # 利用者の補助機能の第十七陣（bn組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_bn_name, assist_issue_bn_func)
            import assist_ops_issue_bk
            for assist_issue_bk_name, assist_issue_bk_func in assist_ops_issue_bk.OPS.items():  # 利用者の補助機能の第十七陣（bk組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_bk_name, assist_issue_bk_func)
            import utility_dispatch
            for utility_name, utility_func in utility_dispatch.OPS.items():  # 未接続の計算の関数を一覧から呼ぶ（第十八陣）。一覧にない関数は呼ばない
                trainer.OPS.setdefault(utility_name, utility_func)
            import assist_ops_issue_ad
            for assist_issue_ad_name, assist_issue_ad_func in assist_ops_issue_ad.OPS.items():  # 利用者の補助機能の第十四陣（ad組）の op。学習の状態には触れない
                trainer.OPS.setdefault(assist_issue_ad_name, assist_issue_ad_func)
            import assist_ops_progress
            for assist_progress_name, assist_progress_func in assist_ops_progress.OPS.items():  # 長い評価の進み具合（progress_status_op。読むだけ）
                trainer.OPS.setdefault(assist_progress_name, assist_progress_func)
            import assist_ops_wait
            for assist_wait_name, assist_wait_func in assist_ops_wait.OPS.items():  # 順番待ちの見積もり時間（推定 1 件: wait_estimate_op）
                trainer.OPS.setdefault(assist_wait_name, assist_wait_func)
            import assist_ops_lifecycle
            for assist_lifecycle_name, assist_lifecycle_func in assist_ops_lifecycle.OPS.items():  # 成果物の昇格・巻き戻し・整理の計画と実行（1 件: utility_artifact_lifecycle_op）
                trainer.OPS.setdefault(assist_lifecycle_name, assist_lifecycle_func)
            import assist_ops_task
            for assist_task_name, assist_task_func in assist_ops_task.OPS.items():  # Task 定義・Dataset Mapping・プリセット推薦（1 件: utility_dataset_mapping）
                trainer.OPS.setdefault(assist_task_name, assist_task_func)
            import assist_ops_profiles
            for assist_profiles_name, assist_profiles_func in assist_ops_profiles.OPS.items():  # 利用者の保存先（U2102）と保存データの暗号化（U2107）の配信 op（2 件）
                trainer.OPS.setdefault(assist_profiles_name, assist_profiles_func)
            import assist_ops_reminder
            for assist_rem_name, assist_rem_func in assist_ops_reminder.OPS.items():  # 予定の知らせ（U2101）と ICS 書き出し（U2104）
                trainer.OPS.setdefault(assist_rem_name, assist_rem_func)
            import assist_ops_text_aids
            for text_aid_name, text_aid_func in assist_ops_text_aids.OPS.items():  # 文字の補助（点字 U2103・方言 U2105・手話の語順 U2106）の配信 op（3 件）
                trainer.OPS.setdefault(text_aid_name, text_aid_func)
            import assist_ops_config
            for config_name, config_func in assist_ops_config.OPS.items():  # 実行前の設定の解決（N311。1 件: utility_config_resolve_op）
                trainer.OPS.setdefault(config_name, config_func)
            import assist_ops_agent
            for agent_config_name, agent_config_func in assist_ops_agent.OPS.items():  # エージェント設定の要求（A101。1 件: utility_agent_config_op）
                trainer.OPS.setdefault(agent_config_name, agent_config_func)
            import assist_ops_image
            for image_name, image_func in assist_ops_image.OPS.items():  # 画像から説明文（img2txt）の配信 op（1 件: utility_img2txt_op）
                trainer.OPS.setdefault(image_name, image_func)
            import assist_ops_preset
            for preset_user_name, preset_user_func in assist_ops_preset.OPS.items():  # 利用者の Preset の保存・読込・一覧（N310。1 件: utility_user_preset_op）
                trainer.OPS.setdefault(preset_user_name, preset_user_func)
            import eviction_read_op
            for eviction_name, eviction_func in eviction_read_op.OPS.items():  # GPU 退避の計画の記録の読取り（W13）。読むだけで書き込まない
                trainer.OPS.setdefault(eviction_name, eviction_func)
            import alternatives
            trainer.OPS.setdefault("alternatives_text", alternatives.alternatives_op)  # 回答の複数案の op（U2010）。trainer を変えずに登録する
            import neo_call_op
            trainer.OPS.setdefault("neo_call", neo_call_op.neo_call)  # Neo の学習操作 neo_call（Z141）。許可リストにない名前は拒否する
            if stream:
                return self._ops_stream(name, req, trainer)
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf):
                    result = trainer.OPS[name](req)
            except trainer.InputError as exc:
                return self._ops_json(400, dict({"error": str(exc)}, **user_hints.error_fields(str(exc), True)))
            except Exception as exc:  # 学習の失敗は理由を返す（サーバーは落とさない）
                msg = f"{type(exc).__name__}: {exc}"
                return self._ops_json(500, dict({"error": msg}, **user_hints.error_fields(msg)))
            if name == "package_describe" and isinstance(result, dict):
                result = dict(result, size_bytes=dir_size_bytes(req.get("package_dir")))  # 成果物の大きさ（U483）
            events = []
            for line in buf.getvalue().splitlines():
                ev = parse_event_line(line)
                if ev is not None:
                    events.append(ev)
            self._ops_json(200, {"result": result, "events": events})

        # {"責務":{"_ops_stream":"op を実行しながら、標準出力の EVENT 行を NDJSON の一行ずつ流す（U478）"},
        #  "処理":["最初の EVENT 行か完了まで、応答の先頭（ヘッダー）を送らない（入力の誤りは通常の 400 で返す）","EVENT 行ごとに {\"event\": ...} を書いて flush する","完了したら {\"done\": true, \"result\": ...} を書く","始めた後の失敗は {\"error\": ...} の行で知らせる"],
        #  "引数":{"name":"許可済みの op の名前","req":"検査前の要求の辞書","trainer":"読み込み済みの trainer モジュール"},"戻り値":"なし",
        #  "副作用":{"通信":"応答を段階的に書く","標準出力":"op の間だけ差し替える"},
        #  "補足":["接続が切れても学習は続ける（中断は未対応）。書込みの失敗は無視する"]}
        def _ops_stream(self, name, req, trainer):
            import contextlib
            started = [False]
            dead = [False]

            def write(doc):
                if dead[0]:
                    return
                try:
                    if not started[0]:
                        started[0] = True
                        self.send_response(200)
                        self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
                        self.send_header("Connection", "close")
                        self.end_headers()
                    self.wfile.write((json.dumps(doc, ensure_ascii=False) + "\n").encode("utf-8"))
                    self.wfile.flush()
                except OSError:
                    dead[0] = True  # 切れた接続には書かない。学習は止めない

            def on_line(line):
                ev = parse_event_line(line)
                if ev is not None:
                    write({"event": ev})

            sink = LineSink(on_line)
            try:
                with contextlib.redirect_stdout(sink):
                    result = trainer.OPS[name](req)
                sink.flush()
            except trainer.InputError as exc:
                sink.flush()
                fields = user_hints.error_fields(str(exc), True)
                if not started[0]:
                    return self._ops_json(400, dict({"error": str(exc)}, **fields))
                write(dict({"error": str(exc)}, **fields))
            except Exception as exc:  # 学習の失敗は理由を返す（サーバーは落とさない）
                sink.flush()
                msg = f"{type(exc).__name__}: {exc}"
                fields = user_hints.error_fields(msg)
                if not started[0]:
                    return self._ops_json(500, dict({"error": msg}, **fields))
                write(dict({"error": msg}, **fields))
            else:
                write({"done": True, "result": result})
            self.close_connection = True

    return OpsHandler


# {"責務":{"with_resources":"既存の要求処理に、GET /resources（画面の表示用。認証なし・ループバックのみ）を足した派生クラスを返す"},
#  "引数":{"base":"既存の要求処理クラス"},"戻り値":"資源付きの要求処理クラス",
#  "補足":["接続元がループバックでない時は 403。それ以外の GET は元の処理へ渡す"]}
def with_resources(base):
    class ResourceHandler(base):
        # {"責務":{"do_GET":"/resources だけをここで返し、他は元の do_GET へ渡す"},"引数":{},"戻り値":"なし","エラー":"ループバック以外は 403"}
        def do_GET(self):
            if self.path.split("?", 1)[0] != "/resources":
                return super().do_GET()
            if self.client_address[0] != HOST:
                doc, status = {"error": "ループバックからだけ使えます"}, 403
            else:
                doc, status = resources_doc(), 200
            body = json.dumps(doc, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

    return ResourceHandler


# {"責務":{"with_resource_modes":"応答（POST）の前に on_busy、後に on_idle を呼ぶ派生クラスを返す（U450）"},
#  "処理":["do_POST の前に modes.on_busy() を呼ぶ","元の do_POST を実行する","例外が出ても必ず modes.on_idle() を呼ぶ"],
#  "引数":{"base":"既存の要求処理クラス","modes":"resource_modes.ResourceModes"},"戻り値":"資源の切り替え付きの要求処理クラス",
#  "補足":["with_auth より内側に付けるため、認証に失敗した要求では切り替えない","起動時に on_idle を一度呼ばない（待機の優先度は build_server が適用する）"]}
def with_resource_modes(base, modes):
    class ModesHandler(base):
        # {"責務":{"_resource_set":"POST /ops/resource_set（U712）。走行中の資源の設定を ResourceModes.update で変え、今の状態へ反映する"},
        #  "処理":["本文（JSON の辞書）を読む","modes.update に渡し、新しい設定と警告を返す"],"戻り値":"なし（JSON を返す）","エラー":"本文・値の誤りは 400",
        #  "副作用":{"プロセス":"優先度とスレッド数を変える"}}
        def _resource_set(self):
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 <= length <= 1 << 20:
                    raise ValueError("長さ")
                req = json.loads(self.rfile.read(length).decode("utf-8"))
                if not isinstance(req, dict):
                    raise ValueError("辞書")
                doc, status = modes.update(req), 200
            except (ValueError, UnicodeDecodeError, resource_modes.ResourceModeError) as exc:
                doc, status = {"error": str(exc) or "本文は JSON の辞書にしてください"}, 400
            body = json.dumps(doc, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        # {"責務":{"do_POST":"応答の前後で資源を切り替える"},"引数":{},"戻り値":"なし","エラー":"元の例外はそのまま送出"}
        def do_POST(self):
            if self.path == "/ops/resource_set":  # 走行中の設定の変更（U712）。応答の切り替えの対象にしない
                return self._resource_set()
            modes.on_busy()
            try:
                return super().do_POST()
            finally:
                modes.on_idle()

    return ModesHandler


# {"責務":{"build_server":"検査と認証を足した配信サーバーを作る（起動はしない）"},
#  "処理":["check_bind で組み合わせを検査する","既存の start で成果物を読み込んだ一時サーバーから要求処理を取る","トークンがあれば認証を足し、指定のアドレスで HTTPServer を作る"],
#  "引数":{"kind":"ngram・neural・package","model_dir":"成果物のフォルダ（package だけは一覧も可。名前＝フォルダ名で model から選ぶ。U475）","host":"待ち受けるアドレス","port":"ポート","allow_remote":"外部を許すか","token":"認証トークン（文字列、または利用者ごとの {名前: トークン}。無ければ None。U543）","modes":"ResourceModes（無ければ None で今と同じ動き。U450）","audit":"AuditLog（無ければ記録しない。U544）","expiry":"{名前: 期限}（無ければ無期限。U560）","token_store":"user_tokens の保存先（無ければ None。U700）","quota_path":"利用者ごとの上限の設定（無ければ None。U945）","queue_path":"社内 GPU の待ち行列の状態ファイル（無ければ None。U944）"},
#  "戻り値":{"server":"HTTPServer"},"副作用":{"通信":"ポートを開く"},"エラー":{"ValueError":"組み合わせ・成果物の誤り","OSError":"ポートを開けない"}}
def build_server(kind, model_dir, host=HOST, port=0, allow_remote=False, token=None, modes=None, audit=None, expiry=None, token_store=None, quota_path=None, queue_path=None):
    check_bind(host, allow_remote, token, token_store)
    if token is not None and not isinstance(token, dict) and (not isinstance(token, str) or len(token) < MIN_TOKEN):
        raise ValueError(f"トークンは {MIN_TOKEN} 文字以上にしてください")
    if isinstance(model_dir, (list, tuple)):  # 複数の成果物は package だけ（U475）。一つの一覧は単一と同じ扱い
        if kind != "package" and len(model_dir) != 1:
            raise ValueError("複数の成果物は --kind package の時だけ指定できます")
        if kind != "package":
            model_dir = model_dir[0]
    starter = {"ngram": serve.start, "package": serve_package.start_package, "neural": serve_neural.start_neural}[kind]
    # 成果物の読込みは既存の start（ループバック固定）に任せ、要求処理だけを借りて画面の配信を足す
    tmp = starter(model_dir, HOST, 0)
    handler = with_ops(with_resources(serve_openai.with_openai(with_gui(tmp.RequestHandlerClass), kind, model_dir)))
    tmp.server_close()
    if modes is not None:  # 資源の設定がある時だけ、応答の前後で切り替える（認証より内側）
        modes.on_idle()
        handler = with_resource_modes(handler, modes)
    if token is not None or token_store:
        handler = with_auth(handler, token, audit, expiry, token_store, quota_path, queue_path)
    server = ThreadingHTTPServer((host, port), handler)  # 学習中も停止要求を受けるため並行で受ける（U482）
    server.daemon_threads = True
    reload_fn = getattr(tmp.RequestHandlerClass, "reload_packages", None)
    if reload_fn is not None:  # package の配信だけ、一覧を後から入れ替えられる（U502）
        server.reload_packages = reload_fn
    return server


# {"責務":{"build_parser":"起動口の引数の定義を作る"},"引数":{},"戻り値":"argparse.ArgumentParser","エラー":"なし"}
def build_parser():
    p = argparse.ArgumentParser(description="純正 Runtime の配信（ループバックだけ）")
    p.add_argument("--kind", choices=["ngram", "neural", "package"], required=True, help="成果物の種類")
    p.add_argument("--model-dir", required=True, action="append", help="成果物のフォルダ（package は繰り返して複数指定でき、フォルダ名が model の名前。同じ名前は不可。先頭が既定）")
    p.add_argument("--port", type=int, default=0, help="ポート（0 で空き）")
    return p


# {"責務":{"_reload_tokens":"配信トークンの表を OLL_SERVE_TOKENS_FILE から読み直し、成功・失敗を監査に残す（U569）"},
#  "処理":["tokens.load_with_expiry で新しい表と期限を作る（失敗・空は拒否）","成功なら要求処理の token_expiry と token_table を一度に入れ替える","失敗なら古い表のまま、標準エラーと監査（/tokens/reload・失敗）に残す"],
#  "引数":{"srv":"build_server の戻り値（認証付きの時だけ使う）","audit":"audit_log.AuditLog（無ければ監査に残さない）"},"戻り値":"なし",
#  "副作用":{"ファイル":"監査があれば 1 行追記する","出力":"結果を標準エラーへ書く（トークンの値は書かない。名前だけ）"},
#  "補足":["監査の利用者は - とする（特定の利用者の操作ではないため）"]}
def _reload_tokens(srv, audit):
    op = "/tokens/reload"
    try:
        table, expiry = tokens.load_with_expiry()
        if not table:
            raise ValueError("読み直した表が空です（認証を外すための読み直しは拒否します）")
    except ValueError as exc:
        print(f"トークンの表を読み直せません（古い表のままです）: {exc}", file=sys.stderr, flush=True)
        _audit_reload(audit, op, "失敗")
        return
    srv.RequestHandlerClass.token_expiry = expiry  # 期限も入れ替える（表より先。名前が消えた分は照合で落ちる）
    srv.RequestHandlerClass.token_table = table  # 完成した表を一度に入れ替える（読込み途中の表は見えない）
    print(f"トークンの表を入れ替えました: {', '.join(sorted(table))}", file=sys.stderr, flush=True)
    _audit_reload(audit, op, "成功")


# {"責務":{"_audit_reload":"読み直しの結果を監査に 1 行残す"},
#  "処理":["audit が無ければ何もしない","追記に失敗しても例外にせず標準エラーへ出す（配信は止めない）"],
#  "引数":{"audit":"audit_log.AuditLog（無ければ None）","op":"操作の経路名","result":"成功・失敗"},"戻り値":"なし",
#  "副作用":{"ファイル":"監査記録へ追記する"},"エラー":"追記の失敗は標準エラーへ出す"}
def _audit_reload(audit, op, result):
    if audit is None:
        return
    try:
        audit.append("-", op, result)
    except audit_log.AuditError as exc:
        print(f"監査記録の追記に失敗しました: {exc}", file=sys.stderr, flush=True)


# {"責務":{"_install_reload_signal":"SIGHUP を受けたら成果物の一覧と配信トークンの表を読み直す（U502・U569）"},
#  "処理":["reload_packages を持つサーバー（package）は一覧を読み直す","reload_tokens があれば表も読み直す（両方の結果は独立に扱う）","どちらの読み直しが失敗しても、古い状態のまま配信を続け、標準エラーへ書く"],
#  "引数":{"srv":"build_server の戻り値","model_dirs":"--model-dir のフォルダの一覧","reload_tokens":"表を読み直す関数（無ければ None）"},"戻り値":"なし",
#  "副作用":{"通信":"SIGHUP の処理を登録する","出力":"結果を標準エラーへ書く"},"補足":["SIGHUP が無い環境（Windows）では何もしない","読み直す対象が無ければ登録しない"]}
def _install_reload_signal(srv, model_dirs, reload_tokens=None):
    has_packages = hasattr(srv, "reload_packages")
    if (not has_packages and reload_tokens is None) or not hasattr(signal, "SIGHUP"):
        return

    def on_hup(signum, frame):
        if has_packages:
            try:
                names = srv.reload_packages(model_dirs)
                print(f"成果物の一覧を入れ替えました: {', '.join(names)}", file=sys.stderr, flush=True)
            except (ValueError, OSError) as exc:
                print(f"入れ替えできません（古い一覧のままです）: {exc}", file=sys.stderr, flush=True)
        if reload_tokens is not None:
            reload_tokens()

    signal.signal(signal.SIGHUP, on_hup)


# {"責務":{"main":"引数を読み、配信サーバーを起動して待つ"},"引数":{"argv":"引数の一覧（省略時は sys.argv[1:]）"},
#  "戻り値":"終了コード（0 または 2）","副作用":{"通信":"ループバックで待ち受ける（--audit-query・--check-tokens の時は待ち受けず cli_admin に任せる）"},"エラー":"成果物や引数の誤りは 2"}
def main(argv=None):
    cli_args = sys.argv[1:] if argv is None else list(argv)
    if cli_admin.is_admin_argv(cli_args):  # 管理用（監査の確認・トークンの検査。U567）。配信は起動しない
        return cli_admin.run(cli_args)
    if cli_pipeline.is_pipeline_argv(cli_args):  # 学習・パッケージ化・配信を一度に実行する（W6）。配信は起動しない
        return cli_pipeline.run_with_eval(cli_args)  # --eval なら評価を足す。無ければ run_with_window と同じ
    args = build_parser().parse_args(argv)
    if not (0 <= args.port <= 65535):
        print("port は 0 から 65535 の整数にしてください", file=sys.stderr)
        return 2
    host = os.environ.get(HOST_ENV) or HOST
    allow_remote = os.environ.get(REMOTE_ENV, "").lower() == "true"
    try:
        # トークンは環境変数からだけ受け取る（引数・ファイル・ログには出さない）
        modes = None
        if os.environ.get(MODES_ENV):  # 資源の設定（U450）。無い時は何も変えない
            try:
                cfg = json.loads(os.environ[MODES_ENV])
                if not isinstance(cfg, dict):
                    raise ValueError("辞書で指定してください")
                modes = resource_modes.ResourceModes(cfg)
            except (ValueError, resource_modes.ResourceModeError) as exc:
                raise ValueError(f"{MODES_ENV} が不正です: {exc}")
        table, expiry = tokens.load_with_expiry()  # OLL_SERVE_TOKENS（複数）と OLL_SERVE_TOKEN（1 つ）。値は保存もログ出力もしない（U543）
        audit = audit_log.AuditLog(os.environ[AUDIT_ENV]) if os.environ.get(AUDIT_ENV) else None
        store = os.environ.get(user_tokens.STORE_ENV) or None  # ハッシュだけを持つ保存先（U700）
        if audit is not None and not table and not store:
            raise ValueError(f"{AUDIT_ENV} を使うには利用者の特定のため {tokens.TOKENS_ENV} か {TOKEN_ENV} が必要です")
        quota_path = os.environ.get(user_quota.QUOTA_ENV) or None  # 利用者ごとの上限（U945）。無ければ今と同じ
        if quota_path:
            user_quota.load_quota(quota_path)  # 形・値の誤りは起動時に拒否する
            if audit is None or not (table or store):
                raise ValueError(f"{user_quota.QUOTA_ENV} を使うには {AUDIT_ENV} と利用者の認証（トークン）が必要です")
        queue_path = os.environ.get(gpu_queue.QUEUE_ENV) or None  # 社内 GPU の順番待ち（U944）。無ければ今と同じ
        if queue_path and (audit is None or not (table or store)):
            raise ValueError(f"{gpu_queue.QUEUE_ENV} を使うには {AUDIT_ENV} と利用者の認証（トークン）が必要です")
        srv = build_server(args.kind, args.model_dir, host, args.port, allow_remote, table or None, modes, audit, expiry, store, quota_path, queue_path)
    except (ValueError, OSError, audit_log.AuditError) as exc:
        print(f"起動できません: {exc}", file=sys.stderr)
        return 2
    path = "/package" if args.kind == "package" else "/generate"
    print(json.dumps({"url": f"http://{host}:{srv.server_address[1]}{path}"}), flush=True)
    # 認証の表は OLL_SERVE_TOKENS_FILE があり、認証が有効な時だけ SIGHUP で読み直す（U569）
    reload_tokens = None
    if table and os.environ.get(tokens.FILE_ENV):
        reload_tokens = lambda: _reload_tokens(srv, audit)
    _install_reload_signal(srv, args.model_dir, reload_tokens)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
