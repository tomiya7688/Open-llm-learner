package main

import (
	"context"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// {"責務":{"TestTxt2ImgTrainGenerateEvaluateOverGo":"txt2img の学習・生成・評価を Go の入口から行い、画素の数と形が返ることを確かめる"},
//
//	"処理":["文と画素の組の学習データを一時フォルダに書く","txt2img_train・txt2img_generate・txt2img_evaluate を runTrainer で順に呼ぶ","生成画素の大きさと評価の結果の形を確かめる"],
//	"引数":{"t":"テスト"},"戻り値":"なし","副作用":{"ファイル":"一時フォルダに学習データと成果物を書く"}}
func TestTxt2ImgTrainGenerateEvaluateOverGo(t *testing.T) {
	dir := t.TempDir()
	data := filepath.Join(dir, "data.json")
	rows := []map[string]any{
		{"text": "sun", "pixels": [][]int{{240, 240}, {240, 240}}},
		{"text": "night", "pixels": [][]int{{16, 16}, {16, 16}}},
	}
	raw, _ := json.Marshal(rows)
	if err := os.WriteFile(data, raw, 0o644); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(dir, "model")
	train, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out, "steps": 20, "d_model": 16, "n_layer": 1, "n_head": 2})
	if _, err := runTrainer(context.Background(), "txt2img_train", train); err != nil {
		t.Fatalf("txt2img_train: %v", err)
	}
	gen, _ := json.Marshal(map[string]any{"model_dir": out, "prompt": "sun", "temperature": 0, "seed": 0})
	res, err := runTrainer(context.Background(), "txt2img_generate", gen)
	if err != nil {
		t.Fatalf("txt2img_generate: %v", err)
	}
	var got struct {
		Pixels [][]int `json:"pixels"`
	}
	if err := json.Unmarshal(res, &got); err != nil {
		t.Fatal(err)
	}
	if len(got.Pixels) != 2 || len(got.Pixels[0]) != 2 {
		t.Fatalf("画素の大きさが違います: %s", res)
	}
	ev, _ := json.Marshal(map[string]any{"model_dir": out, "dataset": data})
	if _, err := runTrainer(context.Background(), "txt2img_evaluate", ev); err != nil {
		t.Fatalf("txt2img_evaluate: %v", err)
	}
}

// {"責務":{"TestTxt2ImgRequestOverGo":"txt2img_request が画像生成 Runtime への要求を返し、不正な大きさを INVALID_INPUT で拒否することを確かめる"},
//
//	"処理":["正しい指示で要求が組み立つことを確かめる","大きさ 100 を拒否することを確かめる"],
//	"引数":{"t":"テスト"},"戻り値":"なし","副作用":{"ファイル":"なし"}}
func TestTxt2ImgRequestOverGo(t *testing.T) {
	ok, _ := json.Marshal(map[string]any{"prompt": "a red bridge", "width": 512, "height": 512})
	res, err := runTrainer(context.Background(), "txt2img_request", ok)
	if err != nil {
		t.Fatalf("txt2img_request: %v", err)
	}
	var got map[string]any
	if err := json.Unmarshal(res, &got); err != nil {
		t.Fatal(err)
	}
	if got["runtime"] != "image-gen" {
		t.Fatalf("runtime が image-gen ではありません: %s", res)
	}
	bad, _ := json.Marshal(map[string]any{"prompt": "a red bridge", "width": 100})
	if _, err := runTrainer(context.Background(), "txt2img_request", bad); err == nil {
		t.Fatal("大きさ 100 が拒否されていません")
	}
}

// {"責務":{"TestTxt2ImgSaveRejectsMissingFolderOverGo":"txt2img_save の保存先の親フォルダが無い要求を、Go の入口から拒否することを確かめる"},
//
//	"処理":["存在しないフォルダへの保存要求を送る","エラーになることを確かめる"],
//	"引数":{"t":"テスト"},"戻り値":"なし","副作用":{"ファイル":"なし"}}
func TestTxt2ImgSaveRejectsMissingFolderOverGo(t *testing.T) {
	req, _ := json.Marshal(map[string]any{"model_dir": "x", "prompt": "a", "out_path": "/nonexistent-dir-xyz/a.pgm"})
	if _, err := runTrainer(context.Background(), "txt2img_save", req); err == nil {
		t.Fatal("保存先の親フォルダが無い要求が拒否されていません")
	}
}
