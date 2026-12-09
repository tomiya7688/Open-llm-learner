package main

import (
	"context"
	"encoding/base64"
	"encoding/json"
	"io"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"sync/atomic"
	"testing"
)

// {"責務":{"TestStrataDescribeOverGo":"Go の入口から strata_image_describe を呼び、画像が data URL で送られ、偽の Strata の本文が返ることを確かめる"},
//
//	"処理":["ループバックに偽の Strata を立て、受け取った本文に data URL の画像が含まれるか調べる","PNG の署名を持つ画像と文を strata_image_describe に渡す","返った本文が偽の応答と一致することを確かめる"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"ループバックの一時サーバーを立てる（テスト終了時に閉じる）",
//	"エラー":"data URL が無い、または本文が一致しなければ失敗させる"}
func TestStrataDescribeOverGo(t *testing.T) {
	const reply = "赤い丸が描かれています"
	var sawDataURL atomic.Bool
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		raw, _ := io.ReadAll(r.Body)
		if strings.Contains(string(raw), "data:image/png;base64,") {
			sawDataURL.Store(true)
		}
		_ = json.NewEncoder(w).Encode(map[string]any{
			"choices": []map[string]any{{"message": map[string]any{"content": reply}}},
		})
	}))
	defer srv.Close()
	png := base64.StdEncoding.EncodeToString([]byte("\x89PNG\r\n\x1a\n\x00\x00\x00\x00"))
	req, _ := json.Marshal(map[string]any{
		"base_url": srv.URL, "prompt": "この画像を説明してください", "images": []string{png},
	})
	res, err := runTrainer(context.Background(), "strata_image_describe", req)
	if err != nil {
		t.Fatalf("strata_image_describe: %v", err)
	}
	var out struct {
		Text string `json:"text"`
	}
	if err := json.Unmarshal(res, &out); err != nil || out.Text != reply {
		t.Fatalf("本文が一致しません: %v %s", err, res)
	}
	if !sawDataURL.Load() {
		t.Fatal("画像が data URL で送られていません")
	}
}

// {"責務":{"TestImg2txtRoundTripOverGo":"Go の入口から img2txt の学習・生成・評価を通し、成果物が読めて文字列が返ることを確かめる"},
//
//	"処理":["小さな濃淡画像と文の組を作る","img2txt_train で数ステップだけ学習する","img2txt_generate で同じ画像から文字列を得る","img2txt_evaluate が成功することを確かめる"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"一時ディレクトリにデータと成果物を書く（テスト終了時に消える）",
//	"エラー":"いずれかの op が失敗、または生成結果が文字列でなければ失敗させる"}
func TestImg2txtRoundTripOverGo(t *testing.T) {
	dir := t.TempDir()
	pixels := make([][]int, 8)
	for y := range pixels {
		pixels[y] = make([]int, 8)
		for x := range pixels[y] {
			pixels[y][x] = (x*32 + y*16) % 256
		}
	}
	rows, _ := json.Marshal([]map[string]any{{"pixels": pixels, "text": "ab"}, {"pixels": pixels, "text": "cd"}})
	data := filepath.Join(dir, "rows.json")
	if err := os.WriteFile(data, rows, 0o644); err != nil {
		t.Fatal(err)
	}
	out := filepath.Join(dir, "img2txt")
	train, _ := json.Marshal(map[string]any{"dataset": data, "out_dir": out, "d_model": 8, "steps": 20, "lr": 0.01})
	if _, err := runTrainer(context.Background(), "img2txt_train", train); err != nil {
		t.Fatalf("img2txt_train: %v", err)
	}
	gen, _ := json.Marshal(map[string]any{"model_dir": out, "pixels": pixels, "max_new_tokens": 4})
	res, err := runTrainer(context.Background(), "img2txt_generate", gen)
	if err != nil {
		t.Fatalf("img2txt_generate: %v", err)
	}
	var g struct {
		Text string `json:"text"`
	}
	if err := json.Unmarshal(res, &g); err != nil {
		t.Fatalf("生成の読込み: %v %s", err, res)
	}
	ev, _ := json.Marshal(map[string]any{"model_dir": out, "dataset": data})
	if _, err := runTrainer(context.Background(), "img2txt_evaluate", ev); err != nil {
		t.Fatalf("img2txt_evaluate: %v", err)
	}
}

// {"責務":{"TestImg2txtMissingModelIsRefusedOverGo":"Go の入口から、成果物の無い画像生成を呼ぶと失敗で止まり、空の本文を返さないことを確かめる（U245）"}}
//
//	"処理":["存在しないモデルのフォルダを指定して img2txt_generate を呼ぶ","エラーで止まり、出力が無いことを確かめる"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"一時フォルダを作る（テスト終了時に消える）",
//	"エラー":"エラーが返らない、または本文が出た場合は失敗させる"
func TestImg2txtMissingModelIsRefusedOverGo(t *testing.T) {
	dir := t.TempDir()
	missing := filepath.Join(dir, "no-such-model")
	png := base64.StdEncoding.EncodeToString([]byte("\x89PNG\r\n\x1a\n\x00\x00\x00\x00"))
	req, _ := json.Marshal(map[string]any{"model_dir": missing, "images": []string{png}})
	res, err := runTrainer(context.Background(), "img2txt_generate", req)
	if err == nil {
		t.Fatalf("成果物が無いのに成功しました: %s", res)
	}
	if strings.TrimSpace(string(res)) != "" && strings.Contains(string(res), `"text"`) {
		t.Fatalf("失敗時に本文を返しています: %s", res)
	}
}
