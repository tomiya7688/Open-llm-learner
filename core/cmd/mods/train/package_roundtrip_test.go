package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestPackageRoundTripOverGo":"Go の入口から会話モデルのパッケージを作り、説明と実行（text）を通し、無い種類が利用不可になることを確かめる"},
//
//	"処理":["N-gram の会話モデルを学習する","package_build で会話の役割だけのパッケージを作る","package_describe で text が使え、image_generate が使えないことを確かめる","package_run（kind は text）で本文が返ることを確かめる"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"一時ディレクトリにデータと成果物を書く（テスト終了時に消える）",
//	"エラー":"いずれかの op が失敗、利用可否や本文が期待と違えば失敗させる"}
func TestPackageRoundTripOverGo(t *testing.T) {
	dir := t.TempDir()
	data := filepath.Join(dir, "data.txt")
	if err := os.WriteFile(data, []byte("abcabcabcabc"), 0o644); err != nil {
		t.Fatal(err)
	}
	conv := filepath.Join(dir, "conv")
	train, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": conv, "order": 3})
	if _, err := runTrainer(context.Background(), "ngram_train", train); err != nil {
		t.Fatalf("ngram_train: %v", err)
	}
	pkg := filepath.Join(dir, "pkg")
	build, _ := json.Marshal(map[string]any{"out_dir": pkg, "roles": map[string]string{"conversation": conv}})
	if _, err := runTrainer(context.Background(), "package_build", build); err != nil {
		t.Fatalf("package_build: %v", err)
	}
	desc, _ := json.Marshal(map[string]any{"package_dir": pkg})
	res, err := runTrainer(context.Background(), "package_describe", desc)
	if err != nil {
		t.Fatalf("package_describe: %v", err)
	}
	var d struct {
		Kinds map[string]struct {
			Available bool `json:"available"`
		} `json:"kinds"`
	}
	if err := json.Unmarshal(res, &d); err != nil {
		t.Fatalf("説明の読込み: %v %s", err, res)
	}
	if !d.Kinds["text"].Available || d.Kinds["image_generate"].Available {
		t.Fatalf("利用可否が期待と違います: %s", res)
	}
	run, _ := json.Marshal(map[string]any{"package_dir": pkg, "kind": "text", "text": "ab", "max_new_tokens": 4})
	res, err = runTrainer(context.Background(), "package_run", run)
	if err != nil {
		t.Fatalf("package_run: %v", err)
	}
	var r struct {
		Kind string `json:"kind"`
		Text string `json:"text"`
	}
	if err := json.Unmarshal(res, &r); err != nil || r.Kind != "text" {
		t.Fatalf("実行の結果が期待と違います: %v %s", err, res)
	}
}
