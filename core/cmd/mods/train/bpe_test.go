package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// {"責務":{"readTokenizer":"成果物の tokenizer.json を読み、統合の規則の数を返す試験の補助"},
//
//	"処理":["tokenizer.json を読み、merges の長さを返す"],
//	"引数":{"t":"試験","dir":"成果物のフォルダ"},"戻り値":{"n":"統合の規則の数"}}
func readTokenizer(t *testing.T, dir string) (string, int) {
	t.Helper()
	raw, err := os.ReadFile(filepath.Join(dir, "tokenizer.json"))
	if err != nil {
		t.Fatalf("tokenizer.json が無い: %v", err)
	}
	var tok struct {
		Type   string  `json:"type"`
		Merges [][]int `json:"merges"`
	}
	if err := json.Unmarshal(raw, &tok); err != nil {
		t.Fatal(err)
	}
	return tok.Type, len(tok.Merges)
}

// {"責務":{"readConfigMap":"成果物の config.json を、項目の辞書として読む試験の補助"},
//
//	"処理":["config.json を読み、JSON の辞書にする"],
//	"引数":{"t":"試験","dir":"成果物のフォルダ"},"戻り値":{"cfg":"設定の辞書"}}
func readConfigMap(t *testing.T, dir string) map[string]any {
	t.Helper()
	raw, err := os.ReadFile(filepath.Join(dir, "config.json"))
	if err != nil {
		t.Fatal(err)
	}
	var cfg map[string]any
	if err := json.Unmarshal(raw, &cfg); err != nil {
		t.Fatal(err)
	}
	return cfg
}

// {"責務":{"trainBPE":"統合の数を指定して小さな BPE の成果物を作る試験の補助"},
//
//	"処理":["設定に vocab_merges を入れて学習し、成果物のフォルダを返す"],
//	"引数":{"t":"試験","data":"学習データのパス","merges":"統合の数"},"戻り値":{"dir":"成果物のフォルダ"}}
func trainBPE(t *testing.T, data string, merges int) string {
	t.Helper()
	dir := filepath.Join(t.TempDir(), "model")
	in, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 10, "device": "cpu", "vocab_merges": merges})
	if _, err := runTrainer(context.Background(), "train", in); err != nil {
		t.Fatalf("学習に失敗（統合 %d）: %v", merges, err)
	}
	return dir
}

// {"責務":{"TestBPEZeroMergesIsByteVocab":"統合の数が 0 の成果物は、バイト語彙（256）として書かれることを確かめる"}}
func TestBPEZeroMergesIsByteVocab(t *testing.T) {
	requireTorch(t)
	dir := trainBPE(t, writeCorpus(t), 0)
	kind, n := readTokenizer(t, dir)
	if kind != "byte" || n != 0 {
		t.Fatalf("バイト語彙のはず: type=%s merges=%d", kind, n)
	}
	cfg := readConfigMap(t, dir)
	if cfg["vocab_size"] != float64(256) || cfg["tokenizer"] != "byte" {
		t.Fatalf("語彙の大きさが 256 でない: %v %v", cfg["vocab_size"], cfg["tokenizer"])
	}
}

// {"責務":{"TestBPEMergesAddVocab":"統合の数だけ語彙が増え、規則が tokenizer.json に保存されることを確かめる"}}
func TestBPEMergesAddVocab(t *testing.T) {
	requireTorch(t)
	dir := trainBPE(t, writeCorpus(t), 8)
	kind, n := readTokenizer(t, dir)
	if kind != "bpe" || n != 8 {
		t.Fatalf("BPE の規則が 8 個のはず: type=%s merges=%d", kind, n)
	}
	cfg := readConfigMap(t, dir)
	if cfg["vocab_size"] != float64(264) || cfg["tokenizer"] != "bpe" {
		t.Fatalf("語彙の大きさが 264 でない: %v %v", cfg["vocab_size"], cfg["tokenizer"])
	}
}

// {"責務":{"TestBPEGenerateKeepsPrompt":"BPE の成果物でも、生成した文の先頭が入力の文と一致する（符号化と復号が往復する）ことを確かめる"}}
func TestBPEGenerateKeepsPrompt(t *testing.T) {
	requireTorch(t)
	dir := trainBPE(t, writeCorpus(t), 8)
	gen, _ := json.Marshal(map[string]any{"model_dir": dir, "prompt": "the quick 猫",
		"max_new_tokens": 8, "temperature": 0, "device": "cpu"})
	raw, err := runTrainer(context.Background(), "generate", gen)
	if err != nil {
		t.Fatalf("生成に失敗: %v", err)
	}
	var res struct {
		Text string `json:"text"`
	}
	if err := json.Unmarshal(raw, &res); err != nil {
		t.Fatal(err)
	}
	if !strings.HasPrefix(res.Text, "the quick 猫") {
		t.Fatalf("入力の文から始まらない: %q", res.Text)
	}
}

// {"責務":{"TestBPEZeroNewTokensIsInvalid":"BPE の成果物でも、生成する新しい語数が 0 の要求は INVALID_INPUT になることを確かめる（語数は 1 以上）"}}
func TestBPEZeroNewTokensIsInvalid(t *testing.T) {
	requireTorch(t)
	dir := trainBPE(t, writeCorpus(t), 8)
	gen, _ := json.Marshal(map[string]any{"model_dir": dir, "prompt": "the quick 猫",
		"max_new_tokens": 0, "temperature": 0, "device": "cpu"})
	_, err := runTrainer(context.Background(), "generate", gen)
	if err == nil || !strings.Contains(err.Error(), "INVALID_INPUT") {
		t.Fatalf("max_new_tokens が 0 でも INVALID_INPUT にならない: %v", err)
	}
}

// {"責務":{"TestBPEEvaluateCountsTokens":"BPE の評価は、統合後の単位（tokens）でも数え、バイト数より少なくなることを確かめる"}}
func TestBPEEvaluateCountsTokens(t *testing.T) {
	requireTorch(t)
	// 同じ対だけの列は統合が早く尽きるので、変化のある文章で統合の数を確保する
	data := writeCorpus(t)
	dir := trainBPE(t, data, 16)
	in, _ := json.Marshal(map[string]any{"model_dir": dir, "dataset": data, "device": "cpu"})
	raw, err := runTrainer(context.Background(), "evaluate", in)
	if err != nil {
		t.Fatalf("評価に失敗: %v", err)
	}
	var res struct {
		Bytes  int `json:"bytes"`
		Tokens int `json:"tokens"`
	}
	if err := json.Unmarshal(raw, &res); err != nil {
		t.Fatal(err)
	}
	if res.Tokens <= 0 || res.Tokens >= res.Bytes {
		t.Fatalf("統合の後の数がバイト数より少ないはず: bytes=%d tokens=%d", res.Bytes, res.Tokens)
	}
}

// {"責務":{"TestBPEResumeRejectsOtherMerges":"統合の数が違うチェックポイントからの再開は、INVALID_INPUT で止まることを確かめる"}}
func TestBPEResumeRejectsOtherMerges(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	dir := filepath.Join(t.TempDir(), "model")
	first, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 20, "checkpoint_every": 10, "device": "cpu",
		"vocab_merges": 4})
	if _, err := runTrainer(context.Background(), "train", first); err != nil {
		t.Fatalf("学習に失敗: %v", err)
	}
	other, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 16, "batch_size": 4, "steps": 40, "resume": true, "device": "cpu",
		"vocab_merges": 8})
	_, err := runTrainer(context.Background(), "train", other)
	requireCode(t, err, "INVALID_INPUT")
}

// {"責務":{"TestBPEImpossibleMergesIsInvalid":"データから作れない数の統合は、成果物を残さず INVALID_INPUT で返ることを確かめる"}}
func TestBPEImpossibleMergesIsInvalid(t *testing.T) {
	requireTorch(t)
	data := writeFileBytes(t, []byte("abcdefghijklmnopqrstuvwxyz0123456789 short text with no repeated pairs ok"))
	dir := filepath.Join(t.TempDir(), "model")
	in, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": dir, "d_model": 16, "n_head": 2,
		"n_layer": 1, "context": 4, "batch_size": 2, "steps": 2, "device": "cpu", "vocab_merges": 2000})
	_, err := runTrainer(context.Background(), "train", in)
	requireCode(t, err, "INVALID_INPUT")
}

// {"責務":{"TestBPEMissingTokenizerIsInvalid":"統合の規則を持つ成果物から tokenizer.json が消えていたら、生成が INVALID_INPUT で止まることを確かめる"}}
func TestBPEMissingTokenizerIsInvalid(t *testing.T) {
	requireTorch(t)
	dir := trainBPE(t, writeCorpus(t), 8)
	if err := os.Remove(filepath.Join(dir, "tokenizer.json")); err != nil {
		t.Fatal(err)
	}
	gen, _ := json.Marshal(map[string]any{"model_dir": dir, "prompt": "the", "max_new_tokens": 2,
		"temperature": 0, "device": "cpu"})
	_, err := runTrainer(context.Background(), "generate", gen)
	requireCode(t, err, "INVALID_INPUT")
}

// {"責務":{"TestBPETokenizerCountMustMatch":"tokenizer.json の統合の数が config.json と違う成果物は、評価が INVALID_INPUT で止まることを確かめる"}}
func TestBPETokenizerCountMustMatch(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	dir := trainBPE(t, data, 8)
	// 統合の規則を一つ減らし、config.json（8）と食い違わせる
	tokPath := filepath.Join(dir, "tokenizer.json")
	raw, err := os.ReadFile(tokPath)
	if err != nil {
		t.Fatal(err)
	}
	var tok map[string]any
	if err := json.Unmarshal(raw, &tok); err != nil {
		t.Fatal(err)
	}
	merges := tok["merges"].([]any)
	tok["merges"] = merges[:len(merges)-1]
	edited, _ := json.Marshal(tok)
	if err := os.WriteFile(tokPath, edited, 0o644); err != nil {
		t.Fatal(err)
	}
	in, _ := json.Marshal(map[string]any{"model_dir": dir, "dataset": data, "device": "cpu"})
	_, err = runTrainer(context.Background(), "evaluate", in)
	requireCode(t, err, "INVALID_INPUT")
}

// {"責務":{"TestBPEBrokenTokenizerFormatIsInvalid":"tokenizer.json の形式（種類・規則の形）が壊れていたら、評価が INVALID_INPUT で止まることを確かめる"}}
func TestBPEBrokenTokenizerFormatIsInvalid(t *testing.T) {
	requireTorch(t)
	data := writeCorpus(t)
	dir := trainBPE(t, data, 4)
	tokPath := filepath.Join(dir, "tokenizer.json")
	raw, err := os.ReadFile(tokPath)
	if err != nil {
		t.Fatal(err)
	}
	var tok map[string]any
	if err := json.Unmarshal(raw, &tok); err != nil {
		t.Fatal(err)
	}
	// 一つ目の規則に、まだ作られていない番号（語彙の外）を入れる
	tok["merges"].([]any)[0] = []any{300, 97}
	edited, _ := json.Marshal(tok)
	if err := os.WriteFile(tokPath, edited, 0o644); err != nil {
		t.Fatal(err)
	}
	in, _ := json.Marshal(map[string]any{"model_dir": dir, "dataset": data, "device": "cpu"})
	_, err = runTrainer(context.Background(), "evaluate", in)
	requireCode(t, err, "INVALID_INPUT")
}

// {"責務":{"TestBPELongPromptIsAccepted":"統合の規則を持つ成果物で、文脈より長い prompt を与えても生成が続き、先頭が入力どおりになることを確かめる"}}
func TestBPELongPromptIsAccepted(t *testing.T) {
	requireTorch(t)
	dir := trainBPE(t, writeCorpus(t), 8)
	prompt := strings.Repeat("the quick brown fox ", 12) // 文脈（16）より長い、統合後も長い列
	gen, _ := json.Marshal(map[string]any{"model_dir": dir, "prompt": prompt,
		"max_new_tokens": 6, "temperature": 0, "device": "cpu"})
	raw, err := runTrainer(context.Background(), "generate", gen)
	if err != nil {
		t.Fatalf("長い prompt が拒否された: %v", err)
	}
	var res struct {
		Text         string `json:"text"`
		Continuation string `json:"continuation"`
	}
	if err := json.Unmarshal(raw, &res); err != nil {
		t.Fatal(err)
	}
	if !strings.HasPrefix(res.Text, prompt) || res.Continuation == "" {
		t.Fatalf("入力の続きが生成されていない: %q", res.Continuation)
	}
}
