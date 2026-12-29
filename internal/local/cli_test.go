package local

import (
	"strings"
	"testing"
)

func TestVersion(t *testing.T) {
	var stdout strings.Builder
	if err := Run([]string{"version"}, &stdout); err != nil {
		t.Fatal(err)
	}
	if got := stdout.String(); got != "toa dev\n" {
		t.Fatalf("stdout = %q, want %q", got, "toa dev\n")
	}
}

func TestInvalidCommand(t *testing.T) {
	for _, tt := range []struct {
		name string
		args []string
	}{
		{"missing", nil},
		{"unknown", []string{"unknown"}},
		{"extra argument", []string{"version", "extra"}},
	} {
		t.Run(tt.name, func(t *testing.T) {
			var stdout strings.Builder
			err := Run(tt.args, &stdout)
			if err == nil || !strings.Contains(err.Error(), "usage: toa version") {
				t.Fatalf("expected usage error, got %v", err)
			}
			if stdout.Len() != 0 {
				t.Fatalf("unexpected stdout: %q", stdout.String())
			}
		})
	}
}
