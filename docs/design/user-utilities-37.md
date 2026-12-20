# 利用者の補助機能の配線（第四十六陣）

> 目的: 未配線の検査関数（neo_*_check）を、wire_*.py と配信 op にして、学習画面とチャット画面から呼べるようにする。第四十六陣の候補は 48 件（W169〜W216）。
> 状態: 設計中

## 候補（48 件）

| ID | 検査モジュール | 関数 | 引数 | 配信 op 名 |
| --- | --- | --- | --- | --- |
| W169 | neo_agent_backoff_ms_check | neo_agent_backoff_ms_check | ms | utility_agent_backoff_ms_check_op |
| W170 | neo_api_key_present_check | neo_api_key_present_check | key: str | None | utility_api_key_present_check_op |
| W171 | neo_ascii_check | ascii_printable_check | text: str | utility_ascii_check_op |
| W172 | neo_bench_name_check | neo_bench_name_check | name | utility_bench_name_check_op |
| W173 | neo_best_metric_mode_check | neo_best_metric_mode_check | mode: str | utility_best_metric_mode_check_op |
| W174 | neo_beta_pair_check | beta_pair_check | betas: list | utility_beta_pair_check_op |
| W175 | neo_blank_line_check | blank_line_check | lines: list[str] | utility_blank_line_check_op |
| W176 | neo_bubble_width_check | check_bubble_width | width: int | utility_bubble_width_check_op |
| W177 | neo_budget_check | neo_budget_check | used: int, budget: int | utility_budget_check_op |
| W178 | neo_busy_pause_check | neo_busy_pause_check | cpu_percent: int, limit: int | utility_busy_pause_check_op |
| W179 | neo_caption_length_check | caption_length_check | caption: str | utility_caption_length_check_op |
| W180 | neo_char_ratio_check | ascii_ratio | text: str | utility_char_ratio_check_op |
| W181 | neo_chat_attachment_kind_check | neo_chat_attachment_kind_check | kind: str | utility_chat_attachment_kind_check_op |
| W182 | neo_chat_attachment_name_check | neo_chat_attachment_name_check | name: str | utility_chat_attachment_name_check_op |
| W183 | neo_chat_audio_length_check | neo_chat_audio_length_check | length | utility_chat_audio_length_check_op |
| W184 | neo_chat_bubble_width_check | neo_chat_bubble_width_check | value: int | utility_chat_bubble_width_check_op |
| W185 | neo_chat_code_block_lang_check | neo_chat_code_block_lang_check | lang | utility_chat_code_block_lang_check_op |
| W186 | neo_chat_code_fence_check | neo_chat_code_fence_check | fence_count: int | utility_chat_code_fence_check_op |
| W187 | neo_chat_context_fill_check | neo_chat_context_fill_check | ratio: float, cap: float | utility_chat_context_fill_check_op |
| W188 | neo_chat_context_used_check | neo_chat_context_used_check | used: int, limit: int | utility_chat_context_used_check_op |
| W189 | neo_chat_copy_format_check | copy_format_check | fmt | utility_chat_copy_format_check_op |
| W190 | neo_chat_edit_check | neo_chat_edit_check | original: str, edited: str | utility_chat_edit_check_op |
| W191 | neo_chat_edit_state_check | neo_chat_edit_state_check | state | utility_chat_edit_state_check_op |
| W192 | neo_chat_empty_input_check | neo_chat_empty_input_check | value: str | utility_chat_empty_input_check_op |
| W193 | neo_chat_export_name_check | neo_chat_export_name_check | name | utility_chat_export_name_check_op |
| W194 | neo_chat_folder_name_check | neo_chat_folder_name_check | name | utility_chat_folder_name_check_op |
| W195 | neo_chat_font_size_check | neo_chat_font_size_check | value | utility_chat_font_size_check_op |
| W196 | neo_chat_history_trim_check | chat_history_trim_check | history_count: int, limit: int | utility_chat_history_trim_check_op |
| W197 | neo_chat_image_aspect_check | neo_chat_image_aspect_check | aspect: str | utility_chat_image_aspect_check_op |
| W198 | neo_chat_image_batch_check | neo_chat_image_batch_check | count: int | utility_chat_image_batch_check_op |
| W199 | neo_chat_image_type_check | neo_chat_image_type_check | kind: str | utility_chat_image_type_check_op |
| W200 | neo_chat_import_format_check | chat_import_format_check | fmt: str | utility_chat_import_format_check_op |
| W201 | neo_chat_keep_alive_check | neo_chat_keep_alive_check | sec: int, limit: int | utility_chat_keep_alive_check_op |
| W202 | neo_chat_keyboard_shortcut_check | neo_chat_keyboard_shortcut_check | shortcut | utility_chat_keyboard_shortcut_check_op |
| W203 | neo_chat_language_code_check | neo_chat_language_code_check | code | utility_chat_language_code_check_op |
| W204 | neo_chat_markdown_heading_check | neo_chat_markdown_heading_check | level: int | utility_chat_markdown_heading_check_op |
| W205 | neo_chat_max_tokens_check | neo_chat_max_tokens_check | max_tokens: int, limit: int | utility_chat_max_tokens_check_op |
| W206 | neo_chat_message_id_check | neo_chat_message_id_check | number: int | utility_chat_message_id_check_op |
| W207 | neo_chat_message_len_check | neo_chat_message_len_check | length, limit | utility_chat_message_len_check_op |
| W208 | neo_chat_mic_state_check | neo_chat_mic_state_check | state | utility_chat_mic_state_check_op |
| W209 | neo_chat_mode_cores_check | neo_chat_mode_cores_check | mode: str, cores: int, total: int | utility_chat_mode_cores_check_op |
| W210 | neo_chat_mode_yield_check | neo_chat_mode_yield_check | mode: str, training_requested: bool | utility_chat_mode_yield_check_op |
| W211 | neo_chat_name_check | neo_chat_name_check | name: str | utility_chat_name_check_op |
| W212 | neo_chat_newline_check | neo_chat_newline_check | value: str | utility_chat_newline_check_op |
| W213 | neo_chat_notify_check | neo_chat_notify_check | setting | utility_chat_notify_check_op |
| W214 | neo_chat_pin_count_check | neo_chat_pin_count_check | count, limit | utility_chat_pin_count_check_op |
| W215 | neo_chat_quiet_hours_check | neo_chat_quiet_hours_check | start, end | utility_chat_quiet_hours_check_op |
| W216 | neo_chat_reaction_check | neo_chat_reaction_check | reaction | utility_chat_reaction_check_op |

## 完了条件

- 各候補の wire_*.py と test_wire_*.py が試験を通す。
- assist_ops35.py と test_assist_ops35.py が登録と非辞書の入力の InputError を確かめる。
- serve_main.py に登録ブロックと LEARN_OPS 行が入る。
