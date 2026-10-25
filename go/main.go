// 受注管理システム（Go 版）の起動処理。
package main

import (
	"context"
	"embed"
	"log"
	"net/http"
	"os"

	"github.com/jackc/pgx/v5/pgxpool"
	"github.com/jackc/pgx/v5/tracelog"

	"ordermanagement/internal/web"
)

// 画面テンプレートと CSS・JavaScript は実行ファイルに埋め込む
//
//go:embed templates static
var assets embed.FS

func main() {
	// テーブルはスキーマ go にある（データベースは他の版と共用）
	dsn := getenv("DATABASE_URL", "postgres://orderapp:orderapp@localhost:5432/order_management?search_path=go")
	addr := getenv("ADDR", "localhost:8002")

	config, err := pgxpool.ParseConfig(dsn)
	if err != nil {
		log.Fatal(err)
	}
	// 実行した SQL とパラメータをログに出す（動作確認用）
	config.ConnConfig.Tracer = &tracelog.TraceLog{
		Logger: tracelog.LoggerFunc(func(_ context.Context, _ tracelog.LogLevel, msg string, data map[string]any) {
			if sql, ok := data["sql"]; ok {
				log.Printf("%s: %s %v", msg, sql, data["args"])
			}
		}),
		LogLevel: tracelog.LogLevelInfo,
	}

	pool, err := pgxpool.NewWithConfig(context.Background(), config)
	if err != nil {
		log.Fatal(err)
	}
	defer pool.Close()

	handler, err := web.NewServer(pool, assets)
	if err != nil {
		log.Fatal(err)
	}

	log.Printf("http://%s で待ち受けています", addr)
	log.Fatal(http.ListenAndServe(addr, handler))
}

func getenv(key, fallback string) string {
	if value := os.Getenv(key); value != "" {
		return value
	}
	return fallback
}
