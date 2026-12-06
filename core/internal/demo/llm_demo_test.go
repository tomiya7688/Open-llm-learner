package demo

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"net/http"
	"net/http/httptest"
	"os"
	"testing"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/flow"
	"github.com/tomiya7688/open-llm-learner/core/internal/host"
	"github.com/tomiya7688/open-llm-learner/core/internal/mod"
	"github.com/tomiya7688/open-llm-learner/core/internal/permission"
	"github.com/tomiya7688/open-llm-learner/core/internal/protocol"
)

// {"責務":{"fakeChatServer":"OpenAI互換の応答を返す模擬サーバーを作る（本文と終了理由を指定できる）"},
//
//	"引数":{"t":"試験の枠","content":"返す本文","finish":"返す終了理由"},"戻り値":{"srv":"模擬サーバー"}}
func fakeChatServer(t *testing.T, content, finish string) *httptest.Server {
	t.Helper()
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path != "/v1/chat/completions" || r.Method != http.MethodPost {
			http.NotFound(w, r)
			return
		}
		w.Header().Set("Content-Type", "application/json")
		fmt.Fprintf(w, `{"choices":[{"message":{"role":"assistant","content":%q},"finish_reason":%q}]}`, content, finish)
	}))
	t.Cleanup(srv.Close)
	return srv
}

// {"責務":{"llmFlow":"模擬サーバーへ会話を送り、本文を返すFlowを作る"},
//
//	"引数":{"endpoint":"模擬サーバーのURL","maxTokens":"生成の上限"},"戻り値":{"f":"検査済みのFlow"}}
func llmFlow(t *testing.T, endpoint string, maxTokens int) flow.Flow {
	t.Helper()
	body := fmt.Sprintf(`{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},
		         {"id":"chat","type":"mod","mod":"official.llm","action":"chat",
		          "inputs":{"endpoint":%q,"max_tokens":%d,"temperature":0}},
		         {"id":"end","type":"end"}],
		"edges":[{"from":"start.messages","to":"chat.messages"},{"from":"chat.text","to":"end.text"}]}`, endpoint, maxTokens)
	f, err := flow.Parse([]byte(body))
	if err != nil {
		t.Fatal(err)
	}
	return f
}

// {"責務":{"TestLLMChatThroughFlow":"公式のLLM MODが、権限の付与後にFlowから本文を返すことを確かめる"},
//
//	"処理":["模擬サーバーとLLM MODを用意する","権限が無いと拒否されることを見る","付与後、本文がendに届くことを見る"]}
func TestLLMChatThroughFlow(t *testing.T) {
	if testing.Short() {
		t.Skip("MODのビルドを伴うため -short では飛ばす")
	}
	dir := buildPackage(t, "official.llm", "llm", "llm-mod")
	policy := permission.NewPolicy()
	h := host.New(policy)
	defer h.Shutdown()
	if _, err := h.Register(dir); err != nil {
		t.Fatal(err)
	}
	srv := fakeChatServer(t, "こんにちは", "stop")
	f := llmFlow(t, srv.URL, 64)
	ctx, cancel := context.WithTimeout(context.Background(), 20*time.Second)
	defer cancel()
	input := map[string]any{"messages": []any{map[string]any{"role": "user", "content": "挨拶して"}}}

	_, err := f.Run(ctx, hostInvoker{h}, input)
	var modErr *mod.Error
	if !errors.As(err, &modErr) || modErr.Code != permission.CodeDenied {
		t.Fatalf("権限が無いのに通りました: %v", err)
	}

	policy.Grant("official.llm", "host.network")
	res, err := f.Run(ctx, hostInvoker{h}, input)
	if err != nil {
		t.Fatal(err)
	}
	if res.Output["text"] != "こんにちは" {
		t.Fatalf("本文が違います: %v", res.Output)
	}
}

// {"責務":{"TestLLMEmptyAtLimitIsReported":"上限に達して本文が空のとき、上限を上げるよう誤りにすることを確かめる"},
//
//	"処理":["本文が空で finish_reason が length の模擬サーバーを用意する","誤りのcodeが CONTENT_EMPTY になることを見る"]}
func TestLLMEmptyAtLimitIsReported(t *testing.T) {
	if testing.Short() {
		t.Skip("MODのビルドを伴うため -short では飛ばす")
	}
	dir := buildPackage(t, "official.llm", "llm", "llm-mod")
	policy := permission.NewPolicy()
	policy.Grant("official.llm", "host.network")
	h := host.New(policy)
	defer h.Shutdown()
	if _, err := h.Register(dir); err != nil {
		t.Fatal(err)
	}
	srv := fakeChatServer(t, "", "length")
	ctx, cancel := context.WithTimeout(context.Background(), 20*time.Second)
	defer cancel()
	input := json.RawMessage(fmt.Sprintf(`{"endpoint":%q,"messages":[{"role":"user","content":"x"}],"max_tokens":8}`, srv.URL))
	_, err := h.Invoke(ctx, "", protocol.Target{Mod: "official.llm", Action: "chat"}, input)
	var modErr *mod.Error
	if !errors.As(err, &modErr) || modErr.Code != "CONTENT_EMPTY" {
		t.Fatalf("CONTENT_EMPTY を期待しました: %v", err)
	}
}

// {"責務":{"TestLLMRealEndpoint":"実際のOpenAI互換サーバー（環境変数で指定）へ、LLM MODで会話を送れることを確かめる"},
//
//	"処理":["環境変数 OLL_LLM_ENDPOINT が無ければ飛ばす","MODを登録して権限を付与する","短い会話を送り、本文が空でないことを見る"],
//	"補足":"実モデルの確認用。例: OLL_LLM_ENDPOINT=http://127.0.0.1:8081 go test -run TestLLMRealEndpoint"}
func TestLLMRealEndpoint(t *testing.T) {
	endpoint := os.Getenv("OLL_LLM_ENDPOINT")
	if endpoint == "" {
		t.Skip("OLL_LLM_ENDPOINT が無いため飛ばします（実モデルの確認用）")
	}
	dir := buildPackage(t, "official.llm", "llm", "llm-mod")
	policy := permission.NewPolicy()
	policy.Grant("official.llm", "host.network")
	h := host.New(policy)
	defer h.Shutdown()
	if _, err := h.Register(dir); err != nil {
		t.Fatal(err)
	}
	f := llmFlow(t, endpoint, 2048)
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Minute)
	defer cancel()
	input := map[string]any{"messages": []any{map[string]any{"role": "user", "content": "日本語で一文だけ答えてください。"}}}
	res, err := f.Run(ctx, hostInvoker{h}, input)
	if err != nil {
		t.Fatal(err)
	}
	text, _ := res.Output["text"].(string)
	if text == "" {
		t.Fatalf("本文が空です: %v", res.Output)
	}
	t.Logf("本文: %s", text)
}
