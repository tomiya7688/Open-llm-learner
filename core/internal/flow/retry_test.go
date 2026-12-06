package flow

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"strings"
	"testing"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/protocol"
)

// 最初の fails 回だけ失敗し、その後は入力を返す試験用の呼出し口。呼出し回数を数える。
type flakyInvoker struct {
	fails int
	calls *int
}

// {"責務":{"Invoke":"最初の数回だけ失敗し、以後は入力をそのまま返す"},
//
//	"引数":{"ctx":"未使用","t":"呼出先","input":"入力"},"戻り値":{"output":"入力（成功時）"},"エラー":{"error":"最初の fails 回"}}
func (f flakyInvoker) Invoke(ctx context.Context, t protocol.Target, input json.RawMessage) (json.RawMessage, error) {
	*f.calls++
	if *f.calls <= f.fails {
		return nil, errors.New("一時的な失敗")
	}
	return input, nil
}

// {"責務":{"retryFlow":"mod ノード1つに retry（JSON片）を付けた試験用のFlowを作る"},
//
//	"引数":{"retry":"retry の JSON（空可）"},"戻り値":{"src":"Flowの JSON"}}
func retryFlow(retry string) string {
	return fmt.Sprintf(`{"format":"open-llm-learner.flow","format_version":"1",
		"nodes":[{"id":"start","type":"start"},
		         {"id":"m","type":"mod","mod":"m","action":"echo","inputs":{"value":"ok"}%s},
		         {"id":"end","type":"end"}],
		"edges":[{"from":"m.value","to":"end.value"}]}`, retry)
}

// {"責務":{"TestRetryRecoversAfterFailures":"失敗が回数以内に収まれば、再試行で成功することを確かめる"},
//
//	"処理":["2回失敗する呼出し口を用意し、retry.max 2 で実行する","成功し、呼出しが3回だったことを見る"]}
func TestRetryRecoversAfterFailures(t *testing.T) {
	f, err := Parse([]byte(retryFlow(`,"retry":{"max":2,"delay_ms":1}`)))
	if err != nil {
		t.Fatal(err)
	}
	calls := 0
	res, err := f.Run(context.Background(), flakyInvoker{fails: 2, calls: &calls}, nil)
	if err != nil {
		t.Fatalf("再試行で成功しませんでした: %v", err)
	}
	if calls != 3 || res.Output["value"] != "ok" {
		t.Fatalf("calls=%d output=%v", calls, res.Output)
	}
}

// {"責務":{"TestRetryGivesUpAfterLimit":"回数を使い切ったら失敗することを確かめる"},
//
//	"処理":["5回失敗する呼出し口を用意し、retry.max 2 で実行する","失敗し、呼出しが3回（初回＋2回）だったことを見る"]}
func TestRetryGivesUpAfterLimit(t *testing.T) {
	f, err := Parse([]byte(retryFlow(`,"retry":{"max":2}`)))
	if err != nil {
		t.Fatal(err)
	}
	calls := 0
	_, err = f.Run(context.Background(), flakyInvoker{fails: 5, calls: &calls}, nil)
	if err == nil || calls != 3 || !strings.Contains(err.Error(), "3 回試行") {
		t.Fatalf("err=%v calls=%d", err, calls)
	}
}

// {"責務":{"TestNoRetryByDefault":"retry が無いmodは、1回だけ呼ばれることを確かめる"},
//
//	"処理":["1回失敗する呼出し口で retry の無いFlowを実行する","失敗し、呼出しが1回だけだったことを見る"]}
func TestNoRetryByDefault(t *testing.T) {
	f, err := Parse([]byte(retryFlow("")))
	if err != nil {
		t.Fatal(err)
	}
	calls := 0
	if _, err := f.Run(context.Background(), flakyInvoker{fails: 1, calls: &calls}, nil); err == nil || calls != 1 {
		t.Fatalf("err=%v calls=%d", err, calls)
	}
}

// {"責務":{"TestRetryStopsOnCancel":"再試行の待ちの途中で取り消されたら、待たずに止まることを確かめる"},
//
//	"処理":["常に失敗し、待ちが長い retry を付けて、短い期限で実行する","期限より長くは待たずに失敗することを見る"]}
func TestRetryStopsOnCancel(t *testing.T) {
	f, err := Parse([]byte(retryFlow(`,"retry":{"max":5,"delay_ms":10000}`)))
	if err != nil {
		t.Fatal(err)
	}
	calls := 0
	ctx, cancel := context.WithTimeout(context.Background(), 100*time.Millisecond)
	defer cancel()
	start := time.Now()
	if _, err := f.Run(ctx, flakyInvoker{fails: 100, calls: &calls}, nil); err == nil {
		t.Fatal("取り消されたのに成功しました")
	}
	if elapsed := time.Since(start); elapsed > 5*time.Second || calls != 1 {
		t.Fatalf("待ちを止めませんでした: elapsed=%v calls=%d", elapsed, calls)
	}
}

// {"責務":{"TestValidateRetryRules":"retry の付け方と範囲の誤りを検査で拒否することを確かめる"},
//
//	"処理":["mod以外への付与・回数0と上限超え・待ち時間の負と上限超えを読ませる","すべて誤りになることを見る"]}
func TestValidateRetryRules(t *testing.T) {
	bad := []string{
		`{"id":"s","type":"set","key":"k","retry":{"max":1}}`,
		`{"id":"m","type":"mod","mod":"m","action":"echo","retry":{"max":0}}`,
		`{"id":"m","type":"mod","mod":"m","action":"echo","retry":{"max":11}}`,
		`{"id":"m","type":"mod","mod":"m","action":"echo","retry":{"max":1,"delay_ms":-1}}`,
		`{"id":"m","type":"mod","mod":"m","action":"echo","retry":{"max":1,"delay_ms":60001}}`,
	}
	for _, n := range bad {
		src := fmt.Sprintf(`{"format":"open-llm-learner.flow","format_version":"1",
			"nodes":[{"id":"start","type":"start"},%s,{"id":"end","type":"end"}],"edges":[]}`, n)
		if _, err := Parse([]byte(src)); err == nil {
			t.Errorf("誤った retry が通りました: %s", n)
		}
	}
}
