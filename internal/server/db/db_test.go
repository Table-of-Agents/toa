package db

import (
	"context"
	"errors"
	"fmt"
	"os"
	"slices"
	"strings"
	"testing"
	"testing/fstest"
	"time"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgconn"
	"github.com/jackc/pgx/v5/pgxpool"
)

// testPool connects to TOA_TEST_DATABASE_URL inside a new schema that is
// dropped after the test, so tests never touch existing tables.
func testPool(t *testing.T) *pgxpool.Pool {
	t.Helper()
	url := os.Getenv("TOA_TEST_DATABASE_URL")
	if url == "" {
		if os.Getenv("CI") != "" {
			t.Fatal("TOA_TEST_DATABASE_URL is required in CI")
		}
		t.Skip("TOA_TEST_DATABASE_URL is not set; skipping database test")
	}
	ctx := context.Background()

	admin, err := Open(ctx, url)
	if err != nil {
		t.Fatal(err)
	}
	schema := fmt.Sprintf("test_%d", time.Now().UnixNano())
	ident := pgx.Identifier{schema}.Sanitize()
	if _, err := admin.Exec(ctx, "CREATE SCHEMA "+ident); err != nil {
		admin.Close()
		t.Fatal(err)
	}
	t.Cleanup(func() {
		defer admin.Close()
		if _, err := admin.Exec(context.Background(), "DROP SCHEMA "+ident+" CASCADE"); err != nil {
			t.Errorf("drop test schema: %v", err)
		}
	})

	cfg, err := pgxpool.ParseConfig(url)
	if err != nil {
		t.Fatal(err)
	}
	cfg.ConnConfig.RuntimeParams["search_path"] = schema
	pool, err := openConfig(ctx, cfg)
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(pool.Close)
	return pool
}

func TestMigrate(t *testing.T) {
	pool := testPool(t)
	ctx := context.Background()

	applied, err := Migrate(ctx, pool, Migrations)
	if err != nil {
		t.Fatal(err)
	}
	if !slices.Equal(applied, []int64{1}) {
		t.Fatalf("applied = %v, want [1]", applied)
	}

	applied, err = Migrate(ctx, pool, Migrations)
	if err != nil {
		t.Fatalf("second run: %v", err)
	}
	if len(applied) != 0 {
		t.Fatalf("second run applied = %v, want none", applied)
	}
}

func TestMembersGitHubIDUnique(t *testing.T) {
	pool := testPool(t)
	ctx := context.Background()
	if _, err := Migrate(ctx, pool, Migrations); err != nil {
		t.Fatal(err)
	}

	const insert = "INSERT INTO members (github_id) VALUES ($1)"
	if _, err := pool.Exec(ctx, insert, 42); err != nil {
		t.Fatal(err)
	}
	_, err := pool.Exec(ctx, insert, 42)
	var pgErr *pgconn.PgError
	if !errors.As(err, &pgErr) || pgErr.Code != "23505" {
		t.Fatalf("duplicate github_id: got %v, want unique violation", err)
	}
}

func TestMigrateFailure(t *testing.T) {
	pool := testPool(t)
	ctx := context.Background()
	broken := fstest.MapFS{
		"00001_ok.sql":     {Data: []byte("-- +goose Up\nCREATE TABLE ok (id INT);\n")},
		"00002_broken.sql": {Data: []byte("-- +goose Up\nCREATE TABLE broken (id NOPE);\n")},
	}

	if _, err := Migrate(ctx, pool, broken); err == nil {
		t.Fatal("expected error from broken migration")
	}
	var exists bool
	if err := pool.QueryRow(ctx, "SELECT to_regclass('broken') IS NOT NULL").Scan(&exists); err != nil {
		t.Fatal(err)
	}
	if exists {
		t.Fatal("broken migration left a table behind")
	}
}

func TestOpenErrorsHidePassword(t *testing.T) {
	const password = "s3cret-pw"
	tests := []struct {
		name string
		url  string
	}{
		{"empty", ""},
		{"invalid", "postgres://toa:" + password + "@[bad/toa"},
		{"unreachable", "postgres://toa:" + password + "@127.0.0.1:1/toa?connect_timeout=1"},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			pool, err := Open(context.Background(), tt.url)
			if err == nil {
				pool.Close()
				t.Fatal("expected error")
			}
			if strings.Contains(err.Error(), password) {
				t.Fatalf("error contains password: %v", err)
			}
		})
	}
}

func TestRedact(t *testing.T) {
	base := errors.New("dial: user toa password hunter2 refused")
	err := redact(base, "hunter2")
	if strings.Contains(err.Error(), "hunter2") {
		t.Fatalf("password not redacted: %v", err)
	}
	if !errors.Is(err, base) {
		t.Fatal("redacted error does not wrap the original")
	}
}
