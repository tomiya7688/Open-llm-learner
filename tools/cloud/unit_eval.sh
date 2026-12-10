#!/usr/bin/env bash
# 作業単位の評価を一度に行う。文書の検査・CI と同じ検査・変更量・学習MODの試験を順に実行し、結果を表にまとめる。
# 表は失敗を先頭に並べ、各項目の時間（秒）を書く。項目の結果は行ごとに TSV で残し、表はそこから作る。
# 使い方: tools/cloud/unit_eval.sh [base（既定 origin/main）] [証跡の出力先（既定 作業ツリー外の一時ディレクトリ）]
# 失敗した項目があれば、最後に非ゼロで終わる。成功扱いにしない（未実行の項目は「未実行」と書く）。
set -uo pipefail

BASE=${1:-origin/main}
ROOT=$(git rev-parse --show-toplevel)
GIT_DIR=$(git rev-parse --absolute-git-dir)
BASE_SHA=$(git rev-parse --short "$BASE" 2>/dev/null || echo unknown)
HEAD_SHA=$(git rev-parse --short HEAD)
# 証跡の既定の置き場所: .git/unit/evidence/eval-<HEAD>-<基点>（作業ツリーの外。基点ごとに残る）
OUT=${2:-$GIT_DIR/unit/evidence/eval-$HEAD_SHA-$BASE_SHA}
mkdir -p "$OUT"
cd "$ROOT"

FAILED=0
REPORT="$OUT/unit_eval.md"
ROWS="$OUT/unit_eval_rows.tsv"
: > "$ROWS"

# ログの最後の意味のある行を取る（括弧だけの行は飛ばし、表を崩す「|」と、タブは除く）
last_note() {
  grep -av '^[][{}[:space:]]*$' "$1" | tail -n 1 | tr -d '|\t' | tr -s ' '
}

# 1 項目を実行し、時間と結果を TSV に一行足す。ログは証跡ディレクトリに残し、表には末尾1行だけ書く。
run_item() {
  local name=$1; shift
  local log="$OUT/$(echo "$name" | tr -c 'A-Za-z0-9\n' '_').log"
  local start end status
  start=$(date +%s)
  if "$@" > "$log" 2>&1; then status=通過; else status=失敗; FAILED=1; fi
  end=$(date +%s)
  printf '%s\t%s\t%s\t%s\n' "$status" "$name" "$((end - start))" "$(last_note "$log")" >> "$ROWS"
}

run_item "文書の検査" python3 tools/check_docs.py docs
run_item "リンクの検査" python3 tools/check_links.py AGENTS.md docs/README.md
run_item "CI と同じ検査" tools/cloud/ci_steps.sh
run_item "学習MODの試験（race）" bash -c 'cd core && go test -race -count=1 -timeout 60m ./cmd/mods/train/'
run_item "停止フックの試験" python3 tools/cloud/test_unit_stop.py
run_item "候補表の試験" python3 tools/cloud/test_pick_units.py
run_item "評価の表の試験" python3 tools/cloud/test_render_eval_table.py
run_item "データ検査の試験" python3 core/cmd/mods/train/test_datacheck.py
run_item "照合を通す判断・説明文の試験" python3 core/cmd/mods/train/test_runtime_verified.py
run_item "Strata による判断ラベルの試験" python3 core/cmd/mods/train/test_strata_judge.py
run_item "画像分類の判断の試験" python3 core/cmd/mods/train/test_image_label.py
run_item "手順の実行器の試験" python3 core/cmd/mods/train/test_pipeline.py
run_item "候補表の検査の試験" python3 tools/cloud/test_check_backlog.py
run_item "量のゲートの試験" python3 tools/cloud/test_unit_gate.py
run_item "変更量の数え方の試験" python3 tools/cloud/test_unit_size.py
run_item "単位の開始の試験" python3 tools/cloud/test_unit_start.py
run_item "「次」の合図の試験" python3 tools/cloud/test_prompt_hook.py
run_item "保存の形式（safetensors）の試験" python3 core/cmd/mods/train/test_safetensors.py
run_item "学習の記録の試験" python3 core/cmd/mods/train/test_train_log.py
run_item "保存の失敗の試験" python3 core/cmd/mods/train/test_checkpoint_atomic.py
run_item "評価の数えの試験" python3 core/cmd/mods/train/test_eval_count.py
run_item "バイトペア符号化の試験" python3 core/cmd/mods/train/test_bpe.py
run_item "LoRA の対象の試験" python3 core/cmd/mods/train/test_lora_target.py
run_item "オープンウェイトの取り込みの試験（HF の Llama 形式）" python3 core/cmd/mods/train/test_open_weights.py
run_item "オープンウェイトの語彙 ids の試験（U283）" python3 core/cmd/mods/train/test_open_weights_ids.py
run_item "学習率の探索の試験" python3 core/cmd/mods/train/test_tune.py
run_item "Markdown・コードの入力の試験" python3 core/cmd/mods/train/test_textinput.py
run_item "枝刈りの試験" python3 core/cmd/mods/train/test_prune.py
run_item "疎な保存の試験" python3 core/cmd/mods/train/test_sparse_store.py
run_item "入出力の補正の試験" python3 core/cmd/mods/train/test_postprocess.py
run_item "設定ファイルからの探索の試験" python3 core/cmd/mods/train/test_tune_run.py
run_item "言語・文書ルールの教師データの試験" python3 core/cmd/mods/train/test_rules_teach.py
run_item "エージェントの設定と記録の試験" python3 core/cmd/mods/train/test_agent_config.py
run_item "エージェントの周辺スクリプトの試験" python3 core/cmd/mods/train/test_agent_script.py
run_item "学習の早期終了の試験" python3 core/cmd/mods/train/test_early_stop.py
run_item "早期終了の途中再開の試験（U298）" python3 core/cmd/mods/train/test_resume_early_stop.py
run_item "学習率の規則と途中再開の試験（U301・U302）" python3 core/cmd/mods/train/test_resume_schedule.py
run_item "純正Runtime 向けの学習の制約の試験（U269）" python3 core/cmd/mods/train/test_runtime_profile.py
run_item "int8 の保存の往復の試験（U269b）" python3 core/cmd/mods/train/test_int8_store.py
run_item "計測の記録 profile.json の試験（U303）" python3 core/cmd/mods/train/test_profile_record.py
run_item "int8 だけの成果物の読込みの試験（U304）" python3 core/cmd/mods/train/test_load_int8.py
run_item "ID の入出力の試験（U305）" python3 core/cmd/mods/train/test_token_ids.py
run_item "HF の BPE トークナイザの試験（U307）" python3 core/cmd/mods/train/test_hf_tokenizer.py
run_item "HF の固定の対応表（ゴールデン）試験（U321）" python3 core/cmd/mods/train/test_hf_golden.py
run_item "tokenize / detokenize の試験（U311）" python3 core/cmd/mods/train/test_tokenize_ops.py
run_item "HF 語彙の成果物に文字列で生成する試験（U312）" python3 core/cmd/mods/train/test_text_prompt_ids.py
run_item "stream での文字列の prompt の試験（U313）" python3 core/cmd/mods/train/test_stream_text_prompt.py
run_item "学習データの種類の絞り込みの試験（U314）" python3 core/cmd/mods/train/test_dataset_kinds.py
run_item "評価の固定表の試験（U315）" python3 core/cmd/mods/train/test_bench_table.py
run_item "評価のまとめ実行（閾値と合否）の試験（benchsuite）" python3 core/cmd/mods/train/test_benchsuite.py
run_item "評価の比較表（benchcompare）の試験" python3 core/cmd/mods/train/test_benchcompare.py
run_item "評価の履歴（benchmark_history）の試験" python3 core/cmd/mods/train/test_benchhistory.py
run_item "トークナイザの往復検査（tokenizer_roundtrip）の試験" python3 core/cmd/mods/train/test_tokenizer_roundtrip.py
run_item "評価の履歴の op（benchhistory_ops）の試験" python3 core/cmd/mods/train/test_benchhistory_ops.py
run_item "trainer op の配線（tokenizer_roundtrip / benchcsv_export）の試験" python3 core/cmd/mods/train/test_ops_wiring.py
run_item "比較表のCSV書き出し（benchcsv）の試験" python3 core/cmd/mods/train/test_benchcsv.py
run_item "生成の補正の試験" python3 core/cmd/mods/train/test_generate_postprocess.py
run_item "語彙の整合の試験" python3 core/cmd/mods/train/test_vocab_integrity.py
run_item "枝刈りの割合ごとの計測の試験" python3 core/cmd/mods/train/test_prune_sweep.py
run_item "疎な成果物の量子化の試験" python3 core/cmd/mods/train/test_quantize_sparse.py
run_item "torch.compile の確認の試験" python3 core/cmd/mods/train/test_compile_check.py
run_item "蒸留の試験" python3 core/cmd/mods/train/test_distill.py
run_item "注意の射影への LoRA の試験" python3 core/cmd/mods/train/test_attn_lora.py
run_item "GRU の試験" python3 core/cmd/mods/train/test_gru.py
run_item "N-gram の試験" python3 core/cmd/mods/train/test_ngram.py
run_item "学習しない Recipe の試験" python3 core/cmd/mods/train/test_rule_recipe.py
run_item "BM25 の試験" python3 core/cmd/mods/train/test_bm25.py
run_item "エージェントの検索の道具の試験" python3 core/cmd/mods/train/test_agent_rule_tools.py
run_item "線形の順位付けの試験" python3 core/cmd/mods/train/test_ranker.py
run_item "生成の停止条件の試験" python3 core/cmd/mods/train/test_stopping.py
run_item "成果物の大きさの上限の試験" python3 core/cmd/mods/train/test_artifact_size.py
run_item "学習しない・n-gram の不正入力の拒否の試験" python3 core/cmd/mods/train/test_recipe_refusals.py
run_item "画像エンコーダ（ViT）の特徴の試験" python3 core/cmd/mods/train/test_vit_encoder.py
run_item "img2txt の ViT の経路の試験" python3 core/cmd/mods/train/test_img2txt_vit.py
run_item "評価の表への画像の説明文の試験" python3 core/cmd/mods/train/test_evaltable_img2txt.py
run_item "画像分類の ViT の経路の試験" python3 core/cmd/mods/train/test_image_label_vit.py
run_item "判断 Task の N-gram 版の試験" python3 core/cmd/mods/train/test_ngram_label.py
run_item "op の対応の検査" python3 tools/cloud/check_ops.py
run_item "N-gram の操作の試験" python3 core/cmd/mods/train/test_ngram_ops.py
run_item "線形分類の試験" python3 core/cmd/mods/train/test_linear_text.py
run_item "Text CNN の試験" python3 core/cmd/mods/train/test_text_cnn.py
run_item "判断 Task の Text CNN 版の試験" python3 core/cmd/mods/train/test_text_cnn_label.py
run_item "判断 Task の Hybrid 版の試験" python3 core/cmd/mods/train/test_hybrid_label.py
run_item "判断 Task の SSM 版の試験" python3 core/cmd/mods/train/test_ssm_label.py
run_item "モデルパッケージの試験" python3 core/cmd/mods/train/test_package.py
run_item "外部の画像生成の試験" python3 core/cmd/mods/train/test_openai_image.py
run_item "外部画像生成への経路の試験" python3 core/cmd/mods/train/test_package_external.py
run_item "パッケージの色の画像説明の試験" python3 core/cmd/mods/train/test_package_color.py
run_item "生成画像の色（PPM）の試験" python3 core/cmd/mods/train/test_txt2img_color.py
run_item "外部ランタイムの比較の試験" python3 core/cmd/mods/train/test_openai_compat_eval.py
run_item "設計書と実装の記述の一致の試験" python3 core/cmd/mods/train/test_doc_consistency.py
run_item "Strata の画像入力の試験" python3 core/cmd/mods/train/test_strata_image.py
run_item "用途プリセットと学習規則の試験" python3 core/cmd/mods/train/test_presets.py
run_item "プリセット × 規則 × 境界の全組み合わせの試験" python3 core/cmd/mods/train/test_preset_matrix.py
run_item "オープンウェイトの取得の試験" python3 core/cmd/mods/train/test_model_fetch.py
run_item "学習率の規則の試験" python3 core/cmd/mods/train/test_lr_schedule.py
run_item "エージェントのパッケージ道具の試験" python3 core/cmd/mods/train/test_agent_package.py
run_item "モデルパッケージの HTTP 配信の試験" python3 core/cmd/mods/train/test_serve_package.py
run_item "エージェントのパッケージ道具の試験" python3 core/cmd/mods/train/test_agent_package.py
run_item "CRF の試験" python3 core/cmd/mods/train/test_crf.py
run_item "SSM の試験" python3 core/cmd/mods/train/test_ssm.py
run_item "Hybrid の試験" python3 core/cmd/mods/train/test_hybrid.py
run_item "GGUF の書き出しの試験" python3 core/cmd/mods/train/test_gguf.py
run_item "manifest の書き出しの試験" python3 core/cmd/mods/train/test_manifest.py
run_item "Strata 導入機の試験" python3 -m unittest discover -s tools/strata_adapter
run_item "純正 Runtime の試験" python3 core/cmd/mods/train/test_runtime_native.py
run_item "判断 Task の試験" python3 core/cmd/mods/train/test_judgment.py
run_item "画像の判断 Task の試験" python3 core/cmd/mods/train/test_judgment_image.py
run_item "配布用の量子化版の試験" python3 core/cmd/mods/train/test_quantize.py
run_item "フォルダの学習データの試験" python3 core/cmd/mods/train/test_dataset_folder.py
run_item "フォルダの学習データ（レシピ）の試験" python3 core/cmd/mods/train/test_dataset_folder_recipes.py
run_item "img2txt の試験" python3 core/cmd/mods/train/test_img2txt.py
run_item "評価の表の試験" python3 core/cmd/mods/train/test_evaltable.py
run_item "データ検査の試験" python3 core/cmd/mods/train/test_datacheck.py
run_item "照合を通す判断・説明文の試験" python3 core/cmd/mods/train/test_runtime_verified.py
run_item "Strata による判断ラベルの試験" python3 core/cmd/mods/train/test_strata_judge.py
run_item "画像分類の判断の試験" python3 core/cmd/mods/train/test_image_label.py
run_item "手順の実行器の試験" python3 core/cmd/mods/train/test_pipeline.py
run_item "txt2img の要求の試験" python3 core/cmd/mods/train/test_txt2img.py
run_item "エージェントの実行器の試験" python3 core/cmd/mods/train/test_agent.py
run_item "エージェントの道具の内部の失敗の試験" python3 core/cmd/mods/train/test_agent_tool_failure.py
run_item "Dataset の事前検査の試験" python3 core/cmd/mods/train/test_preflight.py
run_item "Dataset の事前検査の境界値の試験" python3 core/cmd/mods/train/test_preflight_edges.py
run_item "構造化 Target の検査の試験" python3 core/cmd/mods/train/test_target_json.py
run_item "純正 Runtime の説明文生成（img2txt）の試験" python3 core/cmd/mods/train/test_runtime_caption.py
run_item "エージェントの境界値の試験" python3 core/cmd/mods/train/test_agent_edges.py
run_item "エージェントの道具（データ検査）の許可の試験" python3 core/cmd/mods/train/test_agent_dataset_tool.py
run_item "Dataset Mapping の試験" python3 core/cmd/mods/train/test_dataset_map.py
run_item "OpenAI 互換ランタイムの通信の試験" python3 core/cmd/mods/train/test_openai_client.py
run_item "OpenAI 互換ランタイムの op の試験" python3 core/cmd/mods/train/openai_compat_op_test.py
run_item "純正 Runtime の配信の試験（N-gram）" python3 core/cmd/mods/train/test_serve.py
run_item "純正 Runtime の配信の試験（神経・gru）" python3 core/cmd/mods/train/test_serve_neural.py
run_item "純正 Runtime の起動口の試験" python3 core/cmd/mods/train/test_serve_main.py
run_item "画像生成の配信の試験" python3 core/cmd/mods/train/test_serve_image.py
run_item "説明文の配信の試験" python3 core/cmd/mods/train/test_serve_caption.py
run_item "配信の共通の堅牢化の試験" python3 core/cmd/mods/train/test_serve_common.py
run_item "データの分割の境界値の試験" python3 core/cmd/mods/train/test_split_edges.py
run_item "判断とN-gramの境界値の試験" python3 core/cmd/mods/train/test_recipe_edges.py
run_item "評価の表の境界値の試験" python3 core/cmd/mods/train/test_evaltable_edges.py
run_item "学習の再開と LoRA の試験" python3 core/cmd/mods/train/test_resume_lora.py
run_item "checkpoint の保存先（専用ブランチ）の試験" python3 tools/cloud/test_checkpoint_store.py
run_item "保存先を挟んだ学習の再開の試験" python3 core/cmd/mods/train/test_resume_store.py
run_item "パッケージの段階応答の試験" python3 core/cmd/mods/train/test_package_stream.py
run_item "POST /package の段階応答（NDJSON）の試験" python3 core/cmd/mods/train/test_serve_package_stream.py
run_item "複数列の Contract の試験" python3 core/cmd/mods/train/test_contract_columns.py
run_item "純正 Runtime の複数 arch の一致の試験" python3 core/cmd/mods/train/test_runtime_arches.py
run_item "画像入力の判断の境界値の試験" python3 core/cmd/mods/train/test_image_label_edges.py
run_item "BPE の高速な符号化の試験" python3 core/cmd/mods/train/test_bpe_fast.py
run_item "BPE の規則の学習（差分で数える）の試験" python3 core/cmd/mods/train/test_bpe_learn.py
run_item "BPE の区切り（gpt2）を挟んだ往復の試験" python3 core/cmd/mods/train/test_bpe_pre_roundtrip.py
run_item "画像付きデータの事前検査の試験" python3 core/cmd/mods/train/test_image_preflight.py
run_item "データの分割の検査の試験" python3 core/cmd/mods/train/test_split_check.py
run_item "Runtime 契約の宣言の試験" python3 core/cmd/mods/train/test_contract.py
run_item "公式カタログの照合の試験" python3 core/cmd/mods/train/test_recipe_catalog.py
run_item "設計書の試験名の検査の試験" python3 tools/cloud/test_check_design_tests.py
run_item "設計書の試験名の検査" python3 tools/cloud/check_design_tests.py

# 変更量は判定だけを表に書く（届かなくても失敗にはしない。届かない理由は報告で書く）
SIZE=$(tools/cloud/unit_size.sh "$BASE" 2>&1 | tail -n 2 | tr '\n' ' ')
printf '%s\t%s\t%s\t%s\n' "参考" "変更量（目安 5000 行）" "-" "${SIZE//|/}" >> "$ROWS"

# 表: 失敗を先頭（作り方は render_eval_table.sh で試験する）
"$(dirname "$0")/render_eval_table.sh" "$ROWS" > "$REPORT"

# 評価の一行を、基点ごとの履歴に残す（時刻・HEAD・基点・失敗の数・証跡の場所）
EVAL_LOG="$GIT_DIR/unit/evidence/eval-$BASE_SHA.tsv"
mkdir -p "$(dirname "$EVAL_LOG")"
printf '%s\t%s\t%s\t%s\t%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$HEAD_SHA" "$BASE_SHA" \
  "$(awk -F'\t' '$1=="失敗" { n++ } END { print n+0 }' "$ROWS")" "$OUT" >> "$EVAL_LOG"

echo "証跡: $REPORT"
cat "$REPORT"
exit $FAILED
