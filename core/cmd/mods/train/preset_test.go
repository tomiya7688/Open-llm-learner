package main

import (
	"context"
	"encoding/json"
	"strings"
	"testing"
)

// {"責務":{"TestPresetListOverGo":"Go の入口から preset_list を呼ぶと、プリセットと学習規則の一覧が返ることを確かめる"},
//
//	"処理":["空の要求で preset_list を呼ぶ","presets と rules が空でないことを確かめる","各項目に id があることを確かめる"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"なし",
//	"エラー":"一覧が空、または id の無い項目があれば失敗させる"}
func TestPresetListOverGo(t *testing.T) {
	res, err := runTrainer(context.Background(), "preset_list", json.RawMessage(`{}`))
	if err != nil {
		t.Fatalf("preset_list: %v", err)
	}
	var got struct {
		Presets []map[string]any `json:"presets"`
		Rules   []map[string]any `json:"rules"`
	}
	if err := json.Unmarshal(res, &got); err != nil {
		t.Fatalf("応答の読込み: %v", err)
	}
	if len(got.Presets) == 0 || len(got.Rules) == 0 {
		t.Fatalf("一覧が空です: %s", res)
	}
	for _, item := range append(got.Presets, got.Rules...) {
		if id, ok := item["id"].(string); !ok || id == "" {
			t.Fatalf("id の無い項目があります: %v", item)
		}
	}
}

// {"責務":{"TestPresetApplyOverGo":"Go の入口から preset_apply を呼ぶと、プリセットと規則が組み合わさった recipe が返り、未知の名前は拒否されることを確かめる"},
//
//	"処理":["既定の規則で既知のプリセットを適用する","recipe の id が「プリセット+規則」になることを確かめる","未知のプリセット名では InputError 相当のエラーになることを確かめる"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"なし",
//	"エラー":"id の形が違う、または未知の名前が成功したら失敗させる"}
func TestPresetApplyOverGo(t *testing.T) {
	list, err := runTrainer(context.Background(), "preset_list", json.RawMessage(`{}`))
	if err != nil {
		t.Fatalf("preset_list: %v", err)
	}
	var cat struct {
		Presets []struct {
			ID string `json:"id"`
		} `json:"presets"`
	}
	if err := json.Unmarshal(list, &cat); err != nil || len(cat.Presets) == 0 {
		t.Fatalf("プリセット一覧が読めません: %v", err)
	}
	preset := cat.Presets[0].ID
	req, _ := json.Marshal(map[string]any{"preset": preset})
	res, err := runTrainer(context.Background(), "preset_apply", req)
	if err != nil {
		t.Fatalf("preset_apply(%s): %v", preset, err)
	}
	var out struct {
		Recipe struct {
			ID string `json:"id"`
		} `json:"recipe"`
	}
	if err := json.Unmarshal(res, &out); err != nil {
		t.Fatalf("応答の読込み: %v", err)
	}
	if !strings.HasPrefix(out.Recipe.ID, preset+"+") {
		t.Fatalf("recipe の id が「プリセット+規則」ではありません: %q", out.Recipe.ID)
	}
	bad, _ := json.Marshal(map[string]any{"preset": "no-such-preset"})
	if _, err := runTrainer(context.Background(), "preset_apply", bad); err == nil {
		t.Fatal("未知のプリセット名が成功しました")
	}
}
