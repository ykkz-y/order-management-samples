// Package repository は SQL を実行してテーブルを読み書きする。
// SQL は各メソッドに直接書き、パラメータは pgx の名前付き引数（@name）で渡す。
package repository

import (
	"context"
	"strings"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgconn"

	"ordermanagement/internal/model"
)

// DB はコネクションプールとトランザクションの共通インターフェース。
// リポジトリをどちらで作るかで、SQL がトランザクション内で実行されるかどうかが決まる。
type DB interface {
	Exec(ctx context.Context, sql string, args ...any) (pgconn.CommandTag, error)
	Query(ctx context.Context, sql string, args ...any) (pgx.Rows, error)
	QueryRow(ctx context.Context, sql string, args ...any) pgx.Row
}

// whereSQL は条件の一覧を WHERE 句にする。条件が無ければ空文字。
func whereSQL(conditions []string) string {
	if len(conditions) == 0 {
		return ""
	}
	return " WHERE " + strings.Join(conditions, " AND ")
}

// escapeLike は LIKE 検索で % や _ を文字として扱うためのエスケープ。
var escapeLike = strings.NewReplacer(`\`, `\\`, `%`, `\%`, `_`, `\_`).Replace

// selectList は SELECT 結果を、列名と同じ db タグを持つ構造体のスライスにする。
func selectList[T any](ctx context.Context, db DB, sql string, args ...any) ([]T, error) {
	rows, err := db.Query(ctx, sql, args...)
	if err != nil {
		return nil, err
	}
	return pgx.CollectRows(rows, pgx.RowToStructByNameLax[T])
}

// selectOne は 1 行を取得する。該当する行が無ければ nil。
func selectOne[T any](ctx context.Context, db DB, sql string, args ...any) (*T, error) {
	rows, err := db.Query(ctx, sql, args...)
	if err != nil {
		return nil, err
	}
	item, err := pgx.CollectOneRow(rows, pgx.RowToAddrOfStructByNameLax[T])
	if err == pgx.ErrNoRows {
		return nil, nil
	}
	return item, err
}

// selectPage は件数を数えてからページを確定し、そのページの行を取得する。
// selectSQL の末尾に LIMIT / OFFSET を付けて実行する。
func selectPage[T any](ctx context.Context, db DB, countSQL, selectSQL string, args pgx.NamedArgs, page int) (model.Page[T], error) {
	var total int
	if err := db.QueryRow(ctx, countSQL, args).Scan(&total); err != nil {
		return model.Page[T]{}, err
	}

	page = model.ClampPage(page, total)
	args["limit"] = model.PageSize
	args["offset"] = model.Offset(page)
	items, err := selectList[T](ctx, db, selectSQL+" LIMIT @limit OFFSET @offset", args)
	if err != nil {
		return model.Page[T]{}, err
	}
	return model.Page[T]{Items: items, Total: total, Number: page}, nil
}
