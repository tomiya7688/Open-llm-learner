package main

import (
	"bytes"
	"context"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"sync"
	"testing"
)

// U961 の試験で使う、偽の認証トークン（実在しない値）。応答・エラー文・保存先に出てはならない。
const modelFetchTestToken = "hf_U961FakeTokenValue0123456789"

// {"責務":{"hubRecord":"偽の Hugging Face が受けた Authorization の値を、経路（パス）ごとに記録する"},
//
//	"フィールド":{"mu":"記録の排他","auth":"経路ごとの Authorization の値（無ければ記録されていない）","count":"受けた要求の数"}}
type hubRecord struct {
	mu    sync.Mutex
	auth  map[string]string
	count int
}

// {"責務":{"hubRecord.add":"一件の要求の経路と Authorization を記録する"},
//
//	"引数":{"path":"要求の経路","authz":"受けた Authorization の値（無ければ空）"}}
func (h *hubRecord) add(path, authz string) {
	h.mu.Lock()
	defer h.mu.Unlock()
	h.auth[path] = authz
	h.count++
}

// {"責務":{"hubRecord.authOf":"経路ごとに記録された Authorization の値を返す"},
//
//	"引数":{"path":"調べる経路"},"戻り値":{"v":"Authorization の値（無ければ空）"}}
func (h *hubRecord) authOf(path string) string {
	h.mu.Lock()
	defer h.mu.Unlock()
	return h.auth[path]
}

// {"責務":{"hubRecord.requests":"記録された要求の数を返す"},"戻り値":{"n":"受けた要求の数"}}
func (h *hubRecord) requests() int {
	h.mu.Lock()
	defer h.mu.Unlock()
	return h.count
}

// {"責務":{"fakeHub":"ループバックに偽の Hugging Face を立てる。一覧 API は listStatus を返し、ファイルの本文は固定の値を返す",
//
//	"処理":["一覧 API（/api/models/...）は listStatus が 200 なら config.json と model.bin の一覧を返し、それ以外は同じ番号の誤りを返す","取得の経路（/org/m/resolve/...）は固定の本文を返す","受けた Authorization を hubRecord に記録する"],
//	"引数":{"t":"テストの実行環境","listStatus":"一覧 API の応答の状態（200 または誤りの番号）"},
//	"戻り値":{"srv":"偽のサーバー（テスト終了時に閉じる）","rec":"受けた要求の記録"},
//	"副作用":"ループバックの一時サーバーを立てる（t.Cleanup で閉じる）。実際の Hugging Face には接続しない",
//	"エラー":"なし"}
func fakeHub(t *testing.T, listStatus int) (*httptest.Server, *hubRecord) {
	t.Helper()
	rec := &hubRecord{auth: map[string]string{}}
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		rec.add(r.URL.Path, r.Header.Get("Authorization"))
		switch {
		case strings.HasPrefix(r.URL.Path, "/api/models/"):
			if listStatus != http.StatusOK {
				http.Error(w, "unavailable", listStatus)
				return
			}
			_ = json.NewEncoder(w).Encode(map[string]any{
				"siblings": []map[string]any{{"rfilename": "config.json"}, {"rfilename": "model.bin"}},
			})
		case strings.HasPrefix(r.URL.Path, "/org/m/resolve/main/"):
			_, _ = w.Write([]byte("fixed-body-U961"))
		default:
			http.NotFound(w, r)
		}
	}))
	t.Cleanup(srv.Close)
	return srv, rec
}

// {"責務":{"clearHFToken":"環境変数 HF_TOKEN を空にして、試験の結果が実行環境の値に左右されないようにする"},
//
//	"引数":{"t":"テストの実行環境"},"副作用":"テスト終了時に元の値へ戻す（t.Setenv）"}
func clearHFToken(t *testing.T) {
	t.Helper()
	t.Setenv("HF_TOKEN", "")
}

// {"責務":{"assertNoToken":"文字列に、試験のトークンの値が含まれないことを確かめる"},
//
//	"引数":{"t":"テストの実行環境","where":"確かめる場所の名前（失敗時の表示用）","text":"確かめる文字列"},
//	"副作用":"なし",
//	"エラー":"トークンの値を含めば t.Fatalf（値そのものは表示しない）"}
func assertNoToken(t *testing.T, where, text string) {
	t.Helper()
	if strings.Contains(text, modelFetchTestToken) {
		t.Fatalf("%s にトークンの値が出ています（値は表示しません）", where)
	}
}

// {"責務":{"TestModelFetchTokenReachesHubAndStaysOutOfOutputOverGo":"Go の入口で要求の token が偽の Hugging Face へ Bearer として届き、応答・保存先のどこにも値が残らないことを確かめる"},
//
//	"処理":["偽の一覧 API（200）を立て、要求に token を入れて model_fetch を実行する","一覧と両方の取得の要求に Bearer の値が付いたことを確かめる","応答の JSON と、保存先のすべてのファイルにトークンの値が無いことを確かめる"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"偽のサーバーを立てる。保存先は一時フォルダ",
//	"エラー":"届かない・応答やファイルに値が出る場合は失敗させる"}
func TestModelFetchTokenReachesHubAndStaysOutOfOutputOverGo(t *testing.T) {
	clearHFToken(t)
	srv, rec := fakeHub(t, http.StatusOK)
	out := filepath.Join(t.TempDir(), "out")
	req, _ := json.Marshal(map[string]any{"repo": "org/m", "out": out, "base": srv.URL, "token": modelFetchTestToken})
	res, err := runTrainer(context.Background(), "model_fetch", req)
	if err != nil {
		t.Fatalf("model_fetch: %v", err)
	}
	want := "Bearer " + modelFetchTestToken
	if got := rec.authOf("/api/models/org/m/revision/main"); got != want {
		t.Fatalf("一覧の要求に token が届いていません（値は表示しません）: 受けた長さ %d", len(got))
	}
	if got := rec.authOf("/org/m/resolve/main/model.bin"); got != want {
		t.Fatalf("取得の要求に token が届いていません（値は表示しません）: 受けた長さ %d", len(got))
	}
	var got struct {
		Out   string `json:"out"`
		Files int    `json:"files"`
	}
	if err := json.Unmarshal(res, &got); err != nil {
		t.Fatalf("応答の読込み: %v %s", err, res)
	}
	if got.Files != 2 || got.Out != out {
		t.Fatalf("応答が期待と違います: %s", res)
	}
	assertNoToken(t, "応答", string(res))
	err = filepath.Walk(out, func(p string, info os.FileInfo, werr error) error {
		if werr != nil || info.IsDir() {
			return werr
		}
		b, rerr := os.ReadFile(p)
		if rerr != nil {
			return rerr
		}
		if bytes.Contains(b, []byte(modelFetchTestToken)) {
			t.Fatalf("保存先のファイルにトークンの値が残っています: %s", filepath.Base(p))
		}
		return nil
	})
	if err != nil {
		t.Fatalf("保存先の読込み: %v", err)
	}
}

// {"責務":{"TestModelFetchTokenNotInErrorTextOverGo":"Go の入口で token を付けた取得が失敗しても、エラー文に token の値が出ないことを確かめる"},
//
//	"処理":["偽の一覧 API を 404 で返すサーバーを立てる","要求に token を入れて model_fetch を実行し、失敗することを確かめる","token が届いたこと（誤りの前に送られたこと）と、エラー文に値が無いことを確かめる"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"偽のサーバーを立てる",
//	"エラー":"成功した・エラー文に値が出た場合は失敗させる"}
func TestModelFetchTokenNotInErrorTextOverGo(t *testing.T) {
	clearHFToken(t)
	srv, rec := fakeHub(t, http.StatusNotFound)
	req, _ := json.Marshal(map[string]any{"repo": "org/m", "out": filepath.Join(t.TempDir(), "out"), "base": srv.URL, "token": modelFetchTestToken})
	res, err := runTrainer(context.Background(), "model_fetch", req)
	if err == nil {
		t.Fatalf("404 の一覧で成功しました: %s", res)
	}
	if got := rec.authOf("/api/models/org/m/revision/main"); got != "Bearer "+modelFetchTestToken {
		t.Fatalf("失敗の前に token が届いていません（値は表示しません）")
	}
	assertNoToken(t, "エラー文", err.Error())
}

// {"責務":{"TestModelFetchTokenFromEnvNotInOutputOverGo":"要求に token が無い時は環境変数 HF_TOKEN を使い、その値も応答・保存先に出ないことを確かめる"},
//
//	"処理":["環境変数 HF_TOKEN に試験の値を入れる","要求に token を入れずに model_fetch を実行する","環境変数の値が Bearer で届き、応答と保存先に値が無いことを確かめる"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"環境変数 HF_TOKEN を試験の間だけ変える（t.Setenv で戻す）。偽のサーバーを立てる",
//	"エラー":"届かない・値が出た場合は失敗させる"}
func TestModelFetchTokenFromEnvNotInOutputOverGo(t *testing.T) {
	t.Setenv("HF_TOKEN", modelFetchTestToken)
	srv, rec := fakeHub(t, http.StatusOK)
	out := filepath.Join(t.TempDir(), "out")
	req, _ := json.Marshal(map[string]any{"repo": "org/m", "out": out, "base": srv.URL})
	res, err := runTrainer(context.Background(), "model_fetch", req)
	if err != nil {
		t.Fatalf("model_fetch: %v", err)
	}
	if got := rec.authOf("/org/m/resolve/main/config.json"); got != "Bearer "+modelFetchTestToken {
		t.Fatalf("環境変数の token が取得の要求に届いていません（値は表示しません）")
	}
	assertNoToken(t, "応答", string(res))
	b, err := os.ReadFile(filepath.Join(out, "manifest.json"))
	if err != nil {
		t.Fatalf("manifest の読込み: %v", err)
	}
	assertNoToken(t, "manifest.json", string(b))
}

// {"責務":{"TestModelFetchTokenTypeErrorHidesValueOverGo":"token が文字列でない時は入力の誤りとして失敗し、エラー文に値が出ず、通信もしないことを確かめる"},
//
//	"処理":["token に数値を入れて model_fetch を実行する","失敗し、要求が偽のサーバーに届かないことを確かめる","エラー文に値（数字）が出ないことを確かめる"],
//	"引数":{"t":"テストの実行環境"},
//	"戻り値":"なし（失敗時は t.Fatalf）",
//	"副作用":"偽のサーバーを立てる",
//	"エラー":"成功した・通信した・値が出た場合は失敗させる"}
func TestModelFetchTokenTypeErrorHidesValueOverGo(t *testing.T) {
	clearHFToken(t)
	srv, rec := fakeHub(t, http.StatusOK)
	req, _ := json.Marshal(map[string]any{"repo": "org/m", "out": filepath.Join(t.TempDir(), "out"), "base": srv.URL, "token": 98765432})
	res, err := runTrainer(context.Background(), "model_fetch", req)
	if err == nil {
		t.Fatalf("token が数値なのに成功しました: %s", res)
	}
	if rec.requests() != 0 {
		t.Fatalf("token の誤りの後に通信しています: %d 件", rec.requests())
	}
	if strings.Contains(err.Error(), "98765432") {
		t.Fatalf("エラー文に token の値が出ています（値は表示しません）")
	}
}
