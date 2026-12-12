package main

import (
	"context"
	"encoding/json"
	"testing"
)

// {"責務":{"TestUntestedOpsRejectEmptyRequestOverGo":"Go の入口で、まだ個別の試験が無い op に空の要求を渡すと、成功せずエラーで止まることを確かめる"},
//
//	"処理":["試験の対象の op 名を一覧にする","各 op に空の JSON（{}）を runTrainer で渡す","エラーが返ることを確かめる（成功した・パニックした場合は失敗）"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Errorf）",
//	"副作用":"なし（一時ファイルを作らない）",
//	"エラー":"空の要求で成功した op は、必要な入力を検査していないとして失敗させる"}
func TestUntestedOpsRejectEmptyRequestOverGo(t *testing.T) {
	ops := []string{
		"crf_evaluate", "crf_predict",
		"hybrid_evaluate", "hybrid_predict",
		"image_label_evaluate", "image_label_predict", "image_label_report",
		"judgment_evaluate", "judgment_predict",
		"linear_evaluate",
		"runtime_caption", "runtime_evaluate",
		"runtime_generate", "runtime_judgment_predict",
		"img2txt_evaluate", "img2txt_generate", "img2txt_train",
		"openai_compat_check", "openai_compat_eval", "openai_image_generate",
		"package_describe", "preset_apply", "int8_export", "tokenize", "detokenize", "tokenizer_roundtrip", "benchcsv_export", "bench_table", "benchmark_suite", "generation_agreement", "model_fetch", "import_open_weights", "lr_search", "prune", "prune_rounds", "distill", "postprocess", "rules_build", "rules_evaluate", "agent_config_run", "compile_check", "spill_check", "idle_window_check", "profile_defaults",
		"ranker_evaluate",
		"regrowth", "embed_build", "embed_search", "composite_run", "seq2seq_train", "seq2seq_generate",
		"strata_evaluate", "strata_image_describe", "strata_judge",
		"text_cnn_evaluate", "text_cnn_predict",
	}
	for _, op := range ops {
		op := op
		t.Run(op, func(t *testing.T) {
			res, err := runTrainer(context.Background(), op, []byte(`{}`))
			if err == nil {
				t.Fatalf("空の要求で成功しました: %s", res)
			}
		})
	}
}

// {"責務":{"TestRuntimeContractReadOnlyOverGo":"runtime_contract は読むだけの表なので、空の要求でも Runtime の一覧（native を含む）を返すことを確かめる"},
//
//	"処理":["runtime_contract を空の要求で runTrainer に渡す","戻りの runtimes に native があることを確かめる"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatal）",
//	"副作用":"なし",
//	"エラー":"一覧が返らない、または native が無い場合はテストを失敗させる"}
func TestRuntimeContractReadOnlyOverGo(t *testing.T) {
	res, err := runTrainer(context.Background(), "runtime_contract", []byte(`{}`))
	if err != nil {
		t.Fatalf("runtime_contract: %v", err)
	}
	var got struct {
		Runtimes map[string]any `json:"runtimes"`
	}
	if err := json.Unmarshal(res, &got); err != nil {
		t.Fatal(err)
	}
	if _, ok := got.Runtimes["native"]; !ok {
		t.Fatalf("native の一覧がありません: %s", res)
	}
}
