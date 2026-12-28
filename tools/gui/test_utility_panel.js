// 学習画面の補助機能（U2805）の入力の検査の試験。gui/learn/utility_panel.js の純粋な部品を確かめる（通信と画面は使わない）。
// 確かめること: (a) 56 個の op の正常系で要求の形が既存の op の引数と合う、(b) 空の入力は 56 個すべてで拒否され画面の文言が出る、
// (c) 型や範囲の違いは errors に入り、要求は作られない、(d) 未知の op 名は拒否される、(e) 入力欄の定義と op の一覧が一致する。
'use strict';
const test = require('node:test');
const assert = require('node:assert');
const panel = require('../../gui/learn/utility_panel.js');

const ops = panel.UTILITY_OPS;
// 第十四陣の三つの op（ひな形と記録の表）は test_utility_r14.js で確かめる。この試験は既存の op だけを見る
const R14_OPS = ['utility_template_render', 'utility_template_names', 'utility_records_table'];
// 用語集の検査と校正の差分（G12）は test_utility_g12.js で確かめる
const G12_OPS = ['utility_glossary_check', 'utility_proofread_diff'];
// 対訳データの統計（H06）は test_pair_stats_panel.js で確かめる
const H06_OPS = ['utility_pair_stats'];
// 規則表の検査（W17）は test_utility_rule_table.js で確かめる
const W17_OPS = ['utility_rule_table_check'];
// 段ボール一覧と返却期限切れ（第百一陣）は下の (m) の試験で確かめる
const MR_OPS = ['utility_moving_boxes_op', 'utility_rental_due_op'];
// ごみの収集日と支払い期限の分類（第百陣）は test_utility_garbage_bill.js で確かめる
const GB_OPS = ['utility_garbage_schedule_op', 'utility_bill_due_op'];
// 予定の知らせ（U2101）と ICS 書き出し（U2104）は下の (n) の試験で確かめる
const RW_OPS = ['utility_reminder_op', 'utility_ics_export_op'];
// 利用者の保存先（U2102）と保存データの暗号化（U2107）は下の (p) の試験で確かめる
const PF_OPS = ['utility_local_profiles_op', 'utility_secure_store_op'];
// 画像から説明文（img2txt）は下の (img2txt) の試験で確かめる（学習済みモデルを要するので、正常系の表には入れない）
const IMG_OPS = ['utility_img2txt_op'];
// 文字の補助（点字 U2103・方言 U2105・手話の語順 U2106）は下の (m) の試験で確かめる
const TX_OPS = ['utility_braille_op', 'utility_dialect_op', 'utility_sign_gloss_op'];
// ふりがな・字幕の書き出し（SRT）・文献の引用形式（BibTeX）は下の (n) の試験で確かめる
const WR_OPS = ['utility_ruby_op', 'utility_srt_out_op', 'utility_bibtex_out_op'];
// 成果物の段階の操作（設計書 8〜10）は tools/gui/test_lifecycle_view.js の試験と、下の (lc) の試験で確かめる（正常系の表には入れない）
const LC_OPS = ['utility_artifact_lifecycle_op'];
// 文字・数・選択だけの六件（N303）は末尾の (n303-a)〜(n303-c) の試験で確かめる
const N303_OPS = ['utility_to_standard_op', 'utility_split_bill_op', 'utility_budget_check_op', 'utility_xml_tag_balance_op', 'utility_markdown_check_op', 'utility_vocab_size_check_op'];
// 登録済みで画面に無かった十個（N304）は末尾の (n304-a)〜(n304-c) の試験で確かめる
// 学習の分厚い検証の報告（validation_report_op）は学習画面の要求の形で別に確かめるので、正常系の表には入れない
const VR_OPS = ['utility_validation_report_op'];
// 馬の体重・仕訳・警備の交代・訪問の予定の四つ（末尾の (um-a)〜(um-d) の試験で確かめる）
const UM_OPS = ['utility_horse_weight', 'utility_journal_balance', 'utility_guard_shift', 'utility_visit_schedule'];
const N304_OPS = ['utility_bad_text', 'utility_checkpoint_keep', 'utility_image_prompt', 'utility_image_size', 'utility_label_check', 'utility_length_histogram', 'utility_paragraph_split', 'utility_proofread_priority', 'utility_search_normalize', 'utility_time_window_check'];
// 画面の無かった学習画面の op（22 個。末尾の (lo-a)〜(lo-f) の試験で確かめる）
const LO_OPS = ['train', 'evaluate', 'package_describe', 'profile_defaults', 'preset_list', 'package_run', 'auto_tune', 'artifact_list', 'artifact_delete', 'env_setup', 'profile_save', 'profile_load', 'artifact_delete_file', 'bundle_export', 'bundle_import', 'pause', 'resume', 'audit_view', 'benchmark_history_read', 'profile_export', 'profile_import', 'alternatives_text'];
// 第十陣の補助機能（19 個。末尾の (ut-a)〜(ut-d) の試験で確かめる）
const UT_OPS = ['utility_causal_check', 'utility_hw_profile', 'utility_resource_budget', 'utility_bench_summary', 'utility_iter_budget', 'utility_ngram_plan', 'utility_op_chain', 'utility_preset_hw', 'utility_logic_gate', 'utility_ternary', 'utility_hdc', 'utility_shift', 'utility_contamination', 'utility_dedupe', 'utility_distill_mix', 'utility_capacity_schedule', 'utility_budget_alloc', 'utility_entropy', 'utility_adaptive_steps'];
// 第十五陣の補助機能（8 個。末尾の (sm-a)〜(sm-e) の試験で確かめる）
const SM_OPS = ['utility_semnet_spread', 'utility_semnet_top', 'utility_tsn_compare', 'utility_tsn_plan', 'utility_grid', 'utility_combo_top', 'utility_ema', 'utility_memory_write'];
// 第十六陣の補助機能（7 個。末尾の (nx-a)〜(nx-e) の試験で確かめる）
const NX_OPS = ['utility_rule_conflicts', 'utility_weighted_neighbors', 'utility_shard_lookup', 'utility_shard_size', 'utility_stop_compare', 'utility_activation_bytes', 'utility_estimate_check'];
// 第十七陣の補助機能（8 個。末尾の (s17-a)〜(s17-c) の試験で確かめる）
const S17_OPS = ['utility_action_search', 'utility_action_combine', 'utility_score_aggregate', 'utility_retention_check', 'utility_recycle_plan', 'utility_capability_match', 'utility_usage_profile', 'utility_export_plan'];
const baseOps = ops.filter((n) => WR_OPS.indexOf(n) < 0 && TX_OPS.indexOf(n) < 0&& R14_OPS.indexOf(n) < 0 &&G12_OPS.indexOf(n) < 0 && H06_OPS.indexOf(n) < 0 && W17_OPS.indexOf(n) < 0 && MR_OPS.indexOf(n) < 0 && GB_OPS.indexOf(n) < 0 && RW_OPS.indexOf(n) < 0 && PF_OPS.indexOf(n) < 0 && IMG_OPS.indexOf(n) < 0 && LC_OPS.indexOf(n) < 0 && N303_OPS.indexOf(n) < 0 && N304_OPS.indexOf(n) < 0 && LO_OPS.indexOf(n) < 0 && VR_OPS.indexOf(n) < 0 && UM_OPS.indexOf(n) < 0 && UT_OPS.indexOf(n) < 0 && SM_OPS.indexOf(n) < 0 && NX_OPS.indexOf(n) < 0 && S17_OPS.indexOf(n) < 0);


// 12 個の op の正常系の入力（欄の値は画面と同じく文字列）と、期待する要求の形
const CASES = {
  utility_modelfile: {
    values: { gguf_path: '/m/out.gguf', system_prompt: '簡潔に', parameters: '{"temperature": 0.7}' },
    req: { gguf_path: '/m/out.gguf', system_prompt: '簡潔に', parameters: { temperature: 0.7 } },
  },
  utility_model_card_md: {
    values: { name: 'm', base_model: 'gpt2', purpose: '文の作成', data_summary: '文例', limits: '長文は不可' },
    req: { info: { name: 'm', base_model: 'gpt2', purpose: '文の作成', data_summary: '文例', limits: '長文は不可' } },
  },
  utility_lr_pick: {
    values: { candidates: '[0.001, 0.0003]', scores: '{"0.001": 0.42, "0.0003": 0.37}' },
    req: { candidates: [0.001, 0.0003], scores: { '0.001': 0.42, '0.0003': 0.37 } },
  },
  utility_stability: {
    values: { outputs: '["はい", "はい。"]', max_len_ratio: '' },
    req: { outputs: ['はい', 'はい。'] },
  },
  utility_dataset_mapping: {
    values: { action: 'recommend', task_name: '分類', input_kind: 'text', output_kind: 'label' },
    req: { action: 'recommend', task: { name: '分類', input_kind: 'text', output_kind: 'label' } },
  },
  utility_unit: { values: { value: '1', src: 'inch', dst: 'cm' }, req: { value: 1, src: 'inch', dst: 'cm' } },
  utility_wareki: {
    values: { era: '', year: '2026', month: '12', day: '14' }, req: { year: 2026, month: 12, day: 14 },
  },
  utility_terms: {
    values: { text: '今日は見れる', pairs: '[{"ban": "見れる", "prefer": "見られる"}]' },
    req: { text: '今日は見れる', pairs: [{ ban: '見れる', prefer: '見られる' }] },
  },
  utility_redact: { values: { text: '連絡先は03-1234-5678です。' }, req: { text: '連絡先は03-1234-5678です。' } },
  utility_diff: { values: { old: 'a\nb\n', new: 'a\nc\n' }, req: { old: 'a\nb\n', new: 'a\nc\n' } },
  utility_exif: { values: { data_b64: '/9j/4AAQ' }, req: { data_b64: '/9j/4AAQ' } },
  utility_timeline: { values: { mode: 'text', text: '2026年12月14日と2025/01/02' }, req: { text: '2026年12月14日と2025/01/02' } },
  utility_geojson: { values: { text: '{"type": "Point", "coordinates": [139, 35]}' }, req: { text: '{"type": "Point", "coordinates": [139, 35]}' } },
  utility_stl: { values: { text: 'solid a\nendsolid a' }, req: { text: 'solid a\nendsolid a' } },
  utility_speaker_turns: {
    values: { utterances: '[{"speaker": "A", "start": 0, "text": "こんにちは"}, {"speaker": "B", "start": 3, "text": "はい"}]' },
    req: { utterances: [{ speaker: 'A', start: 0, text: 'こんにちは' }, { speaker: 'B', start: 3, text: 'はい' }] },
  },
  utility_one_hand_order: {
    values: { actions: '[{"name": "保存", "priority": 3}, {"name": "取消", "priority": 1}]', handedness: 'left' },
    req: { actions: [{ name: '保存', priority: 3 }, { name: '取消', priority: 1 }], handedness: 'left' },
  },
  utility_annotation_layout: {
    values: { width: '800', height: '600', annotations: '[{"id": "a", "x": 10, "y": 10, "w": 100, "h": 40}]' },
    req: { width: 800, height: 600, annotations: [{ id: 'a', x: 10, y: 10, w: 100, h: 40 }] },
  },
  // 第八陣の 16 個（U3301・U3304・U3305）。要求の形は assist_ops2.py の各 *_op に合わせる
  utility_shopping: {
    values: { recipes: '[[{"name": "卵", "amount": 2, "unit": "個"}]]' },
    req: { recipes: [[{ name: '卵', amount: 2, unit: '個' }]] },
  },
  utility_flashcards_parse: { values: { text: '表,裏,メモ\nhello,こんにちは,' }, req: { text: '表,裏,メモ\nhello,こんにちは,' } },
  utility_flashcards_write: {
    values: { cards: '[{"front": "hello", "back": "こんにちは"}]' }, req: { cards: [{ front: 'hello', back: 'こんにちは' }] },
  },
  utility_deadline: {
    values: { today: '2026-12-14', deadline: '2026-12-18', holidays: '[]' },
    req: { today: '2026-12-14', deadline: '2026-12-18', holidays: [] },
  },
  utility_toc: { values: { markdown: '# A\n## B\n' }, req: { markdown: '# A\n## B\n' } },
  utility_readability: { values: { text: '今日は晴れです。' }, req: { text: '今日は晴れです。' } },
  utility_table_check: { values: { markdown: '|a|b|\n|-|-|\n|1|2|' }, req: { markdown: '|a|b|\n|-|-|\n|1|2|' } },
  utility_chunks: {
    values: { text: '一文目です。二文目です。', max_chars: '8', overlap: '2' },
    req: { text: '一文目です。二文目です。', max_chars: 8, overlap: 2 },
  },
  utility_jsonl: {
    values: { text: '{"q": "a"}', required_keys: '["q"]', max_chars: '10' },
    req: { text: '{"q": "a"}', required_keys: ['q'], max_chars: 10 },
  },
  utility_model_card: {
    values: { config: '{"name": "m1"}', metrics: '{"acc": 0.9}' },
    req: { config: { name: 'm1' }, metrics: { acc: 0.9 } },
  },
  utility_loss_trend: {
    values: { losses: '[5, 4, 3, 2]', window: '2', flat_ratio: '0.01' },
    req: { losses: [5, 4, 3, 2], window: 2, flat_ratio: 0.01 },
  },
  utility_spaced: {
    values: { prev_interval: '0', correct: 'true', streak: '0' }, req: { prev_interval: 0, correct: true, streak: 0 },
  },
  utility_preset: {
    values: { use: '文章の要約', ram_gb: '16', vram_gb: '8' }, req: { use: '文章の要約', ram_gb: 16, vram_gb: 8 },
  },
  utility_biblio_search: {
    values: { text: '@article{k1, title={Deep}}', query: 'deep', field: 'title' },
    req: { text: '@article{k1, title={Deep}}', query: 'deep', field: 'title' },
  },
  utility_biblio_format: {
    values: { title: '題名', authors: '["山田"]', year: '2020', venue: '誌' },
    req: { item: { title: '題名', authors: ['山田'], year: 2020, venue: '誌' } },
  },
  utility_code_check: { values: { text: '4006381333931' }, req: { text: '4006381333931' } },
  utility_barcode: {
    values: { bits: JSON.stringify([1,0,1,0,0,0,1,1,0,1,0,1,0,0,1,1,1,0,1,0,1,1,1,1,0,1,1,1,1,0,1,0,0,0,1,0,0,1,0,1,1,0,0,1,1,0,1,0,1,0,1,0,0,0,0,1,0,1,0,0,0,0,1,0,1,0,0,0,0,1,0,1,1,1,0,1,0,0,1,0,0,0,0,1,0,1,1,0,0,1,1,0,1,0,1]) },
    req: { bits: [1,0,1,0,0,0,1,1,0,1,0,1,0,0,1,1,1,0,1,0,1,1,1,1,0,1,1,1,1,0,1,0,0,0,1,0,0,1,0,1,1,0,0,1,1,0,1,0,1,0,1,0,0,0,0,1,0,1,0,0,0,0,1,0,1,0,0,0,0,1,0,1,1,1,0,1,0,0,1,0,0,0,0,1,0,1,1,0,0,1,1,0,1,0,1] },
  },
  utility_transpose: { values: { text: 'CDEF', semitones: '2' }, req: { text: 'CDEF', semitones: 2 } },
  utility_captions: {
    values: { sentences: '["ab", "cdef"]', total_seconds: '6', max_chars: '10' },
    req: { sentences: ['ab', 'cdef'], total_seconds: 6, max_chars: 10 },
  },
  // 第十陣の 8 個（U3514）。要求の形は core/cmd/mods/train/ の各モジュールの関数の引数名に合わせる
  utility_musicxml_read: { values: { xml_text: '<score-partwise/>' }, req: { xml_text: '<score-partwise/>' } },
  utility_crossref_query: {
    values: { title: ' 小さな学習 ', author: '', rows: '5' }, req: { title: '小さな学習', author: '', rows: 5 },
  },
  utility_barcode_scan: { values: { gray: '[[255, 0], [0, 255]]' }, req: { gray: [[255, 0], [0, 255]] } },
  utility_moe_gguf_plan: { values: { layer: '0', expert_count: '8' }, req: { layer: 0, expert_count: 8 } },
  utility_interp_pipeline: { values: { segments: '["a", "b"]' }, req: { segments: ['a', 'b'] } },
  utility_choreo_steps: { values: { text: '1 2 3 4 ターン' }, req: { text: '1 2 3 4 ターン' } },
  utility_musicxml_to_abc: {
    values: { notes: '[{"step": "C", "alter": 0, "octave": 4, "duration": 1, "rest": false}]' },
    req: { notes: [{ step: 'C', alter: 0, octave: 4, duration: 1, rest: false }] },
  },
  utility_crossref_to_bibtex: {
    values: { item: '{"title": "小さな学習", "year": 2026}' }, req: { item: { title: '小さな学習', year: 2026 } },
  },
  // 第十一陣・第十二陣の 17 個（U3601〜U3617）。要求の形は core/cmd/mods/train/assist_ops3.py・assist_ops4.py の引数の名前に合わせる
  utility_win_record: {
    values: { results: '["win", "loss", "draw"]' }, req: { results: ['win', 'loss', 'draw'] },
  },
  utility_wind: { values: { deg: '90', ms: '5' }, req: { deg: 90, ms: 5 } },
  utility_attendance: {
    values: { records: '{"A": ["o", "x"]}' }, req: { records: { A: ['o', 'x'] } },
  },
  utility_period_span: {
    values: { start: ' 2024-01-05 ', end: '2024-03-01' }, req: { start: '2024-01-05', end: '2024-03-01' },
  },
  utility_setlist: { values: { songs: '[["夏の歌", "夏", 3]]' }, req: { songs: [['夏の歌', '夏', 3]] } },
  utility_serial: {
    values: { items: '["A-0001", "A-0002"]', width: '4' }, req: { items: ['A-0001', 'A-0002'], width: 4 },
  },
  utility_yield: { values: { items: '[[100, 80], [50, 40]]' }, req: { items: [[100, 80], [50, 40]] } },
  utility_sport_pace: {
    values: { rows: '[{"date": "2026-01-05", "event": "走", "minutes": 10, "meters": 1000}]' },
    req: { rows: [{ date: '2026-01-05', event: '走', minutes: 10, meters: 1000 }] },
  },
  utility_repair_log: {
    values: { rows: '[{"date": "2026-01-01", "target": "機械", "content": "修理", "cost": 1000}]', as_of: '2026-01-15' },
    req: { rows: [{ date: '2026-01-01', target: '機械', content: '修理', cost: 1000 }], as_of: '2026-01-15' },
  },
  utility_reading_list: {
    values: { text: '書名,著者\n本A,山田\n' }, req: { text: '書名,著者\n本A,山田\n' },
  },
  utility_frame_size: {
    values: { work_w_mm: '200', work_h_mm: '100', mat_mm: '10', face_mm: '5', bar_mm: '1000', kerf_mm: '0' },
    req: { work_w_mm: 200, work_h_mm: 100, mat_mm: 10, face_mm: 5, bar_mm: 1000, kerf_mm: 0 },
  },
  utility_observation_log: {
    values: { rows: '[["2026-01-01", "鳥", "晴"]]', targets: '["鳥"]' },
    req: { rows: [['2026-01-01', '鳥', '晴']], targets: ['鳥'] },
  },
  utility_proof_log: {
    values: { rows: '[[1, "誤字", "open"]]' }, req: { rows: [[1, '誤字', 'open']] },
  },
  utility_process_log: { values: { rows: '[["設計", 30]]' }, req: { rows: [['設計', 30]] } },
  utility_reorder_list: { values: { rows: '[["ねじ", 3, 10, 5]]' }, req: { rows: [['ねじ', 3, 10, 5]] } },
  utility_sales_period: {
    values: { rows: '[["2026-01-02", "本店", 100]]', current: '["2026-01-01", "2026-01-31"]', previous: '["2025-12-01", "2025-12-31"]' },
    req: { rows: [['2026-01-02', '本店', 100]], current: ['2026-01-01', '2026-01-31'], previous: ['2025-12-01', '2025-12-31'] },
  },
  utility_order_slip: {
    values: { rows: '[["A1", "2026-01-02", "りんご", 2]]' }, req: { rows: [['A1', '2026-01-02', 'りんご', 2]] },
  },
  // 第十四陣の四つ（U4001・U4002）。要求の形は core/cmd/mods/train/assist_ops6.py の引数の名前に合わせる
  utility_text_chunks: {
    values: { files: '[{"name": "a.txt", "text": "本文"}]', max_chars: '500', overlap: '50' },
    req: { files: [{ name: 'a.txt', text: '本文' }], max_chars: 500, overlap: 50 },
  },
  utility_code_records: {
    values: { files: '[{"path": "main.py", "text": "print(1)"}]' }, req: { files: [{ path: 'main.py', text: 'print(1)' }] },
  },
  utility_rule_pairs: {
    values: { rules: '[{"rule": "丁寧語にする", "examples": [{"input": "行く", "output": "行きます"}]}]' },
    req: { rules: [{ rule: '丁寧語にする', examples: [{ input: '行く', output: '行きます' }] }] },
  },
  utility_translation_check: {
    values: { lines: '{"src": "猫", "dst": "cat"}\n' }, req: { lines: ['{"src": "猫", "dst": "cat"}'] },
  },
  utility_batch_fit_op: {
    values: { free_bytes: '8589934592', bytes_per_sample: '4194304', reserve_bytes: '' },
    req: { free_bytes: 8589934592, bytes_per_sample: 4194304 },
  },
  utility_bracket_balance_op: {
    values: { text: '(a[b]{c})' }, req: { text: '(a[b]{c})' },
  },
  utility_char_split_op: {
    values: { text: '猫ab', mode: 'split' }, req: { text: '猫ab', mode: 'split' },
  },
  utility_classify_char_op: {
    values: { ch: '猫' }, req: { ch: '猫' },
  },
  utility_close_brackets_suffix_op: {
    values: { text: 'f(a, [1, 2' }, req: { text: 'f(a, [1, 2' },
  },
  utility_code_comment_strip_op: {
    values: { language: 'python', text: 'x = 1  # 注釈' }, req: { text: 'x = 1  # 注釈', language: 'python' },
  },
  utility_code_token_split_op: {
    values: { text: 'total = count + 1' }, req: { text: 'total = count + 1' },
  },
  utility_csv_column_consistency_op: {
    values: { text: '名前,年齢\n太郎,20', delimiter: '' }, req: { text: '名前,年齢\n太郎,20' },
  },
  utility_date_format_ja_op: {
    values: { year: '2026', month: '12', day: '14' }, req: { year: 2026, month: 12, day: 14 },
  },
  utility_dms_to_decimal_op: {
    values: { degrees: '35', minutes: '40', seconds: '12.5', hemisphere: 'N' },
    req: { degrees: 35, minutes: 40, seconds: 12.5, hemisphere: 'N' },
  },
  utility_eta_op: {
    values: { done_steps: '30', total_steps: '100', elapsed_s: '120' },
    req: { done_steps: 30, total_steps: 100, elapsed_s: 120 },
  },
  utility_export_filename_op: {
    values: { model: 'my-model', version: 'v1' }, req: { model: 'my-model', version: 'v1' },
  },
};

// 空の入力の検査で使う値（欄がすべて空の時の画面の値）
const EMPTY = {};

// 型や範囲の誤りの例（op ごとに、誤った欄の名前と入力）
const BAD = [
  ['utility_unit', { value: 'abc', src: 'inch', dst: 'cm' }, 'value'],
  ['utility_unit', { value: '1', src: '  ', dst: 'cm' }, 'src'],
  ['utility_wareki', { era: '', year: '2026', month: '1.5', day: '14' }, 'month'],
  ['utility_wareki', { era: '令和', year: 'abc', month: '5', day: '1' }, 'year'],
  ['utility_terms', { text: '本文', pairs: 'not json' }, 'pairs'],
  ['utility_terms', { text: '本文', pairs: '[{"ban": "見れる"}]' }, 'pairs'],
  ['utility_redact', { text: '   \n  ' }, 'text'],
  ['utility_diff', { old: 'a', new: '' }, 'new'],
  ['utility_exif', { data_b64: 'abc' }, 'data_b64'],
  ['utility_timeline', { mode: 'events', events: '[{"date": "2026-02-30", "text": "x"}]' }, 'events'],
  ['utility_timeline', { mode: 'other', text: 'x' }, 'mode'],
  ['utility_geojson', { text: '  ' }, 'text'],
  ['utility_stl', { text: '' }, 'text'],
  ['utility_speaker_turns', { utterances: '[{"speaker": "A", "start": -1, "text": "x"}]' }, 'utterances'],
  ['utility_speaker_turns', { utterances: '[{"speaker": "A", "start": 5, "text": "x"}, {"speaker": "B", "start": 2, "text": "y"}]' }, 'utterances'],
  ['utility_one_hand_order', { actions: '[{"name": "保存", "priority": 1}]', handedness: 'up' }, 'handedness'],
  ['utility_one_hand_order', { actions: '[{"name": "保存", "priority": 1.5}]', handedness: 'right' }, 'actions'],
  ['utility_annotation_layout', { width: '0', height: '600', annotations: '[{"id": "a", "x": 1, "y": 1, "w": 1, "h": 1}]' }, 'width'],
  ['utility_annotation_layout', { width: '800', height: '600', annotations: '[{"id": "a", "x": 1, "y": 1, "w": 1, "h": 1}, {"id": "a", "x": 2, "y": 2, "w": 1, "h": 1}]' }, 'annotations'],
  // 第八陣の 16 個の型違いと範囲の誤り（assist_ops2.py の InputError に対応する画面の検査）
  ['utility_shopping', { recipes: '[["x"]]' }, 'recipes'],
  ['utility_flashcards_write', { cards: '[{"front": 1, "back": "b"}]' }, 'cards'],
  ['utility_deadline', { today: '2026-02-30', deadline: '2026-12-18', holidays: '[]' }, 'today'],
  ['utility_deadline', { today: '2026-12-14', deadline: '2026-12-18', holidays: '{}' }, 'holidays'],
  ['utility_toc', { markdown: '  ' }, 'markdown'],
  ['utility_readability', { text: '' }, 'text'],
  ['utility_table_check', { markdown: '' }, 'markdown'],
  ['utility_chunks', { text: 'a', max_chars: '8', overlap: '8' }, 'overlap'],
  // U3310〜U3312 の三つ（assist_ops2.py の InputError に対応する画面の検査）
  ['utility_barcode', { bits: '' }, 'bits'],
  ['utility_barcode', { bits: '[1, 2, 0]' }, 'bits'],
  ['utility_barcode', { bits: '{"a": 1}' }, 'bits'],
  ['utility_transpose', { text: '', semitones: '2' }, 'text'],
  ['utility_transpose', { text: 'CDEF', semitones: '25' }, 'semitones'],
  ['utility_transpose', { text: 'CDEF', semitones: '1.5' }, 'semitones'],
  ['utility_captions', { sentences: '["ab", 1]', total_seconds: '6', max_chars: '10' }, 'sentences'],
  ['utility_captions', { sentences: '["ab"]', total_seconds: '0', max_chars: '10' }, 'total_seconds'],
  ['utility_captions', { sentences: '["ab"]', total_seconds: '6', max_chars: '0' }, 'max_chars'],
  ['utility_chunks', { text: 'a', max_chars: '0', overlap: '0' }, 'max_chars'],
  ['utility_jsonl', { text: '{}', required_keys: '[1]', max_chars: '10' }, 'required_keys'],
  ['utility_jsonl', { text: '{}', required_keys: '["q"]', max_chars: 'x' }, 'max_chars'],
  ['utility_model_card', { config: '{"base": "x"}', metrics: '{"acc": 0.9}' }, 'config'],
  ['utility_model_card', { config: '{"name": "m"}', metrics: '{"acc": "x"}' }, 'metrics'],
  ['utility_model_card', { config: '[1]', metrics: '{}' }, 'config'],
  ['utility_loss_trend', { losses: '[1, "x"]', window: '2', flat_ratio: '0.1' }, 'losses'],
  ['utility_loss_trend', { losses: '[1, 2]', window: '0', flat_ratio: '0.1' }, 'window'],
  ['utility_loss_trend', { losses: '[1, 2]', window: '2', flat_ratio: '0' }, 'flat_ratio'],
  ['utility_spaced', { prev_interval: '-1', correct: 'true', streak: '0' }, 'prev_interval'],
  ['utility_spaced', { prev_interval: '0', correct: 'maybe', streak: '0' }, 'correct'],
  ['utility_preset', { use: '  ', ram_gb: '16', vram_gb: '8' }, 'use'],
  ['utility_preset', { use: '要約', ram_gb: '-1', vram_gb: '8' }, 'ram_gb'],
  ['utility_biblio_search', { text: 'x', query: '  ', field: 'title' }, 'query'],
  ['utility_biblio_search', { text: 'x', query: 'a', field: 'isbn' }, 'field'],
  ['utility_biblio_format', { title: '', authors: '[]', year: '2020' }, 'title'],
  ['utility_biblio_format', { title: 't', authors: '[1]', year: '2020' }, 'authors'],
  ['utility_biblio_format', { title: 't', authors: '[]', year: '20' }, 'year'],
  ['utility_code_check', { text: '' }, 'text'],
];

test('(a) 64 個の op の正常系は既存の op の引数の形で要求を作る', () => {
  // 件数の固定ではなく、既存の op が一覧に含まれることを確かめる
  for (const name of baseOps) {
    assert.ok(ops.indexOf(name) >= 0, `${name} は UTILITY_OPS にある`);
  }
  for (const name of baseOps) {
    const c = CASES[name];
    assert.ok(c, `正常系の入力がある: ${name}`);
    const chk = panel.validateUtility(name, c.values);
    assert.strictEqual(chk.ok, true, `${name} は通る: ${JSON.stringify(chk.errors)}`);
    assert.deepStrictEqual(chk.errors, {});
    assert.deepStrictEqual(chk.req, c.req, `${name} の要求`);
  }
});

test('(a) 和暦の元号ありは「元」の年を文字のまま送る', () => {
  const chk = panel.validateUtility('utility_wareki', { era: '令和', year: '元', month: '5', day: '1' });
  assert.strictEqual(chk.ok, true);
  assert.deepStrictEqual(chk.req, { era: '令和', year: '元', month: 5, day: 1 });
});

test('(a) 本文は前後の空白や改行を消さずに送る', () => {
  const chk = panel.validateUtility('utility_diff', { old: '\n a \n', new: 'b' });
  assert.strictEqual(chk.req.old, '\n a \n');
});

test('(b) 空の入力は 64 個すべてで拒否され、画面の文言が errors に入る', () => {
  for (const name of baseOps) {
    const chk = panel.validateUtility(name, EMPTY);
    assert.strictEqual(chk.ok, false, `${name} は空を拒否する`);
    assert.deepStrictEqual(chk.req, {}, `${name} は要求を作らない`);
    const keys = Object.keys(chk.errors);
    assert.ok(keys.length > 0, `${name} に errors がある`);
    for (const k of keys) {
      assert.strictEqual(typeof chk.errors[k], 'string');
      assert.ok(chk.errors[k].length > 0, `${name}.${k} の文言が空でない`);
    }
  }
});

test('(b) 空白だけの本文も空として拒否する', () => {
  const chk = panel.validateUtility('utility_redact', { text: '   ' });
  assert.strictEqual(chk.ok, false);
  assert.ok(chk.errors.text.indexOf('入力してください') >= 0);
});

test('(c) 型や範囲の誤りは errors に入り、要求は作られない', () => {
  for (const [name, values, field] of BAD) {
    const chk = panel.validateUtility(name, values);
    assert.strictEqual(chk.ok, false, `${name}: ${field} の誤りを拒否する`);
    assert.ok(Object.prototype.hasOwnProperty.call(chk.errors, field), `${name} の errors に ${field} がある: ${JSON.stringify(chk.errors)}`);
    assert.deepStrictEqual(chk.req, {});
  }
});

test('(d) 未知の op 名は拒否される', () => {
  const chk = panel.validateUtility('utility_nope', CASES.utility_unit.values);
  assert.strictEqual(chk.ok, false);
  assert.deepStrictEqual(chk.req, {});
  assert.ok(chk.errors.op);
  assert.strictEqual(panel.validateUtility('', {}).ok, false);
  assert.strictEqual(panel.validateUtility('__proto__', {}).ok, false);
});

test('(n) ふりがな・字幕の書き出し（SRT）・文献の引用形式（BibTeX）: 正常系の要求の形、型違いと空の拒否、欄の定義との一致', () => {
  // 正常系: 本文・区間の列・文献の列がそのまま要求に入る
  const ruby = panel.validateUtility('utility_ruby_op', { text: '漢字(かんじ)' });
  assert.strictEqual(ruby.ok, true, JSON.stringify(ruby.errors));
  assert.deepStrictEqual(ruby.req, { text: '漢字(かんじ)' });
  const cues = [{ start: 0, end: 1.5, text: 'こんにちは' }];
  const srt = panel.validateUtility('utility_srt_out_op', { cues: JSON.stringify(cues) });
  assert.strictEqual(srt.ok, true, JSON.stringify(srt.errors));
  assert.deepStrictEqual(srt.req, { cues });
  const entries = [{ key: 'tomiya2026', type: 'article', title: '題名', year: 2026, authors: ['著者'] }];
  const bib = panel.validateUtility('utility_bibtex_out_op', { entries: JSON.stringify(entries) });
  assert.strictEqual(bib.ok, true, JSON.stringify(bib.errors));
  assert.deepStrictEqual(bib.req, { entries });
  // 空の入力と型違いは errors に入り、要求は作られない
  const noText = panel.validateUtility('utility_ruby_op', { text: '' });
  assert.strictEqual(noText.ok, false);
  assert.ok(noText.errors.text);
  const badCues = panel.validateUtility('utility_srt_out_op', { cues: '[1]' });
  assert.strictEqual(badCues.ok, false);
  assert.ok(badCues.errors.cues);
  const emptyCues = panel.validateUtility('utility_srt_out_op', { cues: '' });
  assert.strictEqual(emptyCues.ok, false);
  assert.ok(emptyCues.errors.cues);
  const badEntries = panel.validateUtility('utility_bibtex_out_op', { entries: '["a"]' });
  assert.strictEqual(badEntries.ok, false);
  assert.ok(badEntries.errors.entries);
  // 欄の定義と文言が三つの op にそろっていて、一覧に入っている
  for (const name of WR_OPS) {
    assert.ok(Array.isArray(panel.UTILITY_FIELDS[name]) && panel.UTILITY_FIELDS[name].length > 0, `${name} に欄がある`);
    assert.ok(typeof panel.UTILITY_TITLES[name] === 'string' && panel.UTILITY_TITLES[name].length > 0, `${name} に文言がある`);
    assert.ok(ops.indexOf(name) >= 0, `${name} が op の一覧にある`);
  }
});

test('(e) 入力欄の定義は 64 個の op をすべて持ち、要求の項目と欄の名前が対応する', () => {
  // 欄の定義は一覧の op を全て持つ（件数の固定ではなく包含で確かめる）
  for (const name of ops) {
    assert.ok(Object.prototype.hasOwnProperty.call(panel.UTILITY_FIELDS, name), `${name} に欄の定義がある`);
  }
  for (const name of baseOps) {
    const keys = panel.UTILITY_FIELDS[name].map((f) => f.key);
    assert.ok(keys.length > 0, `${name} に欄がある`);
    for (const k of Object.keys(CASES[name].values)) {
      assert.ok(keys.indexOf(k) >= 0, `${name} の欄に ${k} がある`);
    }
  }
  assert.strictEqual(panel.labelOf('utility_unit', 'value'), '値');
});

test('(f) 発言の区間の表示: 空の区間の列は空の行の列になる', () => {
  assert.deepStrictEqual(panel.speakerTurnRows({ turns: [] }), []);
});

test('(g) 発言の区間の表示: 区間が一件なら、話者・開始・終了・本文の一行になる', () => {
  assert.deepStrictEqual(
    panel.speakerTurnRows({ turns: [{ speaker: 'A', start: 0, end: 3, text: 'こんにちは' }] }),
    [['A', '0', '3', 'こんにちは']],
  );
  assert.deepStrictEqual(panel.speakerTurnRow({ speaker: 'B', start: 2.5, end: 4, text: '' }), ['B', '2.5', '4', '']);
});

test('(h) 発言の区間の表示: 通常の例では話者と本文が空でない文字列になる', () => {
  const rows = panel.speakerTurnRows({
    turns: [
      { speaker: 'A', start: 0, end: 3, text: 'こんにちは' },
      { speaker: 'B', start: 3, end: 7.5, text: 'はい、よろしくお願いします' },
    ],
  });
  assert.strictEqual(rows.length, 2);
  for (const row of rows) {
    assert.strictEqual(row.length, 4);
    assert.ok(row.every((c) => typeof c === 'string'));
    assert.ok(row[0] !== '' && row[3] !== '', `話者と本文が空でない: ${JSON.stringify(row)}`);
  }
  assert.deepStrictEqual(rows[1], ['B', '3', '7.5', 'はい、よろしくお願いします']);
});

test('(i) 発言の区間の表示: 区間の形でない結果は null になり、表にしない', () => {
  assert.strictEqual(panel.speakerTurnRows({ value: 1 }), null);
  assert.strictEqual(panel.speakerTurnRows({ turns: 'x' }), null);
  assert.strictEqual(panel.speakerTurnRows(null), null);
  assert.strictEqual(panel.speakerTurnRows(undefined), null);
});

// 試験用の最小の文書（要素は子の一覧と textContent だけを持つ。HTML は解釈しない）
function fakeDoc() {
  return {
    createElement(tag) {
      const el = { tagName: tag, children: [], text: '' };
      el.appendChild = (c) => { el.children.push(c); return c; };
      Object.defineProperty(el, 'textContent', {
        get() { return el.text; },
        set(v) { el.text = v; if (v === '') { el.children = []; } },
      });
      return el;
    },
  };
}

test('(j) 結果の表示: 表の形の結果は見出しと行の数が正しい表になる', () => {
  const doc = fakeDoc();
  const box = doc.createElement('div');
  const payload = [
    { name: 'a', n: 1 },
    { name: 'b', n: null },
    { name: '<img src=x>', n: true },
  ];
  assert.strictEqual(panel.renderResultTable(doc, box, payload), true);
  assert.strictEqual(box.children.length, 1, '箱の中の表は 1 つ');
  const table = box.children[0];
  assert.strictEqual(table.tagName, 'table');
  const [thead, tbody] = table.children;
  assert.deepStrictEqual(thead.children[0].children.map((th) => th.textContent), ['name', 'n']);
  assert.strictEqual(tbody.children.length, 3, '行数は結果の件数と同じ');
  assert.deepStrictEqual(tbody.children[1].children.map((td) => td.textContent), ['b', '']);
  assert.deepStrictEqual(tbody.children[2].children.map((td) => td.textContent), ['<img src=x>', 'true']);
});

test('(k) 結果の表示: 表の形でない結果では表が空のままになる', () => {
  const doc = fakeDoc();
  const box = doc.createElement('div');
  const notTables = [{ turns: [] }, [], [1, 2], [{ a: { b: 1 } }], null, 'text'];
  for (const payload of notTables) {
    assert.strictEqual(panel.renderResultTable(doc, box, payload), false, JSON.stringify(payload));
    assert.strictEqual(box.children.length, 0, `表が出ない: ${JSON.stringify(payload)}`);
    assert.strictEqual(box.textContent, '');
  }
});

test('(m) 段ボール一覧と返却期限切れ: 正常系の要求の形、型違い・欠落の拒否、欄の定義との一致', () => {
  // 正常系: 行と貸し出しの列はそのまま要求に入り、今日の日付は文字列のまま入る
  const boxes = [{ box: 'B1', room: '寝室', contents: '服' }];
  const okBoxes = panel.validateUtility('utility_moving_boxes_op', { rows: JSON.stringify(boxes) });
  assert.strictEqual(okBoxes.ok, true, JSON.stringify(okBoxes.errors));
  assert.deepStrictEqual(okBoxes.req, { rows: boxes });
  const loans = [{ item: 'ドリル', lent_on: '2026-01-01', days: 10 }];
  const okLoans = panel.validateUtility('utility_rental_due_op', { loans: JSON.stringify(loans), today: '2026-02-01' });
  assert.strictEqual(okLoans.ok, true, JSON.stringify(okLoans.errors));
  assert.deepStrictEqual(okLoans.req, { loans, today: '2026-02-01' });
  // 空の入力と型違いは errors に入り、要求は作られない
  const emptyBoxes = panel.validateUtility('utility_moving_boxes_op', { rows: '' });
  assert.strictEqual(emptyBoxes.ok, false);
  assert.ok(emptyBoxes.errors.rows && emptyBoxes.errors.rows.length > 0);
  const badBoxes = panel.validateUtility('utility_moving_boxes_op', { rows: '["B1"]' });
  assert.strictEqual(badBoxes.ok, false);
  assert.ok(badBoxes.errors.rows);
  const badLoans = panel.validateUtility('utility_rental_due_op', { loans: '[1]', today: '2026-02-01' });
  assert.strictEqual(badLoans.ok, false);
  assert.ok(badLoans.errors.loans);
  const noToday = panel.validateUtility('utility_rental_due_op', { loans: JSON.stringify(loans), today: '' });
  assert.strictEqual(noToday.ok, false);
  assert.ok(noToday.errors.today);
  // 欄の定義と文言が二つの op にそろっている
  for (const name of MR_OPS) {
    assert.ok(Array.isArray(panel.UTILITY_FIELDS[name]) && panel.UTILITY_FIELDS[name].length > 0, `${name} に欄がある`);
    assert.ok(typeof panel.UTILITY_TITLES[name] === 'string' && panel.UTILITY_TITLES[name].length > 0, `${name} に文言がある`);
    assert.ok(ops.indexOf(name) >= 0, `${name} が op の一覧にある`);
  }
});

test('(n) 予定の知らせと ICS 書き出し: 正常系の要求の形、誤りの拒否、欄の定義との一致', () => {
  // 正常系: add は日時と文言を、due は今の時刻を、list_all は保存先だけを要求に入れる
  const path = '/p/r.json';
  const okAdd = panel.validateUtility('utility_reminder_op', { action: 'add', path, at: '2026-12-24T09:00:00', text: '資源ごみ' });
  assert.strictEqual(okAdd.ok, true, JSON.stringify(okAdd.errors));
  assert.deepStrictEqual(okAdd.req, { action: 'add', path, at: '2026-12-24T09:00:00', text: '資源ごみ' });
  const okDue = panel.validateUtility('utility_reminder_op', { action: 'due', path, now: '2026-12-24T09:30:00' });
  assert.strictEqual(okDue.ok, true, JSON.stringify(okDue.errors));
  assert.deepStrictEqual(okDue.req, { action: 'due', path, now: '2026-12-24T09:30:00' });
  const okList = panel.validateUtility('utility_reminder_op', { action: 'list_all', path });
  assert.strictEqual(okList.ok, true, JSON.stringify(okList.errors));
  assert.deepStrictEqual(okList.req, { action: 'list_all', path });
  // 誤り: 操作の名前・保存先・日時・文言・今の時刻は errors に入り、要求は作られない
  const badAction = panel.validateUtility('utility_reminder_op', { action: 'remove', path });
  assert.strictEqual(badAction.ok, false);
  assert.ok(badAction.errors.action);
  const noPath = panel.validateUtility('utility_reminder_op', { action: 'list_all', path: '' });
  assert.strictEqual(noPath.ok, false);
  assert.ok(noPath.errors.path);
  const badAt = panel.validateUtility('utility_reminder_op', { action: 'add', path, at: '2026-13-01', text: '資源ごみ' });
  assert.strictEqual(badAt.ok, false);
  assert.ok(badAt.errors.at);
  const noText = panel.validateUtility('utility_reminder_op', { action: 'add', path, at: '2026-12-24T09:00:00', text: '' });
  assert.strictEqual(noText.ok, false);
  assert.ok(noText.errors.text);
  const noNow = panel.validateUtility('utility_reminder_op', { action: 'due', path, now: '' });
  assert.strictEqual(noNow.ok, false);
  assert.ok(noNow.errors.now);
  const emptyReminder = panel.validateUtility('utility_reminder_op', {});
  assert.strictEqual(emptyReminder.ok, false);
  // 正常系: ICS は予定の一覧と今の時刻を要求に入れる
  const items = [{ at: '2026-12-24T09:00:00', text: '資源ごみ' }];
  const okIcs = panel.validateUtility('utility_ics_export_op', { items: JSON.stringify(items), now: '2026-12-24T09:30:00' });
  assert.strictEqual(okIcs.ok, true, JSON.stringify(okIcs.errors));
  assert.deepStrictEqual(okIcs.req, { items, now: '2026-12-24T09:30:00' });
  // 誤り: 予定の形・今の時刻・空の入力は errors に入る
  const badItems = panel.validateUtility('utility_ics_export_op', { items: '[1]', now: '2026-12-24T09:30:00' });
  assert.strictEqual(badItems.ok, false);
  assert.ok(badItems.errors.items);
  const emptyIcs = panel.validateUtility('utility_ics_export_op', { items: '', now: '' });
  assert.strictEqual(emptyIcs.ok, false);
  assert.ok(emptyIcs.errors.items && emptyIcs.errors.now);
  // 欄の定義と文言が二つの op にそろっている
  for (const name of RW_OPS) {
    assert.ok(Array.isArray(panel.UTILITY_FIELDS[name]) && panel.UTILITY_FIELDS[name].length > 0, `${name} に欄がある`);
    assert.ok(typeof panel.UTILITY_TITLES[name] === 'string' && panel.UTILITY_TITLES[name].length > 0, `${name} に文言がある`);
    assert.ok(ops.indexOf(name) >= 0, `${name} が op の一覧にある`);
  }
});

test('(l) 結果の表示: 表の形でない結果が来たら、前の表は消えて空になる', () => {
  const doc = fakeDoc();
  const box = doc.createElement('div');
  assert.strictEqual(panel.renderResultTable(doc, box, [{ x: 1 }]), true);
  assert.strictEqual(box.children.length, 1);
  assert.strictEqual(panel.renderResultTable(doc, box, { value: 1 }), false);
  assert.strictEqual(box.children.length, 0, '前の表は残らない');
});

test('(m) 文字の補助（点字・方言・手話の語順）: 一覧・欄・文言がそろい、要求が作られ、誤りは errors に入る', () => {
  const TEXT_OPS = ['utility_braille_op', 'utility_dialect_op', 'utility_sign_gloss_op'];
  for (const name of TEXT_OPS) {
    assert.ok(ops.indexOf(name) >= 0, `${name} が op の一覧にある`);
    assert.ok(Array.isArray(panel.UTILITY_FIELDS[name]) && panel.UTILITY_FIELDS[name].length > 0, `${name} に欄がある`);
    assert.ok(typeof panel.UTILITY_TITLES[name] === 'string' && panel.UTILITY_TITLES[name].length > 0, `${name} に文言がある`);
  }
  // 点字と手話の語順は text だけを受ける
  const braille = panel.validateUtility('utility_braille_op', { text: 'あいう 12' });
  assert.strictEqual(braille.ok, true);
  assert.deepStrictEqual(braille.req, { text: 'あいう 12' });
  const signGloss = panel.validateUtility('utility_sign_gloss_op', { text: 'こんにちは 私 行く' });
  assert.strictEqual(signGloss.ok, true);
  assert.deepStrictEqual(signGloss.req, { text: 'こんにちは 私 行く' });
  const emptyBraille = panel.validateUtility('utility_braille_op', { text: '' });
  assert.strictEqual(emptyBraille.ok, false);
  assert.ok(emptyBraille.errors.text);
  // 方言は文字列・地域・向きをそろえて要求にする
  const dialect = panel.validateUtility('utility_dialect_op', { text: 'ありがとう', region: 'kansai', direction: 'to_dialect' });
  assert.strictEqual(dialect.ok, true);
  assert.deepStrictEqual(dialect.req, { text: 'ありがとう', region: 'kansai', direction: 'to_dialect' });
  // 地域や向きが一覧にない時は、その欄に誤りを入れる
  const badRegion = panel.validateUtility('utility_dialect_op', { text: 'ありがとう', region: 'osaka', direction: 'to_dialect' });
  assert.strictEqual(badRegion.ok, false);
  assert.ok(badRegion.errors.region);
  const badDirection = panel.validateUtility('utility_dialect_op', { text: 'ありがとう', region: 'kansai', direction: 'both' });
  assert.strictEqual(badDirection.ok, false);
  assert.ok(badDirection.errors.direction);
});

// 利用者の保存先（U2102）と保存データの暗号化（U2107）: 正常系の要求の形、欠落・型違い・未対応の操作の拒否、文言（パスワードを文言に含めない）
test('(img2txt) 画像から説明文: 正常系の要求の形、画素・上限・空の欄の拒否、欄の定義との一致', () => {
  const grid = [[0, 0, 0, 0], [0, 255, 255, 0], [0, 255, 255, 0], [0, 0, 0, 0]];
  // 正常系: モデルのフォルダ・画素の二次元配列・最大の長さが要求に入る（呼び出しは wire 側の検査と関数に任せる）
  const good = panel.validateUtility('utility_img2txt_op', { model_dir: ' /models/img2txt ', pixels: JSON.stringify(grid), max_new_tokens: '40' });
  assert.strictEqual(good.ok, true, JSON.stringify(good.errors));
  assert.deepStrictEqual(good.req, { model_dir: '/models/img2txt', pixels: grid, max_new_tokens: 40 });
  // 空の入力は三つとも拒否され、要求は作られない
  const empty = panel.validateUtility('utility_img2txt_op', EMPTY);
  assert.strictEqual(empty.ok, false);
  assert.deepStrictEqual(empty.req, {});
  assert.ok(empty.errors.model_dir && empty.errors.pixels && empty.errors.max_new_tokens);
  // 画素の範囲外・行の長さの違い・4 の倍数でない大きさは pixels に入る
  const outRange = panel.validateUtility('utility_img2txt_op', { model_dir: '/m', pixels: '[[256,0,0,0],[0,0,0,0],[0,0,0,0],[0,0,0,0]]', max_new_tokens: '4' });
  assert.ok(outRange.errors.pixels);
  const ragged = panel.validateUtility('utility_img2txt_op', { model_dir: '/m', pixels: '[[0,0,0,0],[0,0,0]]', max_new_tokens: '4' });
  assert.ok(ragged.errors.pixels);
  const odd = panel.validateUtility('utility_img2txt_op', { model_dir: '/m', pixels: '[[0,0,0],[0,0,0],[0,0,0]]', max_new_tokens: '4' });
  assert.ok(odd.errors.pixels);
  // 文字の画素や一覧でない JSON は拒否する
  const text = panel.validateUtility('utility_img2txt_op', { model_dir: '/m', pixels: '"abc"', max_new_tokens: '4' });
  assert.ok(text.errors.pixels);
  // 上限は 1 以上の整数。0・小数・空は拒否する
  const zero = panel.validateUtility('utility_img2txt_op', { model_dir: '/m', pixels: JSON.stringify(grid), max_new_tokens: '0' });
  assert.ok(zero.errors.max_new_tokens);
  const frac = panel.validateUtility('utility_img2txt_op', { model_dir: '/m', pixels: JSON.stringify(grid), max_new_tokens: '1.5' });
  assert.ok(frac.errors.max_new_tokens);
  // 空白だけのモデルのフォルダは拒否する
  const blank = panel.validateUtility('utility_img2txt_op', { model_dir: '   ', pixels: JSON.stringify(grid), max_new_tokens: '4' });
  assert.ok(blank.errors.model_dir);
  // 欄の定義は model_dir・pixels・max_new_tokens の順で、一覧と文言がある
  const keys = (panel.UTILITY_FIELDS.utility_img2txt_op || []).map((f) => f.key);
  assert.deepStrictEqual(keys, ['model_dir', 'pixels', 'max_new_tokens']);
  assert.ok(ops.indexOf('utility_img2txt_op') >= 0);
  assert.ok(typeof panel.UTILITY_TITLES.utility_img2txt_op === 'string' && panel.UTILITY_TITLES.utility_img2txt_op.length > 0);
});

test('(p) 利用者の保存先と保存データの暗号化: 正常系の要求の形、欠落・未対応の拒否、文言', () => {
  // 全 op で空の入力は拒否され、文言が入る
  for (const name of PF_OPS) {
    const chk = panel.validateUtility(name, EMPTY);
    assert.strictEqual(chk.ok, false, `${name} は空を拒否する`);
    assert.deepStrictEqual(chk.req, {});
    assert.ok(Object.keys(chk.errors).length > 0, `${name} に errors がある`);
    assert.ok(typeof panel.UTILITY_TITLES[name] === 'string' && panel.UTILITY_TITLES[name].length > 0, `${name} に文言がある`);
    assert.ok(ops.indexOf(name) >= 0, `${name} が op の一覧にある`);
  }
  // 保存先の登録（add）は名前と保存先を送る
  const add = panel.validateUtility('utility_local_profiles_op', { action: 'add', store_path: '/d/p.json', name: '家族A', root: '/d/a' });
  assert.strictEqual(add.ok, true, JSON.stringify(add.errors));
  assert.deepStrictEqual(add.req, { action: 'add', store_path: '/d/p.json', name: '家族A', root: '/d/a' });
  // 一覧（list）は名前と保存先を送らない
  const list = panel.validateUtility('utility_local_profiles_op', { action: 'list', store_path: '/d/p.json', name: '', root: '' });
  assert.strictEqual(list.ok, true, JSON.stringify(list.errors));
  assert.deepStrictEqual(list.req, { action: 'list', store_path: '/d/p.json' });
  // add で保存先が無い、未対応の操作は errors に入る
  const noRoot = panel.validateUtility('utility_local_profiles_op', { action: 'add', store_path: '/d/p.json', name: 'a', root: '' });
  assert.strictEqual(noRoot.ok, false);
  assert.ok(noRoot.errors.root);
  const badAction = panel.validateUtility('utility_local_profiles_op', { action: 'delete', store_path: '/d/p.json', name: 'a' });
  assert.strictEqual(badAction.ok, false);
  assert.ok(badAction.errors.action);
  assert.deepStrictEqual(badAction.req, {});
  // 暗号化（seal）は文字列とパスワードを送る
  const seal = panel.validateUtility('utility_secure_store_op', { action: 'seal', path: '/d/s.bin', password: 'abcdefgh', text: 'メモ' });
  assert.strictEqual(seal.ok, true, JSON.stringify(seal.errors));
  assert.deepStrictEqual(seal.req, { action: 'seal', path: '/d/s.bin', password: 'abcdefgh', text: 'メモ' });
  // 復号（open）は文字列を送らない
  const open = panel.validateUtility('utility_secure_store_op', { action: 'open', path: '/d/s.bin', password: 'abcdefgh', text: '' });
  assert.strictEqual(open.ok, true, JSON.stringify(open.errors));
  assert.deepStrictEqual(open.req, { action: 'open', path: '/d/s.bin', password: 'abcdefgh' });
  // 短いパスワードは拒否し、文言にパスワードの値を含めない
  const short = panel.validateUtility('utility_secure_store_op', { action: 'open', path: '/d/s.bin', password: 'abc', text: '' });
  assert.strictEqual(short.ok, false);
  assert.ok(short.errors.password);
  assert.strictEqual(JSON.stringify(short.errors).indexOf('abc'), -1, '文言にパスワードを含めない');
  // seal で文字列が無い、操作が未対応の時は拒否する
  const noText = panel.validateUtility('utility_secure_store_op', { action: 'seal', path: '/d/s.bin', password: 'abcdefgh', text: '' });
  assert.strictEqual(noText.ok, false);
  assert.ok(noText.errors.text);
  const badOp = panel.validateUtility('utility_secure_store_op', { action: 'x', path: '/d/s.bin', password: 'abcdefgh', text: 'a' });
  assert.strictEqual(badOp.ok, false);
  assert.ok(badOp.errors.action);
  // 欄の定義は要求の項目を持つ
  for (const name of PF_OPS) {
    const keys = panel.UTILITY_FIELDS[name].map((f) => f.key);
    assert.ok(keys.indexOf('action') >= 0, `${name} に操作の欄がある`);
  }
});

test('(lc) 成果物の段階の操作: 昇格の要求を作り、操作ごとの必須欄の誤りを errors に入れる', () => {
  // 正常系: promote は候補と正本を持つ要求になる（使わない欄は入らない）
  const ok = panel.validateUtility('utility_artifact_lifecycle_op', { action: 'promote', candidate_dir: '/c', canonical_dir: '/p', backup_dir: '' });
  assert.strictEqual(ok.ok, true);
  assert.deepStrictEqual(ok.req, { action: 'promote', candidate_dir: '/c', canonical_dir: '/p' });
  // 誤り: 未知の操作と、gc_plan の件数の型違いは errors に入り、要求は作られない
  const bad = panel.validateUtility('utility_artifact_lifecycle_op', { action: 'delete_all', artifact_dirs: '["/a"]', keep_count: 'x' });
  assert.strictEqual(bad.ok, false);
  assert.ok(bad.errors.action);
  assert.deepStrictEqual(bad.req, {});
  const plan = panel.validateUtility('utility_artifact_lifecycle_op', { action: 'gc_plan', artifact_dirs: '["/a"]', keep_count: 'x' });
  assert.strictEqual(plan.ok, false);
  assert.ok(plan.errors.keep_count);
});

test('(lc2) 成果物の段階の操作: 巻き戻し・整理の計画と実行の要求の形と、欠けた欄の誤りを確かめる', () => {
  // 巻き戻しは正本と退避先の二つを持つ要求になる
  const rb = panel.validateUtility('utility_artifact_lifecycle_op', { action: 'rollback', canonical_dir: '/p', backup_dir: '/b' });
  assert.deepStrictEqual(rb.req, { action: 'rollback', canonical_dir: '/p', backup_dir: '/b' });
  const rbMissing = panel.validateUtility('utility_artifact_lifecycle_op', { action: 'rollback', canonical_dir: '/p', backup_dir: '' });
  assert.strictEqual(rbMissing.ok, false);
  assert.ok(rbMissing.errors.backup_dir);
  // 整理の計画は一覧と件数、保護の一覧（空なら要求に入れない）を持つ
  const gc = panel.validateUtility('utility_artifact_lifecycle_op', { action: 'gc_plan', artifact_dirs: '["/a", "/b"]', keep_count: '2', protected: '' });
  assert.deepStrictEqual(gc.req, { action: 'gc_plan', artifact_dirs: ['/a', '/b'], keep_count: 2 });
  // 整理の実行は計画（オブジェクト）と削除を許すフォルダを持つ。計画が無いと誤り
  const apply = panel.validateUtility('utility_artifact_lifecycle_op', { action: 'gc_apply', plan: '{"keep": [], "delete": []}', root: '/data' });
  assert.deepStrictEqual(apply.req, { action: 'gc_apply', plan: { keep: [], delete: [] }, root: '/data' });
  const applyBad = panel.validateUtility('utility_artifact_lifecycle_op', { action: 'gc_apply', plan: '', root: '' });
  assert.strictEqual(applyBad.ok, false);
  assert.ok(applyBad.errors.plan);
  assert.ok(applyBad.errors.root);
});

// Dataset Mapping（U851）: 検査・推薦・列の対応の要求を作り、欠けた欄や型の誤りを errors に入れる
test('(dm) Dataset Mapping: 三つの操作の要求を作り、誤りを画面の文言で返す', () => {
  const val = panel.validateUtility('utility_dataset_mapping', { action: 'validate', task_name: '分類', input_kind: 'text', output_kind: 'label' });
  assert.deepStrictEqual(val.req, { action: 'validate', task: { name: '分類', input_kind: 'text', output_kind: 'label' } });
  const mapOk = panel.validateUtility('utility_dataset_mapping', {
    action: 'map',
    rows: '[{"q": "hi", "a": "yes"}]',
    mapping: '{"q": "inputs.text", "a": "targets.label"}',
    contract: '{"inputs": {"text": {"type": "string"}}, "targets": {"label": {"type": "string"}}}',
  });
  assert.strictEqual(mapOk.ok, true);
  assert.deepStrictEqual(mapOk.req.mapping, { q: 'inputs.text', a: 'targets.label' });
  assert.deepStrictEqual(mapOk.req.rows, [{ q: 'hi', a: 'yes' }]);
  // 未知の操作は action の誤り、種類の選択外は欄の誤り、行が空の map は rows の誤り
  const unknown = panel.validateUtility('utility_dataset_mapping', { action: 'delete', task_name: 'x', input_kind: 'text', output_kind: 'label' });
  assert.ok(unknown.errors.action);
  const badKind = panel.validateUtility('utility_dataset_mapping', { action: 'recommend', task_name: 'x', input_kind: 'video', output_kind: 'label' });
  assert.ok(badKind.errors.input_kind);
  assert.deepStrictEqual(badKind.req, {});
  const noRows = panel.validateUtility('utility_dataset_mapping', { action: 'map', rows: '[]', mapping: '{"q": "inputs.text"}', contract: '{}' });
  assert.strictEqual(noRows.ok, false);
  assert.ok(noRows.errors.rows);
  const noMapping = panel.validateUtility('utility_dataset_mapping', { action: 'map', rows: '[{"q": "hi"}]', mapping: '[1]', contract: '{}' });
  assert.ok(noMapping.errors.mapping);
});

// 文字と選択の op（N303）: 方言から標準語・割り勘・タグの対応の検査は、文字と数の欄から要求を作る
test('(n303-a) 文字と数の op: 方言・割り勘の要求を作り、誤りを errors に入れる', () => {
  const std = panel.validateUtility('utility_to_standard_op', { text: 'ええ天気や', region: 'kansai' });
  assert.strictEqual(std.ok, true);
  assert.deepStrictEqual(std.req, { text: 'ええ天気や', region: 'kansai' });
  const badRegion = panel.validateUtility('utility_to_standard_op', { text: 'x', region: 'kyushu' });
  assert.strictEqual(badRegion.ok, false);
  assert.ok(badRegion.errors.region);
  const bill = panel.validateUtility('utility_split_bill_op', { total: '1000', people: '3', mode: '四捨五入', unit: '1' });
  assert.strictEqual(bill.ok, true);
  assert.deepStrictEqual(bill.req, { total: 1000, people: 3, mode: '四捨五入', unit: 1 });
  const noPeople = panel.validateUtility('utility_split_bill_op', { total: '1000', people: '0', mode: '四捨五入', unit: '1' });
  assert.strictEqual(noPeople.ok, false);
  assert.ok(noPeople.errors.people);
  const noUnit = panel.validateUtility('utility_split_bill_op', { total: '1000', people: '3', mode: '四捨五入', unit: '0' });
  assert.ok(noUnit.errors.unit);
  const tags = panel.validateUtility('utility_xml_tag_balance_op', { text: '<a></a>' });
  assert.deepStrictEqual(tags.req, { text: '<a></a>' });
  const emptyTags = panel.validateUtility('utility_xml_tag_balance_op', { text: '  ' });
  assert.strictEqual(emptyTags.ok, false);
});

// 整数の op（N303）: 予算内か否かと語彙の大きさは整数の欄だけから要求を作る
test('(n303-b) 整数の op: 予算と語彙の大きさの要求を作り、範囲外を errors に入れる', () => {
  const ok = panel.validateUtility('utility_budget_check_op', { used: '80', budget: '100' });
  assert.strictEqual(ok.ok, true);
  assert.deepStrictEqual(ok.req, { used: 80, budget: 100 });
  const negUsed = panel.validateUtility('utility_budget_check_op', { used: '-1', budget: '100' });
  assert.ok(negUsed.errors.used);
  const zeroBudget = panel.validateUtility('utility_budget_check_op', { used: '0', budget: '0' });
  assert.ok(zeroBudget.errors.budget);
  const vocab = panel.validateUtility('utility_vocab_size_check_op', { size: '32000' });
  assert.deepStrictEqual(vocab.req, { size: 32000 });
  const badVocab = panel.validateUtility('utility_vocab_size_check_op', { size: '3.5' });
  assert.strictEqual(badVocab.ok, false);
});

// 文字の op（N303）: Markdown の検査は空でない文字の欄から要求を作る
test('(n303-c) 文字の op: Markdown の検査の要求を作り、空の文を errors に入れる', () => {
  const ok = panel.validateUtility('utility_markdown_check_op', { text: '# 見出し' });
  assert.deepStrictEqual(ok.req, { text: '# 見出し' });
  const empty = panel.validateUtility('utility_markdown_check_op', { text: '' });
  assert.strictEqual(empty.ok, false);
  assert.ok(empty.errors.text);
});

// 登録済みで画面に無かった十個の op（N304）: 正常系の要求の形、必須欄の空と型違いの拒否、欄と文言の定義
test('(n304-a) 補助の十個（N304）: 正常系の要求の形が既存の op の引数と合う', () => {
  assert.deepStrictEqual(panel.validateUtility('utility_bad_text', { lines: '["一行", "二行"]' }).req, { lines: ['一行', '二行'] });
  const cp = panel.validateUtility('utility_checkpoint_keep', { sizes: '{"a.bin": 10}', max_count: '3', max_bytes: '100' });
  assert.deepStrictEqual(cp.req, { sizes: { 'a.bin': 10 }, max_count: 3, max_bytes: 100 });
  const ip = panel.validateUtility('utility_image_prompt', { subject: '山', style: '', size: '' });
  assert.deepStrictEqual(ip.req, { subject: '山' }, '省略可の欄は空なら要求に入れない');
  const ipFull = panel.validateUtility('utility_image_prompt', { subject: '山', style: '水彩', size: '[512, 512]' });
  assert.deepStrictEqual(ipFull.req, { subject: '山', style: '水彩', size: [512, 512] });
  const isz = panel.validateUtility('utility_image_size', { width: '1000', height: '750', max_side: '', multiple_of: '' });
  assert.deepStrictEqual(isz.req, { width: 1000, height: 750 });
  const iszFull = panel.validateUtility('utility_image_size', { width: '1000', height: '750', max_side: '2048', multiple_of: '8' });
  assert.deepStrictEqual(iszFull.req, { width: 1000, height: 750, max_side: 2048, multiple_of: 8 });
  assert.deepStrictEqual(panel.validateUtility('utility_label_check', { labels: '["猫"]', max_len: '' }).req, { labels: ['猫'] });
  assert.deepStrictEqual(panel.validateUtility('utility_label_check', { labels: '["猫"]', max_len: '10' }).req, { labels: ['猫'], max_len: 10 });
  assert.deepStrictEqual(panel.validateUtility('utility_length_histogram', { texts: '["ab"]', bin_size: '5' }).req, { texts: ['ab'], bin_size: 5 });
  assert.deepStrictEqual(panel.validateUtility('utility_paragraph_split', { text: '本文', max_chars: '500' }).req, { text: '本文', max_chars: 500 });
  const pp = panel.validateUtility('utility_proofread_priority', { matches: '[{"start": 0, "end": 2, "priority": 1, "rule": "誤字"}]' });
  assert.deepStrictEqual(pp.req, { matches: [{ start: 0, end: 2, priority: 1, rule: '誤字' }] });
  assert.deepStrictEqual(panel.validateUtility('utility_search_normalize', { text: 'ＡＢＣ' }).req, { text: 'ＡＢＣ' });
  assert.deepStrictEqual(panel.validateUtility('utility_time_window_check', { steps: '10', lr: '0.001', max_steps: '', max_lr: '' }).req, { steps: 10, lr: 0.001 });
  assert.deepStrictEqual(panel.validateUtility('utility_time_window_check', { steps: '10', lr: '0.001', max_steps: '64', max_lr: '0.01' }).req, { steps: 10, lr: 0.001, max_steps: 64, max_lr: 0.01 });
});

test('(n304-b) 補助の十個（N304）: 空と型違い・範囲外は errors に画面の文言で入り、要求は作られない', () => {
  for (const name of N304_OPS) {
    const empty = panel.validateUtility(name, {});
    assert.strictEqual(empty.ok, false, `${name} は空の入力を拒否する`);
    assert.deepStrictEqual(empty.req, {}, `${name} は誤りの時に要求を作らない`);
    assert.ok(Object.keys(empty.errors).length > 0, `${name} に errors がある`);
    for (const k of Object.keys(empty.errors)) {
      assert.ok(empty.errors[k].length > 0, `${name}.${k} の文言が空でない`);
    }
  }
  assert.ok(panel.validateUtility('utility_bad_text', { lines: '[1]' }).errors.lines);
  assert.ok(panel.validateUtility('utility_checkpoint_keep', { sizes: '[1]', max_count: '3', max_bytes: '100' }).errors.sizes);
  assert.ok(panel.validateUtility('utility_checkpoint_keep', { sizes: '{}', max_count: '0', max_bytes: '100' }).errors.max_count);
  assert.ok(panel.validateUtility('utility_checkpoint_keep', { sizes: '{}', max_count: '3', max_bytes: '-1' }).errors.max_bytes);
  assert.ok(panel.validateUtility('utility_image_prompt', { subject: '  ' }).errors.subject);
  assert.ok(panel.validateUtility('utility_image_prompt', { subject: '山', size: '[0, 1]' }).errors.size);
  assert.ok(panel.validateUtility('utility_image_size', { width: '0', height: '750' }).errors.width);
  assert.ok(panel.validateUtility('utility_image_size', { width: '1000', height: 'x' }).errors.height);
  assert.ok(panel.validateUtility('utility_label_check', { labels: '[""]' }).errors.labels);
  assert.ok(panel.validateUtility('utility_label_check', { labels: '["猫"]', max_len: '0' }).errors.max_len);
  assert.ok(panel.validateUtility('utility_length_histogram', { texts: '[1]', bin_size: '5' }).errors.texts);
  assert.ok(panel.validateUtility('utility_length_histogram', { texts: '["a"]', bin_size: '0' }).errors.bin_size);
  assert.ok(panel.validateUtility('utility_paragraph_split', { text: '本文', max_chars: '0' }).errors.max_chars);
  assert.ok(panel.validateUtility('utility_proofread_priority', { matches: '["x"]' }).errors.matches);
  assert.ok(panel.validateUtility('utility_time_window_check', { steps: '1.5', lr: '0.1' }).errors.steps);
  assert.ok(panel.validateUtility('utility_time_window_check', { steps: '10', lr: 'x' }).errors.lr);
});

test('(n304-c) 補助の十個（N304）: 一覧・欄・文言がそろい、欄の名前が要求の項目と対応する', () => {
  for (const name of N304_OPS) {
    assert.ok(ops.indexOf(name) >= 0, `${name} は UTILITY_OPS に入っている`);
    assert.ok(Array.isArray(panel.UTILITY_FIELDS[name]) && panel.UTILITY_FIELDS[name].length > 0, `${name} に欄がある`);
    assert.ok(typeof panel.UTILITY_TITLES[name] === 'string' && panel.UTILITY_TITLES[name].length > 0, `${name} に文言がある`);
    const fieldKeys = panel.UTILITY_FIELDS[name].map((f) => f.key);
    const req = panel.validateUtility(name, {}).req;
    assert.deepStrictEqual(Object.keys(req), [], `${name} は誤りの時に空の要求`);
    assert.strictEqual(new Set(fieldKeys).size, fieldKeys.length, `${name} の欄の名前は重複しない`);
  }
});

test('(lo-a) 学習画面の op の正常系（22 個）: 欄の値から既存の run() の引数の形で要求を作る', () => {
  const v = panel.validateUtility;
  assert.deepStrictEqual(v('train', { dataset: '/d/train.txt', out_dir: '/o', steps: '10', lr: '0.001', batch_size: '' }).req,
    { dataset: '/d/train.txt', out_dir: '/o', steps: 10, lr: 0.001 }, '省略可の欄が空なら要求に入れない');
  assert.deepStrictEqual(v('evaluate', { model_dir: '/o', dataset: '/d/v.txt' }).req, { model_dir: '/o', dataset: '/d/v.txt' });
  assert.deepStrictEqual(v('package_describe', { package_dir: '/p' }).req, { package_dir: '/p' });
  assert.deepStrictEqual(v('profile_defaults', { intent: 'D', oversize: 'true', profile_types: '["M"]' }).req,
    { intent: 'D', oversize: true, profile_types: ['M'] });
  assert.deepStrictEqual(v('profile_defaults', { intent: 'none', oversize: 'false', profile_types: '' }).req,
    { intent: 'none', oversize: false, profile_types: [] });
  assert.deepStrictEqual(v('preset_list', {}).req, {}, '入力の無い op は空の要求');
  assert.deepStrictEqual(v('package_run', { package_dir: '/p', text: '今日は', max_new_tokens: '40', system_prompt: '' }).req,
    { package_dir: '/p', kind: 'text', text: '今日は', max_new_tokens: 40 });
  assert.deepStrictEqual(v('auto_tune', { dataset: '/d', out_dir: '/o', steps: '', budget_seconds: '' }).req, { dataset: '/d', out_dir: '/o' });
  assert.deepStrictEqual(v('auto_tune', { dataset: '/d', out_dir: '/o', steps: '50', budget_seconds: '600' }).req,
    { dataset: '/d', out_dir: '/o', steps: 50, budget_seconds: 600 });
  assert.deepStrictEqual(v('artifact_list', { root: '/r' }).req, { root: '/r' });
  assert.deepStrictEqual(v('artifact_delete', { root: '/r', name: 'run1', confirm: 'yes' }).req, { root: '/r', name: 'run1', confirm: true });
  assert.deepStrictEqual(v('env_setup', { mode: 'plan', force: 'false', confirm: 'no' }).req, { mode: 'plan', force: false });
  assert.deepStrictEqual(v('env_setup', { mode: 'run', force: 'true', confirm: 'yes' }).req, { mode: 'run', force: true, confirm: true });
  assert.deepStrictEqual(v('profile_save', { root: '/r', name: 'run1', profile: '{"threads": 2}' }).req,
    { root: '/r', name: 'run1', profile: { threads: 2 } });
  assert.deepStrictEqual(v('profile_load', { root: '/r', name: 'run1' }).req, { root: '/r', name: 'run1' });
  assert.deepStrictEqual(v('artifact_delete_file', { root: '/r', name: 'run1', path: 'logs/a.txt', confirm: 'yes' }).req,
    { root: '/r', name: 'run1', path: 'logs/a.txt', confirm: true });
  assert.deepStrictEqual(v('bundle_export', { root: '/r', name: 'run1', dest: '/x' }).req, { root: '/r', name: 'run1', dest: '/x' });
  assert.deepStrictEqual(v('bundle_import', { root: '/r', name: 'run1', bundle: '/b' }).req, { root: '/r', name: 'run1', bundle: '/b' });
  assert.deepStrictEqual(v('pause', { pause_file: '/p.flag' }).req, { pause_file: '/p.flag' });
  assert.deepStrictEqual(v('resume', { pause_file: '/p.flag' }).req, { pause_file: '/p.flag' });
  assert.deepStrictEqual(v('audit_view', {}).req, {}, '絞り込みは全て省略可');
  assert.deepStrictEqual(v('audit_view', { since: '2026-01-01T00:00:00Z', user: 'alice', op: 'train', limit: '50' }).req,
    { since: '2026-01-01T00:00:00Z', user: 'alice', op: 'train', limit: 50 });
  assert.deepStrictEqual(v('benchmark_history_read', { model_dir: '/m' }).req, { model_dir: '/m' });
  assert.deepStrictEqual(v('benchmark_history_read', { model_dir: '/m', limit: '20' }).req, { model_dir: '/m', limit: 20 });
  assert.deepStrictEqual(v('profile_export', { root: '/r', name: 'run1', dest: '/x' }).req, { root: '/r', name: 'run1', dest: '/x' });
  assert.deepStrictEqual(v('profile_import', { root: '/r', name: 'run1', source: '/x/profile.json' }).req,
    { root: '/r', name: 'run1', source: '/x/profile.json' });
  assert.deepStrictEqual(v('alternatives_text', { package_dir: '/p', text: '今日は', alternatives: '' }).req, { package_dir: '/p', text: '今日は' });
  assert.deepStrictEqual(v('alternatives_text', { package_dir: '/p', text: '今日は', alternatives: '2' }).req,
    { package_dir: '/p', text: '今日は', alternatives: 2 });
});

test('(lo-b) 学習画面の op（22 個）: 必須の欄が空なら拒否し、画面の文言を errors に入れる', () => {
  // 入力の無い op と、省略可の欄だけの op は空の入力でも通る
  const optionalOnly = ['preset_list', 'audit_view'];
  for (const name of LO_OPS) {
    const r = panel.validateUtility(name, {});
    if (optionalOnly.indexOf(name) >= 0) {
      assert.strictEqual(r.ok, true, `${name} は空でも通る`);
      continue;
    }
    assert.strictEqual(r.ok, false, `${name} は空の入力を拒否する`);
    assert.deepStrictEqual(r.req, {}, `${name} は誤りの時に要求を作らない`);
    for (const k of Object.keys(r.errors)) {
      assert.ok(r.errors[k].length > 0, `${name}.${k} の文言が空でない`);
    }
  }
  assert.ok(panel.validateUtility('train', {}).errors.dataset);
  assert.ok(panel.validateUtility('train', {}).errors.out_dir);
  assert.ok(panel.validateUtility('pause', {}).errors.pause_file, 'サーバーは空の要求を受けないので印のファイルは必須');
  assert.ok(panel.validateUtility('profile_save', { root: '/r', name: 'n', profile: '[1]' }).errors.profile);
});

test('(lo-c) 学習画面の op（22 個）: 型と範囲の違いは errors に入り、要求は作られない', () => {
  const v = panel.validateUtility;
  assert.ok(v('train', { dataset: 'a', out_dir: 'b', steps: '0' }).errors.steps);
  assert.ok(v('train', { dataset: 'a', out_dir: 'b', lr: '-1' }).errors.lr);
  assert.ok(v('train', { dataset: 'a', out_dir: 'b', batch_size: '1.5' }).errors.batch_size);
  assert.ok(v('profile_defaults', { intent: 'Z' }).errors.intent);
  assert.ok(v('profile_defaults', { intent: 'D', profile_types: '["Q"]' }).errors.profile_types);
  assert.ok(v('profile_defaults', { intent: 'D', profile_types: '["L"]' }).errors.profile_types, '推論のみ（L）と学習の意図は同時に指定できない');
  assert.ok(v('package_run', { package_dir: '/p', text: 'a', max_new_tokens: '600' }).errors.max_new_tokens);
  assert.ok(v('auto_tune', { dataset: 'a', out_dir: 'b', steps: '501' }).errors.steps);
  assert.ok(v('auto_tune', { dataset: 'a', out_dir: 'b', budget_seconds: '5' }).errors.budget_seconds);
  assert.ok(v('audit_view', { since: '2026-01-01' }).errors.since, '時刻は YYYY-MM-DDTHH:MM:SSZ の形');
  assert.ok(v('audit_view', { limit: '0' }).errors.limit);
  assert.ok(v('benchmark_history_read', { model_dir: '/m', limit: '101' }).errors.limit);
  assert.ok(v('alternatives_text', { package_dir: '/p', text: 'a', alternatives: '4' }).errors.alternatives);
  for (const name of ['package_run', 'auto_tune', 'audit_view']) {
    assert.deepStrictEqual(v(name, { package_dir: '/p', text: 'a', max_new_tokens: '600', dataset: 'a', out_dir: 'b', steps: '501', limit: '0' }).req, {}, `${name} は誤りの時に空`);
  }
});

test('(lo-d) 学習画面の op（22 個）: 消す・実行する op は確認で「はい」を選んだ時だけ confirm を入れる', () => {
  const v = panel.validateUtility;
  const del = v('artifact_delete', { root: '/r', name: 'run1', confirm: 'no' });
  assert.strictEqual(del.ok, false, '確認が「いいえ」なら消さない');
  assert.ok(del.errors.confirm);
  assert.strictEqual(v('artifact_delete_file', { root: '/r', name: 'n', path: 'a', confirm: 'no' }).ok, false);
  assert.strictEqual(v('env_setup', { mode: 'run', force: 'false', confirm: 'no' }).ok, false, '実行は確認が要る');
  assert.ok(v('env_setup', { mode: 'run', force: 'false', confirm: 'no' }).errors.confirm);
  assert.deepStrictEqual(v('env_setup', { mode: 'plan', force: 'false', confirm: 'no' }).req, { mode: 'plan', force: false }, '計画は確認なしで通る');
  assert.ok(v('env_setup', { mode: 'x' }).errors.mode, '操作は計画か実行のどちらか');
});

test('(lo-e) 学習画面の op（22 個）: 一覧・選択欄の名前・欄の定義がそろう', () => {
  for (const name of LO_OPS) {
    assert.ok(ops.indexOf(name) >= 0, `${name} は UTILITY_OPS に入っている`);
    assert.ok(typeof panel.UTILITY_TITLES[name] === 'string' && panel.UTILITY_TITLES[name].length > 0, `${name} に選択欄の名前がある`);
    assert.ok(Array.isArray(panel.UTILITY_FIELDS[name]), `${name} に欄の定義がある`);
    const keys = panel.UTILITY_FIELDS[name].map((f) => f.key);
    assert.strictEqual(new Set(keys).size, keys.length, `${name} の欄の名前は重複しない`);
    for (const f of panel.UTILITY_FIELDS[name]) {
      assert.ok(['text', 'textarea', 'number', 'integer', 'json', 'select'].indexOf(f.kind) >= 0, `${name}.${f.key} の種類`);
      if (f.kind === 'select') {
        assert.ok(Array.isArray(f.options) && f.options.length >= 2, `${name}.${f.key} の選択肢`);
      }
    }
  }
  assert.strictEqual(panel.UTILITY_FIELDS.preset_list.length, 0, '入力の無い op は欄を持たない');
});

test('(lo-f) 学習画面の op（22 個）: 選択欄の既定の値（先頭の選択肢）が検査を通る', () => {
  // 画面は先頭の選択肢を初期値にするため、省略可の欄が空のままで先頭の選択肢なら検査が通ることを確かめる
  for (const name of ['profile_defaults', 'env_setup']) {
    const values = {};
    for (const f of panel.UTILITY_FIELDS[name]) {
      values[f.key] = f.kind === 'select' ? f.options[0][0] : '';
    }
    assert.strictEqual(panel.validateUtility(name, values).ok, true, `${name} の先頭の選択肢は通る`);
  }
});

test('(um) 馬の体重・仕訳の貸借・警備の交代・訪問の予定の正常系と誤り', () => {
  // (um-a) 馬の体重: 値は数、単位は kg・kan・lb のどれか
  assert.deepStrictEqual(panel.validateUtility('utility_horse_weight', { value: '500', src: 'kan', dst: 'kg' }).req, { value: 500, src: 'kan', dst: 'kg' });
  assert.ok(panel.validateUtility('utility_horse_weight', { value: 'x', src: 'kan', dst: 'kg' }).errors.value);
  assert.ok(panel.validateUtility('utility_horse_weight', { value: '1', src: 'oz', dst: 'kg' }).errors.src);
  // (um-b) 仕訳の貸借: lines は JSON の空でない一覧
  assert.deepStrictEqual(panel.validateUtility('utility_journal_balance', { lines: '[{"side": "debit", "amount": 5}]' }).req, { lines: [{ side: 'debit', amount: 5 }] });
  assert.ok(panel.validateUtility('utility_journal_balance', { lines: '{}' }).errors.lines);
  assert.ok(panel.validateUtility('utility_journal_balance', { lines: '[]' }).errors.lines);
  // (um-c) 警備の交代: mode は lengths か overlaps
  assert.deepStrictEqual(panel.validateUtility('utility_guard_shift', { shifts: '[{"name": "A", "start": 540, "end": 720}]', mode: 'overlaps' }).req, { shifts: [{ name: 'A', start: 540, end: 720 }], mode: 'overlaps' });
  assert.ok(panel.validateUtility('utility_guard_shift', { shifts: '[{"name": "A", "start": 540, "end": 720}]', mode: 'gaps' }).errors.mode);
  // (um-d) 訪問の予定: mode は arrange・conflicts・gaps のどれか
  assert.deepStrictEqual(panel.validateUtility('utility_visit_schedule', { visits: '[{"name": "田中宅", "start": 540, "end": 600}]', mode: 'gaps' }).req, { visits: [{ name: '田中宅', start: 540, end: 600 }], mode: 'gaps' });
  assert.ok(panel.validateUtility('utility_visit_schedule', { visits: '[1', mode: 'gaps' }).errors.visits);
  assert.ok(panel.validateUtility('utility_visit_schedule', { visits: '[]', mode: 'arrange' }).errors.visits);
});

// (ut) 第十陣の補助機能（19 個）の正常系の入力と期待する要求（欄の値は画面と同じく文字列）
const UT_CASES = {
  utility_causal_check: { values: { matrix: '[[1, 0], [1, 1]]' }, req: { matrix: [[1, 0], [1, 1]] } },
  utility_hw_profile: { values: { profile: '{"ram_gb": 16, "vram_gb": 8}' }, req: { profile: { ram_gb: 16, vram_gb: 8 } } },
  utility_resource_budget: {
    values: { contract: '{"max_seconds": 60, "max_memory_gb": 8, "min_accuracy": 0.7}', measured: '{"seconds": 42, "memory_gb": 6.5, "accuracy": 0.75}' },
    req: { contract: { max_seconds: 60, max_memory_gb: 8, min_accuracy: 0.7 }, measured: { seconds: 42, memory_gb: 6.5, accuracy: 0.75 } },
  },
  utility_bench_summary: {
    values: { records: '[{"task": "要約", "metric": "rouge", "value": 0.31}]' },
    req: { records: [{ task: '要約', metric: 'rouge', value: 0.31 }] },
  },
  utility_iter_budget: {
    values: { mode: 'estimate', params: '1000000', bytes_per_param: '4', batch: '2', seq_len: '128', hidden: '64', shared_weights: 'true', steps_in_memory: '3', limit_bytes: '', max_steps: '' },
    req: { mode: 'estimate', shared_weights: true, params: 1000000, bytes_per_param: 4, batch: 2, seq_len: 128, hidden: 64, steps_in_memory: 3 },
  },
  utility_ngram_plan: {
    values: { mode: 'plan', total_bytes: '1000', shard_limit_bytes: '300', n_entries: '', bytes_per_entry: '', overhead_ratio: '' },
    req: { mode: 'plan', total_bytes: 1000, shard_limit_bytes: 300 },
  },
  utility_op_chain: { values: { names: '["split", "count"]', value: '今日は晴れ' }, req: { names: ['split', 'count'], value: '今日は晴れ' } },
  utility_preset_hw: { values: { ram_gb: '16', vram_gb: '8', goal: 'chat' }, req: { ram_gb: 16, vram_gb: 8, goal: 'chat' } },
  utility_logic_gate: {
    values: { n_inputs: '4', layers: '[["AND", "XOR"], ["OR"]]', seed: '0', bits: '[1, 0, 1, 1]' },
    req: { n_inputs: 4, layers: [['AND', 'XOR'], ['OR']], seed: 0, bits: [1, 0, 1, 1] },
  },
  utility_ternary: { values: { weights: '[0.5, -0.2, 0.01]' }, req: { weights: [0.5, -0.2, 0.01] } },
  utility_hdc: {
    values: { mode: 'record', pairs: '[["主語", "猫"]]', dim: '1024', seed: '0', query: '', memory: '' },
    req: { mode: 'record', pairs: [['主語', '猫']], dim: 1024, seed: 0 },
  },
  utility_shift: {
    values: { mode: 'matvec', weights: '[0.5, 2, -1]', x: '[1, 2, 3]', count_rows: '', count_cols: '' },
    req: { weights: [0.5, 2, -1], x: [1, 2, 3] },
  },
  utility_contamination: {
    values: { train: '["今日は晴れです"]', eval: '["明日は雨です"]', n: '4' },
    req: { train: ['今日は晴れです'], eval: ['明日は雨です'], n: 4 },
  },
  utility_dedupe: { values: { texts: '["a", "a", "b"]' }, req: { texts: ['a', 'a', 'b'] } },
  utility_distill_mix: {
    values: { step: '100', total_steps: '1000', teacher_first: 'yes' },
    req: { step: 100, total_steps: 1000, teacher_first: true },
  },
  utility_capacity_schedule: {
    values: { total_steps: '1000', min_width: '64', max_width: '256' },
    req: { total_steps: 1000, min_width: 64, max_width: 256 },
  },
  utility_budget_alloc: { values: { total: '1000', weights: '[1, 2, 1]', floor: '' }, req: { total: 1000, weights: [1, 2, 1] } },
  utility_entropy: { values: { probs: '[0.5, 0.25, 0.25]' }, req: { probs: [0.5, 0.25, 0.25] } },
  utility_adaptive_steps: {
    values: { uncertainty: '0.5', budget: '4', min_steps: '', max_steps: '6' },
    req: { uncertainty: 0.5, budget: 4, max_steps: 6 },
  },
};

test('(ut-a) 第十陣の補助機能（19 個）: 一覧・選択欄の名前・欄の定義がそろう', () => {
  assert.strictEqual(UT_OPS.length, 19, '19 個の op');
  for (const name of UT_OPS) {
    assert.ok(ops.indexOf(name) >= 0, `${name} は UTILITY_OPS に入っている`);
    assert.ok(typeof panel.UTILITY_TITLES[name] === 'string' && panel.UTILITY_TITLES[name].length > 0, `${name} に選択欄の名前がある`);
    assert.ok(Array.isArray(panel.UTILITY_FIELDS[name]) && panel.UTILITY_FIELDS[name].length > 0, `${name} に欄の定義がある`);
    const keys = panel.UTILITY_FIELDS[name].map((f) => f.key);
    assert.strictEqual(new Set(keys).size, keys.length, `${name} の欄の名前は重複しない`);
    for (const f of panel.UTILITY_FIELDS[name]) {
      assert.ok(['text', 'textarea', 'number', 'integer', 'json', 'select'].indexOf(f.kind) >= 0, `${name}.${f.key} の種類`);
      if (f.kind === 'select') {
        assert.ok(Array.isArray(f.options) && f.options.length >= 2, `${name}.${f.key} の選択肢`);
      }
    }
  }
});

test('(ut-b) 第十陣の補助機能（19 個）: 正常系の欄の値から要求の形が既存の run_ の引数と合う', () => {
  for (const name of UT_OPS) {
    const c = UT_CASES[name];
    assert.ok(c, `正常系の入力がある: ${name}`);
    const chk = panel.validateUtility(name, c.values);
    assert.strictEqual(chk.ok, true, `${name} は通る: ${JSON.stringify(chk.errors)}`);
    assert.deepStrictEqual(chk.errors, {});
    assert.deepStrictEqual(chk.req, c.req, `${name} の要求`);
  }
});

test('(ut-c) 第十陣の補助機能（19 個）: 種類を変えた時の要求（使わない欄は要求に入らない）', () => {
  const v = panel.validateUtility;
  const choose = v('utility_iter_budget', { mode: 'choose', params: '1000', bytes_per_param: '4', batch: '1', seq_len: '8', hidden: '16', shared_weights: 'false', limit_bytes: '4096', max_steps: '5', steps_in_memory: '' });
  assert.deepStrictEqual(choose.req, { mode: 'choose', shared_weights: false, limit_bytes: 4096, params: 1000, bytes_per_param: 4, batch: 1, seq_len: 8, hidden: 16, max_steps: 5 });
  const est = v('utility_ngram_plan', { mode: 'estimate', n_entries: '100', bytes_per_entry: '24', overhead_ratio: '0.2', total_bytes: '', shard_limit_bytes: '' });
  assert.deepStrictEqual(est.req, { mode: 'estimate', n_entries: 100, bytes_per_entry: 24, overhead_ratio: 0.2 });
  const cleanup = v('utility_hdc', { mode: 'cleanup', query: '[1, -1, 1]', memory: '{"猫": [1, -1, 1]}', pairs: '', dim: '', seed: '' });
  assert.deepStrictEqual(cleanup.req, { mode: 'cleanup', query: [1, -1, 1], memory: { 猫: [1, -1, 1] } });
  const count = v('utility_shift', { mode: 'count', count_rows: '4', count_cols: '8', weights: '', x: '' });
  assert.deepStrictEqual(count.req, { count_rows: 4, count_cols: 8 });
  const noTeacher = v('utility_distill_mix', { step: '5', total_steps: '10', teacher_first: 'no' });
  assert.deepStrictEqual(noTeacher.req, { step: 5, total_steps: 10, teacher_first: false });
  const floored = v('utility_budget_alloc', { total: '10', weights: '[1, 1]', floor: '2' });
  assert.deepStrictEqual(floored.req, { total: 10, weights: [1, 1], floor: 2 });
});

test('(ut-d) 第十陣の補助機能（19 個）: 空の入力は 19 個すべてで拒否され、画面の文言が errors に入る', () => {
  for (const name of UT_OPS) {
    const chk = panel.validateUtility(name, {});
    assert.strictEqual(chk.ok, false, `${name} は空を拒否する`);
    assert.deepStrictEqual(chk.req, {}, `${name} は要求を作らない`);
    const keys = Object.keys(chk.errors);
    assert.ok(keys.length > 0, `${name} に errors がある`);
    for (const k of keys) {
      assert.strictEqual(typeof chk.errors[k], 'string');
      assert.ok(chk.errors[k].length > 0, `${name}.${k} の文言が空でない`);
    }
  }
});

test('(ut-e) 第十陣の補助機能（19 個）: 型と範囲の誤りは errors に入り、要求は作られない', () => {
  const v = panel.validateUtility;
  const cases = [
    ['utility_causal_check', { matrix: '[[1, 0, 0], [1, 1]]' }, 'matrix'],
    ['utility_hw_profile', { profile: '[1]' }, 'profile'],
    ['utility_resource_budget', { contract: '{"max_seconds": 60}', measured: '{"seconds": 1, "memory_gb": 1, "accuracy": 1}' }, 'contract'],
    ['utility_bench_summary', { records: '[{"task": "要約", "metric": "rouge"}]' }, 'records'],
    ['utility_iter_budget', { mode: 'gaps' }, 'mode'],
    ['utility_ngram_plan', { mode: 'plan', total_bytes: '1.5', shard_limit_bytes: '300' }, 'total_bytes'],
    ['utility_op_chain', { names: '[1, 2]', value: 'x' }, 'names'],
    ['utility_preset_hw', { ram_gb: '-1', vram_gb: '8', goal: 'chat' }, 'ram_gb'],
    ['utility_preset_hw', { ram_gb: '16', vram_gb: '8', goal: 'cooking' }, 'goal'],
    ['utility_logic_gate', { n_inputs: '4', layers: '[[]]', seed: '0', bits: '[1]' }, 'layers'],
    ['utility_logic_gate', { n_inputs: '4', layers: '[["AND"]]', seed: '0', bits: '[2, 0]' }, 'bits'],
    ['utility_ternary', { weights: '["a"]' }, 'weights'],
    ['utility_hdc', { mode: 'record', pairs: '[["役割"]]', dim: '8', seed: '0' }, 'pairs'],
    ['utility_hdc', { mode: 'cleanup', query: '[0.5]', memory: '{}' }, 'query'],
    ['utility_shift', { mode: 'matvec', weights: '[1]', x: 'x' }, 'x'],
    ['utility_contamination', { train: '["a"]', eval: '["b"]', n: '0' }, 'n'],
    ['utility_dedupe', { texts: '[1]' }, 'texts'],
    ['utility_distill_mix', { step: '1', total_steps: '2', teacher_first: 'maybe' }, 'teacher_first'],
    ['utility_capacity_schedule', { total_steps: '10', min_width: '1.5', max_width: '4' }, 'min_width'],
    ['utility_budget_alloc', { total: '10', weights: '[1, 1]', floor: 'a' }, 'floor'],
    ['utility_entropy', { probs: '["a"]' }, 'probs'],
    ['utility_adaptive_steps', { uncertainty: '0.5', budget: '4', min_steps: 'x' }, 'min_steps'],
  ];
  for (const [name, values, key] of cases) {
    const chk = v(name, values);
    assert.strictEqual(chk.ok, false, `${name}.${key} の誤りは拒否する`);
    assert.deepStrictEqual(chk.req, {}, `${name} は要求を作らない`);
    assert.ok(typeof chk.errors[key] === 'string' && chk.errors[key].length > 0, `${name} の errors に ${key} の文言が入る`);
  }
  assert.strictEqual(v('utility_hdc', { mode: 'x' }).errors.mode, `${panel.labelOf('utility_hdc', 'mode')}は一覧から選んでください`, '選択欄の誤りは画面の文言');
});

// 第十五陣の補助機能（8 個）の正常系の入力（欄の値は画面と同じく文字列）と、期待する要求の形
const SM_NET_TEXT = '{"concepts": ["猫", "動物"], "links": [{"from": "猫", "to": "動物", "weight": 1}]}';
const SM_NET_OBJ = JSON.parse(SM_NET_TEXT);
const SM_CASES = {
  utility_semnet_spread: { values: { net: SM_NET_TEXT, start: '猫', steps: '3', decay: '0.5' }, req: { net: SM_NET_OBJ, start: '猫', steps: 3, decay: 0.5 } },
  utility_semnet_top: { values: { net: SM_NET_TEXT, start: '猫', steps: '2', decay: '0.5', k: '3' }, req: { net: SM_NET_OBJ, start: '猫', steps: 2, decay: 0.5, k: 3 } },
  utility_tsn_compare: {
    values: { runs: '[{"name": "a", "score": 0.4}, {"name": "b", "score": 0.7}]' },
    req: { runs: [{ name: 'a', score: 0.4 }, { name: 'b', score: 0.7 }] },
  },
  utility_tsn_plan: { values: { budget: '100', layers: '4' }, req: { budget: 100, layers: 4 } },
  utility_grid: { values: { options: '{"lr": [0.1, 0.01], "depth": [2, 4]}' }, req: { options: { lr: [0.1, 0.01], depth: [2, 4] } } },
  utility_combo_top: {
    values: { results: '[{"config": "a", "score": 0.4}, {"config": "b", "score": 0.7}]', k: '1', direction: 'max' },
    req: { results: [{ config: 'a', score: 0.4 }, { config: 'b', score: 0.7 }], k: 1, direction: 'max' },
  },
  utility_ema: { values: { state: '0', x: '1', rate: '0.1' }, req: { state: 0, x: 1, rate: 0.1 } },
  utility_memory_write: {
    values: { memory: '{"猫": "cat"}', key: '犬', value: 'dog', capacity: '10' },
    req: { memory: { 猫: 'cat' }, key: '犬', value: 'dog', capacity: 10 },
  },
};

// 第十五陣の型や範囲の誤りの例（op ごとに、誤った欄の名前と入力）
const SM_BAD = [
  ['utility_semnet_spread', { net: '[1]', start: '猫', steps: '3', decay: '0.5' }, 'net'],
  ['utility_semnet_spread', { net: '{"concepts": []}', start: '猫', steps: '3', decay: '0.5' }, 'net'],
  ['utility_semnet_spread', { net: SM_NET_TEXT, start: ' ', steps: '3', decay: '0.5' }, 'start'],
  ['utility_semnet_spread', { net: SM_NET_TEXT, start: '猫', steps: '-1', decay: '0.5' }, 'steps'],
  ['utility_semnet_spread', { net: SM_NET_TEXT, start: '猫', steps: '3', decay: '1.5' }, 'decay'],
  ['utility_semnet_top', { net: SM_NET_TEXT, start: '猫', steps: '3', decay: '0.5', k: '0' }, 'k'],
  ['utility_tsn_compare', { runs: '[{"name": "a"}]' }, 'runs'],
  ['utility_tsn_compare', { runs: '[{"name": "a", "score": "x"}]' }, 'runs'],
  ['utility_tsn_plan', { budget: 'x', layers: '4' }, 'budget'],
  ['utility_tsn_plan', { budget: '100', layers: '0' }, 'layers'],
  ['utility_grid', { options: '{"lr": []}' }, 'options'],
  ['utility_grid', { options: '[1]' }, 'options'],
  ['utility_combo_top', { results: '[{"config": "a"}]', k: '1', direction: 'max' }, 'results'],
  ['utility_combo_top', { results: '[{"config": "a", "score": 1}]', k: '1', direction: 'both' }, 'direction'],
  ['utility_combo_top', { results: '[{"config": "a", "score": 1}]', k: '0', direction: 'min' }, 'k'],
  ['utility_ema', { state: '0', x: '1', rate: '2' }, 'rate'],
  ['utility_memory_write', { memory: '[]', key: 'a', value: 'b', capacity: '1' }, 'memory'],
  ['utility_memory_write', { memory: '{}', key: '', value: 'b', capacity: '1' }, 'key'],
  ['utility_memory_write', { memory: '{}', key: 'a', value: 'b', capacity: '0' }, 'capacity'],
];

test('(sm-a) 第十五陣の補助機能（8 個）: 一覧・選択欄の名前・欄の定義がそろう', () => {
  assert.strictEqual(SM_OPS.length, 8, '8 個の op');
  for (const name of SM_OPS) {
    assert.ok(ops.indexOf(name) >= 0, `${name} は UTILITY_OPS に入っている`);
    assert.ok(typeof panel.UTILITY_TITLES[name] === 'string' && panel.UTILITY_TITLES[name].length > 0, `${name} に選択欄の名前がある`);
    assert.ok(Array.isArray(panel.UTILITY_FIELDS[name]) && panel.UTILITY_FIELDS[name].length > 0, `${name} に欄の定義がある`);
    const keys = panel.UTILITY_FIELDS[name].map((f) => f.key);
    assert.strictEqual(new Set(keys).size, keys.length, `${name} の欄の名前は重複しない`);
    for (const k of Object.keys(SM_CASES[name].values)) {
      assert.ok(keys.indexOf(k) >= 0, `${name} の欄に ${k} がある`);
    }
    for (const f of panel.UTILITY_FIELDS[name]) {
      assert.ok(['text', 'textarea', 'number', 'integer', 'json', 'select'].indexOf(f.kind) >= 0, `${name}.${f.key} の種類`);
      if (f.kind === 'select') {
        assert.ok(Array.isArray(f.options) && f.options.length >= 2, `${name}.${f.key} の選択肢`);
      }
    }
  }
});

test('(sm-b) 第十五陣の補助機能（8 個）: 正常系の欄の値から要求の形が合う', () => {
  for (const name of SM_OPS) {
    const chk = panel.validateUtility(name, SM_CASES[name].values);
    assert.strictEqual(chk.ok, true, `${name} は通る: ${JSON.stringify(chk.errors)}`);
    assert.deepStrictEqual(chk.errors, {});
    assert.deepStrictEqual(chk.req, SM_CASES[name].req, `${name} の要求`);
  }
  // 選択欄の max と min は、どちらも要求に入る
  assert.strictEqual(panel.validateUtility('utility_combo_top', { ...SM_CASES.utility_combo_top.values, direction: 'min' }).req.direction, 'min');
});

test('(sm-c) 第十五陣の補助機能（8 個）: 空の入力は 8 個すべてで拒否され、画面の文言が errors に入る', () => {
  for (const name of SM_OPS) {
    const chk = panel.validateUtility(name, {});
    assert.strictEqual(chk.ok, false, `${name} は空を拒否する`);
    assert.deepStrictEqual(chk.req, {}, `${name} は要求を作らない`);
    const keys = Object.keys(chk.errors);
    assert.ok(keys.length > 0, `${name} に errors がある`);
    for (const k of keys) {
      assert.strictEqual(typeof chk.errors[k], 'string');
      assert.ok(chk.errors[k].length > 0, `${name}.${k} の文言が空でない`);
    }
  }
});

test('(sm-d) 第十五陣の補助機能（8 個）: 型と範囲の誤りは errors に入り、要求は作られない', () => {
  for (const [name, values, key] of SM_BAD) {
    const chk = panel.validateUtility(name, values);
    assert.strictEqual(chk.ok, false, `${name}.${key} の誤りは拒否する`);
    assert.deepStrictEqual(chk.req, {}, `${name} は要求を作らない`);
    assert.ok(typeof chk.errors[key] === 'string' && chk.errors[key].length > 0, `${name} の errors に ${key} の文言が入る: ${JSON.stringify(chk.errors)}`);
  }
});

test('(sm-e) 第十五陣の補助機能（8 個）: 未知の選択肢と未知の op 名は既存の検査で拒否される', () => {
  const bad = panel.validateUtility('utility_combo_top', { ...SM_CASES.utility_combo_top.values, direction: 'median' });
  assert.strictEqual(bad.ok, false);
  assert.strictEqual(bad.errors.direction, `${panel.labelOf('utility_combo_top', 'direction')}は一覧から選んでください`);
  assert.strictEqual(panel.validateUtility('utility_semnet_nope', SM_CASES.utility_ema.values).ok, false);
});

// 第十六陣の補助機能（7 個）の正常系の入力（欄の値は画面と同じく文字列）と、期待する要求の形
const NX_CASES = {
  utility_rule_conflicts: {
    values: { rules: '[{"match": "猫", "output": "cat"}, {"match": "猫", "output": "kitty"}]' },
    req: { rules: [['猫', 'cat'], ['猫', 'kitty']] },
  },
  utility_weighted_neighbors: { values: { distances: '[["猫", 1], ["犬", 2]]' }, req: { distances: [['猫', 1], ['犬', 2]] } },
  utility_shard_lookup: { values: { entries: '[["猫", 1], ["犬", 2]]', key: '猫' }, req: { entries: [['猫', 1], ['犬', 2]], key: '猫' } },
  utility_shard_size: {
    values: { lengths: '[12, 40, 7, 25]', lower: '8', upper: '64', quantiles: '[0.5, 0.9]' },
    req: { lengths: [12, 40, 7, 25], lower: 8, upper: 64, quantiles: [0.5, 0.9] },
  },
  utility_stop_compare: {
    values: { losses: '[2.0, 1.5, 1.4, 1.45]', max_steps: '1000', patience: '2', min_delta: '0.01', time_per_step: '0.5', time_budget: '300' },
    req: { losses: [2.0, 1.5, 1.4, 1.45], max_steps: 1000, patience: 2, min_delta: 0.01, time_per_step: 0.5, time_budget: 300 },
  },
  utility_activation_bytes: {
    values: { params_count: '1000000', activation_count: '4096', dtype: 'bf16' },
    req: { params_count: 1000000, activation_count: 4096, dtype: 'bf16' },
  },
  utility_estimate_check: { values: { estimate: '1024', measured: '980' }, req: { estimate: 1024, measured: 980 } },
};

// 第十六陣の型や範囲の誤りの例（op ごとに、誤った欄の名前と入力）
const NX_BAD = [
  ['utility_rule_conflicts', { rules: '[["猫", "cat"]]' }, 'rules'],
  ['utility_rule_conflicts', { rules: '[{"match": "猫"}]' }, 'rules'],
  ['utility_weighted_neighbors', { distances: '[["猫", 1.5]]' }, 'distances'],
  ['utility_weighted_neighbors', { distances: '[["猫", -1]]' }, 'distances'],
  ['utility_weighted_neighbors', { distances: '[[1, 1]]' }, 'distances'],
  ['utility_shard_lookup', { entries: '[["猫"]]', key: '猫' }, 'entries'],
  ['utility_shard_lookup', { entries: '[["猫", 1]]', key: ' ' }, 'key'],
  ['utility_shard_size', { lengths: '[0, 3]', lower: '8', upper: '64', quantiles: '[0.5]' }, 'lengths'],
  ['utility_shard_size', { lengths: '[1.5]', lower: '8', upper: '64', quantiles: '[0.5]' }, 'lengths'],
  ['utility_shard_size', { lengths: '[3]', lower: '8', upper: '64', quantiles: '[0]' }, 'quantiles'],
  ['utility_shard_size', { lengths: '[3]', lower: '8', upper: '64', quantiles: '[1.5]' }, 'quantiles'],
  ['utility_stop_compare', { losses: '["a"]', max_steps: '1', patience: '1', min_delta: '0', time_per_step: '1', time_budget: '1' }, 'losses'],
  ['utility_stop_compare', { losses: '[1]', max_steps: 'x', patience: '1', min_delta: '0', time_per_step: '1', time_budget: '1' }, 'max_steps'],
  ['utility_activation_bytes', { params_count: '1', activation_count: '1', dtype: 'fp8' }, 'dtype'],
  ['utility_activation_bytes', { params_count: '', activation_count: '1', dtype: 'fp32' }, 'params_count'],
  ['utility_estimate_check', { estimate: '1' }, 'measured'],
  ['utility_estimate_check', { records: '["a"]', estimate: '1' }, 'records'],
  ['utility_estimate_check', { records: '[1]' }, 'records'],
];

test('(nx-a) 第十六陣の補助機能（7 個）: 一覧・選択欄の名前・欄の定義がそろう', () => {
  assert.strictEqual(NX_OPS.length, 7, '7 個の op');
  for (const name of NX_OPS) {
    assert.ok(ops.indexOf(name) >= 0, `${name} は UTILITY_OPS に入っている`);
    assert.ok(typeof panel.UTILITY_TITLES[name] === 'string' && panel.UTILITY_TITLES[name].length > 0, `${name} に選択欄の名前がある`);
    assert.ok(Array.isArray(panel.UTILITY_FIELDS[name]) && panel.UTILITY_FIELDS[name].length > 0, `${name} に欄の定義がある`);
    const keys = panel.UTILITY_FIELDS[name].map((f) => f.key);
    assert.strictEqual(new Set(keys).size, keys.length, `${name} の欄の名前は重複しない`);
    for (const f of panel.UTILITY_FIELDS[name]) {
      assert.ok(['text', 'textarea', 'number', 'integer', 'json', 'select'].indexOf(f.kind) >= 0, `${name}.${f.key} の種類`);
      if (f.kind === 'select') {
        assert.ok(Array.isArray(f.options) && f.options.length >= 2, `${name}.${f.key} の選択肢`);
      }
    }
  }
  for (const name of NX_OPS.filter((n) => NX_CASES[n])) {
    const keys = panel.UTILITY_FIELDS[name].map((f) => f.key);
    for (const k of Object.keys(NX_CASES[name].values)) {
      assert.ok(keys.indexOf(k) >= 0, `${name} の欄に ${k} がある`);
    }
  }
});

test('(nx-b) 第十六陣の補助機能（7 個）: 正常系の欄の値から要求の形が合う', () => {
  for (const name of NX_OPS.filter((n) => NX_CASES[n])) {
    const chk = panel.validateUtility(name, NX_CASES[name].values);
    assert.strictEqual(chk.ok, true, `${name} は通る: ${JSON.stringify(chk.errors)}`);
    assert.deepStrictEqual(chk.errors, {});
    assert.deepStrictEqual(chk.req, NX_CASES[name].req, `${name} の要求`);
  }
  // 規則は見積もり欄の組と記録の一覧のどちらか一方で、記録の一覧だけを送る
  const rec = panel.validateUtility('utility_estimate_check', { records: '["見積もり 1024 実測 980"]', estimate: '', measured: '' });
  assert.strictEqual(rec.ok, true);
  assert.deepStrictEqual(rec.req, { records: ['見積もり 1024 実測 980'] });
});

test('(nx-c) 第十六陣の補助機能（7 個）: 空の入力は 7 個すべてで拒否され、画面の文言が errors に入る', () => {
  for (const name of NX_OPS) {
    const chk = panel.validateUtility(name, {});
    assert.strictEqual(chk.ok, false, `${name} は空を拒否する`);
    assert.deepStrictEqual(chk.req, {}, `${name} は要求を作らない`);
    const keys = Object.keys(chk.errors);
    assert.ok(keys.length > 0, `${name} に errors がある`);
    for (const k of keys) {
      assert.strictEqual(typeof chk.errors[k], 'string');
      assert.ok(chk.errors[k].length > 0, `${name}.${k} の文言が空でない`);
    }
  }
});

test('(nx-d) 第十六陣の補助機能（7 個）: 型と範囲の誤りは errors に入り、要求は作られない', () => {
  for (const [name, values, key] of NX_BAD) {
    const chk = panel.validateUtility(name, values);
    assert.strictEqual(chk.ok, false, `${name}.${key} の誤りは拒否する`);
    assert.deepStrictEqual(chk.req, {}, `${name} は要求を作らない`);
    assert.ok(typeof chk.errors[key] === 'string' && chk.errors[key].length > 0, `${name} の errors に ${key} の文言が入る: ${JSON.stringify(chk.errors)}`);
  }
});

test('(nx-e) 第十六陣の補助機能（7 個）: 未知の選択肢と未知の op 名は既存の検査で拒否される', () => {
  const bad = panel.validateUtility('utility_activation_bytes', { ...NX_CASES.utility_activation_bytes.values, dtype: 'fp8' });
  assert.strictEqual(bad.ok, false);
  assert.strictEqual(bad.errors.dtype, `${panel.labelOf('utility_activation_bytes', 'dtype')}は一覧から選んでください`);
  assert.strictEqual(panel.validateUtility('utility_shard_nope', NX_CASES.utility_shard_lookup.values).ok, false);
});

// 第十七陣の正常系の入力（欄の値は画面と同じく文字列）と、期待する要求の形
const S17_CASES = {
  utility_action_search: { values: { text: ' 要約 ' }, req: { text: '要約' } },
  utility_action_combine: { values: { first: ' a ', second: 'b' }, req: { first: 'a', second: 'b' } },
  utility_score_aggregate: {
    values: { scores: '{"acc": 0.9, "f1": 0.8}', weights: '{"acc": 1, "f1": 2}', missing: 'zero' },
    req: { scores: { acc: 0.9, f1: 0.8 }, weights: { acc: 1, f1: 2 }, missing: 'zero' },
  },
  utility_retention_check: {
    values: { before: '{"acc": 0.9}', after: '{"acc": 0.88}', tolerance: '0.05', rare: '' },
    req: { before: { acc: 0.9 }, after: { acc: 0.88 }, tolerance: 0.05 },
  },
  utility_recycle_plan: {
    values: { units: '[{"name": "a"}]', budget_params: '1000', rounds: '2' },
    req: { units: [{ name: 'a' }], budget_params: 1000, rounds: 2 },
  },
  utility_capability_match: {
    values: { records: '[{"model": "m1", "capabilities": {"code": 1}}]', required: '{"code": 1}' },
    req: { records: [{ model: 'm1', capabilities: { code: 1 } }], required: { code: 1 } },
  },
  utility_usage_profile: {
    values: { records: '[{"use": "要約", "count": 3}]', top: '' }, req: { records: [{ use: '要約', count: 3 }] },
  },
  utility_export_plan: {
    values: { source: ' safetensors ', target: 'gguf', quant: 'q4_0' },
    req: { source: 'safetensors', target: 'gguf', quant: 'q4_0' },
  },
};

// 第十七陣の型・範囲・選択の誤り（op ごとに、誤った欄の名前と入力）
const S17_BAD = [
  ['utility_action_search', { text: '' }, 'text'],
  ['utility_action_combine', { first: 'a', second: ' ' }, 'second'],
  ['utility_score_aggregate', { scores: '[1]', weights: '{}' }, 'scores'],
  ['utility_score_aggregate', { scores: '{}', weights: '{}', missing: 'max' }, 'missing'],
  ['utility_retention_check', { before: '{}', after: '{}', tolerance: 'abc' }, 'tolerance'],
  ['utility_retention_check', { before: '{}', after: '{}', tolerance: '0.1', rare: '{}' }, 'rare'],
  ['utility_recycle_plan', { units: '[1]', budget_params: '-1', rounds: '1' }, 'budget_params'],
  ['utility_recycle_plan', { units: '[1]', budget_params: '10', rounds: '0' }, 'rounds'],
  ['utility_recycle_plan', { units: '{}', budget_params: '10', rounds: '1' }, 'units'],
  ['utility_capability_match', { records: '[{"model": "", "capabilities": {}}]', required: '{}' }, 'records'],
  ['utility_capability_match', { records: '[{"model": "m", "capabilities": []}]', required: '{}' }, 'records'],
  ['utility_capability_match', { records: '[{"model": "m", "capabilities": {}}]', required: '[1]' }, 'required'],
  ['utility_usage_profile', { records: '[{"use": "要約", "count": "3"}]', top: '' }, 'records'],
  ['utility_usage_profile', { records: '[{"use": "要約", "count": 3}]', top: 'x' }, 'top'],
  ['utility_export_plan', { source: 'a', target: 'b', quant: '' }, 'quant'],
];

test('(s17-a) 第十七陣の補助機能（8 個）: 正常系は要求の形が合い、任意の欄は省けば要求に入らない', () => {
  for (const name of S17_OPS) {
    assert.ok(ops.indexOf(name) >= 0, `${name} は UTILITY_OPS にある`);
    assert.ok(typeof panel.UTILITY_TITLES[name] === 'string' && panel.UTILITY_TITLES[name].length > 0, `${name} に文言がある`);
    const keys = panel.UTILITY_FIELDS[name].map((f) => f.key);
    assert.ok(keys.length > 0, `${name} に欄がある`);
    const c = S17_CASES[name];
    assert.ok(c, `正常系の入力がある: ${name}`);
    const chk = panel.validateUtility(name, c.values);
    assert.strictEqual(chk.ok, true, `${name} は通る: ${JSON.stringify(chk.errors)}`);
    assert.deepStrictEqual(chk.req, c.req, `${name} の要求`);
    for (const k of Object.keys(c.values)) {
      assert.ok(keys.indexOf(k) >= 0, `${name} の欄に ${k} がある`);
    }
  }
  // 任意の欄に値があれば要求に入る（上位の件数・欠けた評価値の扱い・まれな項目）
  const top = panel.validateUtility('utility_usage_profile', { ...S17_CASES.utility_usage_profile.values, top: '5' });
  assert.strictEqual(top.ok, true, JSON.stringify(top.errors));
  assert.deepStrictEqual(top.req, { records: [{ use: '要約', count: 3 }], top: 5 });
  const rare = panel.validateUtility('utility_retention_check', { ...S17_CASES.utility_retention_check.values, rare: '["acc"]' });
  assert.strictEqual(rare.ok, true, JSON.stringify(rare.errors));
  assert.deepStrictEqual(rare.req.rare, ['acc']);
  const noMissing = panel.validateUtility('utility_score_aggregate', { ...S17_CASES.utility_score_aggregate.values, missing: '' });
  assert.strictEqual(noMissing.ok, true);
  assert.strictEqual(Object.prototype.hasOwnProperty.call(noMissing.req, 'missing'), false);
});

test('(s17-b) 第十七陣の補助機能（8 個）: 空の入力は 8 個すべてで拒否され、画面の文言が errors に入る', () => {
  for (const name of S17_OPS) {
    const chk = panel.validateUtility(name, {});
    assert.strictEqual(chk.ok, false, `${name} は空を拒否する`);
    assert.deepStrictEqual(chk.req, {}, `${name} は要求を作らない`);
    const keys = Object.keys(chk.errors);
    assert.ok(keys.length > 0, `${name} に errors がある`);
    for (const k of keys) {
      assert.strictEqual(typeof chk.errors[k], 'string');
      assert.ok(chk.errors[k].length > 0, `${name}.${k} の文言が空でない`);
    }
  }
});

test('(s17-c) 第十七陣の補助機能（8 個）: 型・範囲・選択の誤りは errors に入り、要求は作られない。未知の op 名は拒否される', () => {
  for (const [name, values, key] of S17_BAD) {
    const chk = panel.validateUtility(name, values);
    assert.strictEqual(chk.ok, false, `${name}.${key} の誤りは拒否する`);
    assert.deepStrictEqual(chk.req, {}, `${name} は要求を作らない`);
    assert.ok(typeof chk.errors[key] === 'string' && chk.errors[key].length > 0, `${name} の errors に ${key} の文言が入る: ${JSON.stringify(chk.errors)}`);
  }
  assert.strictEqual(panel.validateUtility('utility_export_plan_nope', S17_CASES.utility_export_plan.values).ok, false);
});
