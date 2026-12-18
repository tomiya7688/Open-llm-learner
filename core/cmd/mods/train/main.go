// 参照用学習MOD「official.train」。小さな言語モデル（Transformer・LSTM）を、テキストから学習・生成・評価する。
// 計算は同梱の trainer.py（PyTorch）に任せ、この MOD は進捗の中継と誤りの符号づけを行う。
// 権限: host.filesystem.read（学習データ）、host.filesystem.write（成果物のフォルダ）。
// 設計: docs/design/first-language-model-training.md
package main

import (
	"bufio"
	"bytes"
	"context"
	"encoding/json"
	"io"
	"os"
	"os/exec"
	"strings"

	_ "embed"

	"github.com/tomiya7688/open-llm-learner/core/internal/modsdk"
)

// trainerSource は学習の本体（PyTorch）。MOD の実行ファイルに埋め込み、配布先で別ファイルを要らなくする。
//
//go:embed trainer.py
var trainerSource string

// {"責務":{"main":"official.train を起動し、train・generate・evaluate の動作を登録する"},
//
//	"処理":["各動作を、同じ中継（runTrainer）へ対応づける","標準入出力で MOD プロトコルを話す"]}
func main() {
	modsdk.Serve("official.train", "0.1.0", map[string]modsdk.Handler{
		"train":                       handler("train"),
		"inference_speed":             handler("inference_speed"),
		"compile_check":               handler("compile_check"),
		"int8_export":                 handler("int8_export"),
		"tokenize":                    handler("tokenize"),
		"bench_table":                 handler("bench_table"),
		"benchmark_suite":             handler("benchmark_suite"),
		"generation_agreement":        handler("generation_agreement"),
		"detokenize":                  handler("detokenize"),
		"tokenizer_roundtrip":         handler("tokenizer_roundtrip"),
		"benchcsv_export":             handler("benchcsv_export"),
		"generate":                    handler("generate"),
		"evaluate":                    handler("evaluate"),
		"export":                      handler("export"),
		"pause":                       handler("pause"),
		"resume":                      handler("resume"),
		"export_gguf":                 handler("export_gguf"),
		"export_manifest":             handler("export_manifest"),
		"runtime_generate":            handler("runtime_generate"),
		"runtime_evaluate":            handler("runtime_evaluate"),
		"runtime_generate_batch":      handler("runtime_generate_batch"),
		"runtime_generate_stream":     handler("runtime_generate_stream"),
		"runtime_determinism":         handler("runtime_determinism"),
		"task_check":                  handler("task_check"),
		"judgment_predict":            handler("judgment_predict"),
		"judgment_train":              handler("judgment_train"),
		"eval_table":                  handler("eval_table"),
		"dataset_check":               handler("dataset_check"),
		"strata_judge":                handler("strata_judge"),
		"strata_evaluate":             handler("strata_evaluate"),
		"pipeline_run":                handler("pipeline_run"),
		"image_label_train":           handler("image_label_train"),
		"image_label_predict":         handler("image_label_predict"),
		"image_label_evaluate":        handler("image_label_evaluate"),
		"image_label_report":          handler("image_label_report"),
		"runtime_image_label_predict": handler("runtime_image_label_predict"),
		"runtime_judgment_predict":    handler("runtime_judgment_predict"),
		"regrowth":                    handler("regrowth"),
		"embed_build":                 handler("embed_build"),
		"embed_search":                handler("embed_search"),
		"composite_run":               handler("composite_run"),
		"seq2seq_train":               handler("seq2seq_train"),
		"seq2seq_generate":            handler("seq2seq_generate"),
		"runtime_caption":             handler("runtime_caption"),
		"judgment_report":             handler("judgment_report"),
		"img2txt_train":               handler("img2txt_train"),
		"img2txt_evaluate":            handler("img2txt_evaluate"),
		"vit_features":                handler("vit_features"),
		"ngram_label_train":           handler("ngram_label_train"),
		"ngram_label_predict":         handler("ngram_label_predict"),
		"ngram_label_evaluate":        handler("ngram_label_evaluate"),
		"img2txt_generate":            handler("img2txt_generate"),
		"model_fetch":                 handler("model_fetch"),
		"agent_run":                   handler("agent_run"),
		"agent_tools":                 handler("agent_tools"),
		"preflight":                   handler("preflight"),
		"image_preflight":             handler("image_preflight"),
		"split_check":                 handler("split_check"),
		"target_json_check":           handler("target_json_check"),
		"contract_check":              handler("contract_check"),
		"openai_compat_generate":      handler("openai_compat_generate"),
		"openai_compat_check":         handler("openai_compat_check"),
		"dataset_map":                 handler("dataset_map"),
		"txt2img_request":             handler("txt2img_request"),
		"txt2img_save":                handler("txt2img_save"),
		"judgment_evaluate":           handler("judgment_evaluate"),
		"judgment_image_predict":      handler("judgment_image_predict"),
		"judgment_image_train":        handler("judgment_image_train"),
		"judgment_image_evaluate":     handler("judgment_image_evaluate"),
		"quantize":                    handler("quantize"),
		"judgment_image_report":       handler("judgment_image_report"),
		"runtime_contract":            handler("runtime_contract"),
		"llama_cpp_check":             handler("llama_cpp_check"),
		"runtime_install":             handler("runtime_install"),
		"ngram_train":                 handler("ngram_train"),
		"rule_build":                  handler("rule_build"),
		"rule_run":                    handler("rule_run"),
		"bm25_build":                  handler("bm25_build"),
		"bm25_search":                 handler("bm25_search"),
		"ranker_train":                handler("ranker_train"),
		"ranker_rank":                 handler("ranker_rank"),
		"ranker_evaluate":             handler("ranker_evaluate"),
		"ngram_generate":              handler("ngram_generate"),
		"ngram_evaluate":              handler("ngram_evaluate"),
		"ngram_report":                handler("ngram_report"),
		"txt2img_train":               handler("txt2img_train"),
		"txt2img_generate":            handler("txt2img_generate"),
		"txt2img_evaluate":            handler("txt2img_evaluate"),
		"linear_train":                handler("linear_train"),
		"linear_predict":              handler("linear_predict"),
		"linear_evaluate":             handler("linear_evaluate"),
		"linear_report":               handler("linear_report"),
		"text_cnn_train":              handler("text_cnn_train"),
		"text_cnn_predict":            handler("text_cnn_predict"),
		"text_cnn_evaluate":           handler("text_cnn_evaluate"),
		"text_cnn_report":             handler("text_cnn_report"),
		"text_cnn_label_train":        handler("text_cnn_label_train"),
		"text_cnn_label_predict":      handler("text_cnn_label_predict"),
		"text_cnn_label_evaluate":     handler("text_cnn_label_evaluate"),
		"hybrid_label_train":          handler("hybrid_label_train"),
		"hybrid_label_predict":        handler("hybrid_label_predict"),
		"hybrid_label_evaluate":       handler("hybrid_label_evaluate"),
		"ssm_label_train":             handler("ssm_label_train"),
		"ssm_label_predict":           handler("ssm_label_predict"),
		"ssm_label_evaluate":          handler("ssm_label_evaluate"),
		"package_build":               handler("package_build"),
		"package_run":                 handler("package_run"),
		"package_describe":            handler("package_describe"),
		"openai_image_generate":       handler("openai_image_generate"),
		"openai_compat_eval":          handler("openai_compat_eval"),
		"strata_image_describe":       handler("strata_image_describe"),
		"preset_list":                 handler("preset_list"),
		"hardware_check":              handler("hardware_check"),
		"time_estimate":               handler("time_estimate"),
		"spill_check":                 handler("spill_check"),
		"spill_offer":                 handler("spill_offer"),
		"spill_choice":                handler("spill_choice"),
		"idle_window_check":           handler("idle_window_check"),
		"profile_defaults":            handler("profile_defaults"),
		"preset_apply":                handler("preset_apply"),
		"import_open_weights":         handler("import_open_weights"),
		"lr_search":                   handler("lr_search"),
		"prune":                       handler("prune"),
		"prune_rounds":                handler("prune_rounds"),
		"recycle_cycle":               handler("recycle_cycle"),
		"diffusion_train":             handler("diffusion_train"),
		"diffusion_generate":          handler("diffusion_generate"),
		"postprocess":                 handler("postprocess"),
		"rules_build":                 handler("rules_build"),
		"rules_evaluate":              handler("rules_evaluate"),
		"agent_config_run":            handler("agent_config_run"),
		"distill":                     handler("distill"),
		"crf_train":                   handler("crf_train"),
		"crf_predict":                 handler("crf_predict"),
		"crf_evaluate":                handler("crf_evaluate"),
		"crf_report":                  handler("crf_report"),
		"ssm_train":                   handler("ssm_train"),
		"ssm_generate":                handler("ssm_generate"),
		"ssm_evaluate":                handler("ssm_evaluate"),
		"ssm_report":                  handler("ssm_report"),
		"hybrid_train":                handler("hybrid_train"),
		"hybrid_predict":              handler("hybrid_predict"),
		"hybrid_evaluate":             handler("hybrid_evaluate"),
		"hybrid_report":               handler("hybrid_report"),
	})
}

// {"責務":{"handler":"動作名に対応する、MOD の処理を作る"},
//
//	"引数":{"op":"動作名（train・generate・evaluate・export）"},"戻り値":{"h":"MOD の処理"}}
func handler(op string) modsdk.Handler {
	return func(ctx context.Context, input json.RawMessage) (json.RawMessage, error) {
		return runTrainer(ctx, op, input)
	}
}

// {"責務":{"pythonCommand":"Python の実行ファイル名を決める（環境変数 OLL_PYTHON が優先）"},"戻り値":{"name":"実行ファイル名"}}
func pythonCommand() string {
	if p := os.Getenv("OLL_PYTHON"); p != "" {
		return p
	}
	return "python3"
}

// trainerBootstrap は一時ファイルの trainer.py を読んで実行する、短い起動文。引数の先頭の要素がスクリプトのパス。
const trainerBootstrap = `import sys; exec(compile(open(sys.argv[1], encoding="utf-8").read(), sys.argv[1], "exec"))`

// {"責務":{"writeTrainerScript":"埋め込みの trainer.py を一時ファイルに書き、そのパスと後始末の関数を返す"},
//
//	"処理":["os.CreateTemp で一時ファイルを作る","trainerSource を書いて閉じる","パスと、ファイルを消す関数を返す"],
//	"戻り値":{"path":"一時ファイルのパス","cleanup":"一時ファイルを消す関数","err":"作成や書き込みの失敗"},
//	"副作用":{"ファイル":"一時ファイルを作る（cleanup で消す）"}}
func writeTrainerScript() (string, func(), error) {
	f, err := os.CreateTemp("", "oll-trainer-*.py")
	if err != nil {
		return "", nil, err
	}
	path := f.Name()
	remove := func() { _ = os.Remove(path) }
	if _, err := f.WriteString(trainerSource); err != nil {
		_ = f.Close()
		remove()
		return "", nil, err
	}
	if err := f.Close(); err != nil {
		remove()
		return "", nil, err
	}
	return path, remove, nil
}

// {"責務":{"runTrainer":"学習の本体を Python で動かし、進捗を Core へ送って結果を返す"},
//
//	"処理":["入力の JSON に op を足して、Python の引数にする","標準出力の EVENT 行は進捗として送り、RESULT 行を結果にする",
//	  "終了の誤りは、入力の誤り（ValueError）と、それ以外の失敗に分けて返す"],
//	"引数":{"ctx":"期限と取消し","op":"動作名","input":"入力の JSON（オブジェクト）"},
//	"戻り値":{"output":"Python の結果（JSON）"},
//	"エラー":{"*modsdk.CodedError":"入力の誤り（INVALID_INPUT）・Python が無い（PYTHON_UNAVAILABLE）・学習の失敗（TRAIN_FAILED）"}}
func runTrainer(ctx context.Context, op string, input json.RawMessage) (json.RawMessage, error) {
	var req map[string]any
	if err := json.Unmarshal(input, &req); err != nil || req == nil {
		return nil, &modsdk.CodedError{Code: "INVALID_INPUT", Message: "入力は JSON のオブジェクトで渡してください"}
	}
	req["op"] = op
	payload, err := json.Marshal(req)
	if err != nil {
		return nil, &modsdk.CodedError{Code: "INVALID_INPUT", Message: "入力を JSON にできません"}
	}
	// trainer.py は引数に載せると 1 引数の上限（128KiB）を超えうるため、一時ファイルにしてパスだけを渡す
	scriptPath, cleanup, err := writeTrainerScript()
	if err != nil {
		return nil, &modsdk.CodedError{Code: "TRAIN_FAILED", Message: "学習の本体を一時ファイルに書けません: " + err.Error()}
	}
	defer cleanup()
	// 入力は標準入力で渡す（長い prompt を含みうるため、引数の長さの上限にかからないようにする）
	cmd := exec.CommandContext(ctx, pythonCommand(), "-c", trainerBootstrap, scriptPath)
	cmd.Stdin = bytes.NewReader(payload)
	stderr := &tailBuffer{max: tailMax}
	cmd.Stderr = stderr
	stdout, err := cmd.StdoutPipe()
	if err != nil {
		return nil, err
	}
	if err := cmd.Start(); err != nil {
		return nil, &modsdk.CodedError{Code: "PYTHON_UNAVAILABLE",
			Message: "Python を起動できません（tools/setup_train_env.sh で PyTorch を入れてください）: " + err.Error()}
	}
	result := relayLines(ctx, stdout)
	waitErr := cmd.Wait()
	if ctx.Err() != nil {
		return nil, ctx.Err()
	}
	if waitErr != nil {
		msg := lastLine(stderr.String())
		// 入力の誤りは利用者が直せる。PyTorch が無いのは、セットアップの案内を返す
		if strings.HasPrefix(msg, "InputError:") {
			return nil, &modsdk.CodedError{Code: "INVALID_INPUT", Message: strings.TrimSpace(strings.TrimPrefix(msg, "InputError:"))}
		}
		if strings.Contains(stderr.String(), "No module named 'torch'") {
			return nil, &modsdk.CodedError{Code: "PYTHON_UNAVAILABLE",
				Message: "PyTorch が入っていません（tools/setup_train_env.sh で入れてください）"}
		}
		if msg == "" {
			msg = waitErr.Error()
		}
		return nil, &modsdk.CodedError{Code: "TRAIN_FAILED", Message: msg}
	}
	if result == "" {
		return nil, &modsdk.CodedError{Code: "TRAIN_FAILED", Message: "学習の結果が出ませんでした"}
	}
	return json.RawMessage(result), nil
}

// 標準エラーのうち、残しておく末尾の大きさ（誤りの理由を読むため）
const tailMax = 8 * 1024

// {"責務":{"tailBuffer":"書かれた内容のうち末尾だけを保つ（標準エラーが大きくなりすぎないように）"},
//
//	"フィールド":{"buf":"保った末尾","max":"保つ大きさ（バイト）"}}
type tailBuffer struct {
	buf []byte
	max int
}

// {"責務":{"tailBuffer.Write":"書き込みを受け、末尾 max バイトだけを残す"},"引数":{"p":"書く内容"},"戻り値":{"n":"受け取った長さ","err":"常に nil"}}
func (t *tailBuffer) Write(p []byte) (int, error) {
	t.buf = append(t.buf, p...)
	if len(t.buf) > t.max {
		t.buf = t.buf[len(t.buf)-t.max:]
	}
	return len(p), nil
}

// {"責務":{"tailBuffer.String":"保っている末尾を文字列で返す"},"戻り値":{"text":"末尾の文字列"}}
func (t *tailBuffer) String() string {
	return string(t.buf)
}

// {"責務":{"relayLines":"Python の標準出力を読み、EVENT 行は進捗として送り、RESULT 行を返す"},
//
//	"処理":["EVENT: の行は name と data に分けて Core へ送る（送れなくても続ける）","RESULT: の行を結果として覚える",
//	  "読み切れなかった残りは捨てる（Python が標準出力で詰まらないようにする）"],
//	"引数":{"ctx":"期限と取消し","r":"Python の標準出力"},"戻り値":{"result":"RESULT 行の JSON（無ければ空）"}}
func relayLines(ctx context.Context, r io.Reader) string {
	var result string
	sc := bufio.NewScanner(r)
	sc.Buffer(make([]byte, 64*1024), 16*1024*1024)
	defer func() { _, _ = io.Copy(io.Discard, r) }()
	for sc.Scan() {
		line := sc.Text()
		switch {
		case strings.HasPrefix(line, "EVENT: "):
			var ev struct {
				Name string          `json:"name"`
				Data json.RawMessage `json:"data"`
			}
			if err := json.Unmarshal([]byte(strings.TrimPrefix(line, "EVENT: ")), &ev); err == nil && ev.Name != "" {
				_ = modsdk.Emit(ctx, ev.Name, ev.Data)
			}
		case strings.HasPrefix(line, "RESULT: "):
			result = strings.TrimPrefix(line, "RESULT: ")
		}
	}
	return result
}

// {"責務":{"lastLine":"標準エラーの最後の行（誤りの理由）を取り出す"},
//
//	"引数":{"s":"標準エラーの全文"},"戻り値":{"line":"空でない最後の行（無ければ空）"}}
func lastLine(s string) string {
	lines := strings.Split(strings.TrimSpace(s), "\n")
	return strings.TrimSpace(lines[len(lines)-1])
}
