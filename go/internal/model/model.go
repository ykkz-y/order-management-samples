// Package model は、テーブルの行・検索条件・一覧のページを表す型を定義する。
package model

import "time"

// Customer は顧客マスタ。NULL 許容の列は SELECT 時に空文字に変換して受け取る。
type Customer struct {
	CustomerID   int       `db:"customer_id"`
	CustomerCode string    `db:"customer_code"`
	CustomerName string    `db:"customer_name"`
	CustomerKana string    `db:"customer_kana"`
	PostalCode   string    `db:"postal_code"`
	Address      string    `db:"address"`
	Tel          string    `db:"tel"`
	Email        string    `db:"email"`
	Version      int       `db:"version"`
	UpdatedAt    time.Time `db:"updated_at"`
}

// CustomerSearchCondition は顧客の検索条件。空文字の条件は絞り込みに使わない。
type CustomerSearchCondition struct {
	CustomerCode string // 前方一致
	CustomerName string // 顧客名・カナの部分一致
	Page         int
}

// Product は商品マスタ。
type Product struct {
	ProductID   int       `db:"product_id"`
	ProductCode string    `db:"product_code"`
	ProductName string    `db:"product_name"`
	Category    string    `db:"category"`
	UnitPrice   int64     `db:"unit_price"`
	Version     int       `db:"version"`
	UpdatedAt   time.Time `db:"updated_at"`
}

// ProductSearchCondition は商品の検索条件。
type ProductSearchCondition struct {
	ProductCode string // 前方一致
	ProductName string // 部分一致
	Category    string // 完全一致
	Page        int
}

// Order は受注（ヘッダ）。顧客コード・顧客名は m_customer を結合して取得する。
type Order struct {
	OrderID      int           `db:"order_id"`
	OrderNo      string        `db:"order_no"`
	OrderDate    time.Time     `db:"order_date"`
	CustomerID   int           `db:"customer_id"`
	CustomerCode string        `db:"customer_code"`
	CustomerName string        `db:"customer_name"`
	Status       OrderStatus   `db:"status"`
	SubTotal     int64         `db:"sub_total"`
	TaxAmount    int64         `db:"tax_amount"`
	TotalAmount  int64         `db:"total_amount"`
	Remarks      string        `db:"remarks"`
	Version      int           `db:"version"`
	CreatedAt    time.Time     `db:"created_at"`
	UpdatedAt    time.Time     `db:"updated_at"`
	Details      []OrderDetail `db:"-"`
}

// CanEdit は変更・出荷・キャンセルができるかどうか（「受注」状態のものだけ）。
func (o Order) CanEdit() bool {
	return o.Status == StatusReceived
}

// OrderDetail は受注明細。商品コード・商品名は m_product を結合して取得する。
type OrderDetail struct {
	OrderID     int    `db:"order_id"`
	RowNo       int    `db:"row_no"`
	ProductID   int    `db:"product_id"`
	ProductCode string `db:"product_code"`
	ProductName string `db:"product_name"`
	UnitPrice   int64  `db:"unit_price"`
	Quantity    int    `db:"quantity"`
	Amount      int64  `db:"amount"`
}

// OrderSearchCondition は受注の検索条件。ゼロ値（0、空文字、nil）の条件は絞り込みに使わない。
type OrderSearchCondition struct {
	OrderNo       string // 部分一致
	CustomerID    int
	OrderDateFrom string // yyyy-MM-dd
	OrderDateTo   string // yyyy-MM-dd
	Status        *OrderStatus
	Page          int
}

// StatusIs はステータスの条件が s かどうか（検索画面の選択状態の表示に使う）。
func (c OrderSearchCondition) StatusIs(s OrderStatus) bool {
	return c.Status != nil && *c.Status == s
}

// DashboardSummary はトップ画面の集計値。
type DashboardSummary struct {
	MonthlyOrderCount  int   `db:"monthly_order_count"`
	MonthlyTotalAmount int64 `db:"monthly_total_amount"`
	UnshippedCount     int   `db:"unshipped_count"`
	CustomerCount      int   `db:"customer_count"`
	ProductCount       int   `db:"product_count"`
}
