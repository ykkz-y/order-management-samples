package repository

import (
	"context"
	"time"

	"github.com/jackc/pgx/v5"

	"ordermanagement/internal/model"
)

// OrderRepository は受注（t_order）と受注明細（t_order_detail）を読み書きする。
type OrderRepository struct {
	db DB
}

func NewOrderRepository(db DB) *OrderRepository {
	return &OrderRepository{db: db}
}

const orderColumns = `o.order_id, o.order_no, o.order_date, o.customer_id, c.customer_code, c.customer_name,
	o.status, o.sub_total, o.tax_amount, o.total_amount, COALESCE(o.remarks, '') AS remarks, o.version,
	o.created_at, o.updated_at`

const orderFrom = ` FROM t_order o INNER JOIN m_customer c ON c.customer_id = o.customer_id`

// Search は入力された条件だけを WHERE 句に組み立てて検索する（動的 SQL）。
func (r *OrderRepository) Search(ctx context.Context, cond model.OrderSearchCondition) (model.Page[model.Order], error) {
	var where []string
	args := pgx.NamedArgs{}
	if cond.OrderNo != "" {
		where = append(where, "o.order_no ILIKE '%' || @orderNo || '%'")
		args["orderNo"] = escapeLike(cond.OrderNo)
	}
	if cond.CustomerID != 0 {
		where = append(where, "o.customer_id = @customerId")
		args["customerId"] = cond.CustomerID
	}
	if date, err := time.Parse(time.DateOnly, cond.OrderDateFrom); err == nil {
		where = append(where, "o.order_date >= @orderDateFrom")
		args["orderDateFrom"] = date
	}
	if date, err := time.Parse(time.DateOnly, cond.OrderDateTo); err == nil {
		where = append(where, "o.order_date <= @orderDateTo")
		args["orderDateTo"] = date
	}
	if cond.Status != nil {
		where = append(where, "o.status = @status")
		args["status"] = *cond.Status
	}

	return selectPage[model.Order](ctx, r.db,
		`SELECT COUNT(*) FROM t_order o`+whereSQL(where),
		`SELECT `+orderColumns+orderFrom+whereSQL(where)+` ORDER BY o.order_date DESC, o.order_id DESC`,
		args, cond.Page)
}

// FindByID は受注を明細付きで 1 件取得する。無ければ nil。
func (r *OrderRepository) FindByID(ctx context.Context, orderID int) (*model.Order, error) {
	order, err := selectOne[model.Order](ctx, r.db,
		`SELECT `+orderColumns+orderFrom+` WHERE o.order_id = @orderId`,
		pgx.NamedArgs{"orderId": orderID})
	if order == nil || err != nil {
		return nil, err
	}

	order.Details, err = selectList[model.OrderDetail](ctx, r.db, `
		SELECT d.order_id, d.row_no, d.product_id, p.product_code, p.product_name,
		       d.unit_price, d.quantity, d.amount
		FROM t_order_detail d
		INNER JOIN m_product p ON p.product_id = d.product_id
		WHERE d.order_id = @orderId
		ORDER BY d.row_no`, pgx.NamedArgs{"orderId": orderID})
	return order, err
}

// FindRecent は最近登録された受注 5 件。
func (r *OrderRepository) FindRecent(ctx context.Context) ([]model.Order, error) {
	return selectList[model.Order](ctx, r.db,
		`SELECT `+orderColumns+orderFrom+` ORDER BY o.order_id DESC LIMIT 5`)
}

// DashboardSummary はトップ画面の集計（キャンセル分は当月実績から除外）。
func (r *OrderRepository) DashboardSummary(ctx context.Context) (model.DashboardSummary, error) {
	summary, err := selectOne[model.DashboardSummary](ctx, r.db, `
		WITH monthly AS (
		    SELECT * FROM t_order
		    WHERE status <> 9
		      AND order_date >= date_trunc('month', CURRENT_DATE)
		      AND order_date < date_trunc('month', CURRENT_DATE) + interval '1 month'
		)
		SELECT
		    (SELECT COUNT(*) FROM monthly) AS monthly_order_count,
		    (SELECT COALESCE(SUM(total_amount), 0) FROM monthly) AS monthly_total_amount,
		    (SELECT COUNT(*) FROM t_order WHERE status = 0) AS unshipped_count,
		    (SELECT COUNT(*) FROM m_customer WHERE is_deleted = false) AS customer_count,
		    (SELECT COUNT(*) FROM m_product WHERE is_deleted = false) AS product_count`)
	if err != nil {
		return model.DashboardSummary{}, err
	}
	return *summary, nil
}

// Insert は受注ヘッダを登録する。受注番号はシーケンスから採番する（ORD-yyyyMMdd-00001）。
func (r *OrderRepository) Insert(ctx context.Context, o model.Order) (int, error) {
	var id int
	err := r.db.QueryRow(ctx, `
		INSERT INTO t_order (order_no, order_date, customer_id, status, sub_total, tax_amount, total_amount, remarks)
		VALUES ('ORD-' || to_char(@orderDate::date, 'YYYYMMDD') || '-' || lpad((nextval('seq_order_no') % 100000)::text, 5, '0'),
		        @orderDate, @customerId, @status, @subTotal, @taxAmount, @totalAmount, NULLIF(@remarks, ''))
		RETURNING order_id`, orderArgs(o)).Scan(&id)
	return id, err
}

func (r *OrderRepository) InsertDetail(ctx context.Context, d model.OrderDetail) error {
	_, err := r.db.Exec(ctx, `
		INSERT INTO t_order_detail (order_id, row_no, product_id, unit_price, quantity, amount)
		VALUES (@orderId, @rowNo, @productId, @unitPrice, @quantity, @amount)`,
		pgx.NamedArgs{
			"orderId":   d.OrderID,
			"rowNo":     d.RowNo,
			"productId": d.ProductID,
			"unitPrice": d.UnitPrice,
			"quantity":  d.Quantity,
			"amount":    d.Amount,
		})
	return err
}

// Update は「受注」状態で version が一致する場合だけ更新する。戻り値は更新件数。
func (r *OrderRepository) Update(ctx context.Context, o model.Order) (int64, error) {
	tag, err := r.db.Exec(ctx, `
		UPDATE t_order
		SET order_date   = @orderDate,
		    customer_id  = @customerId,
		    sub_total    = @subTotal,
		    tax_amount   = @taxAmount,
		    total_amount = @totalAmount,
		    remarks      = NULLIF(@remarks, ''),
		    version      = version + 1,
		    updated_at   = LOCALTIMESTAMP(0)
		WHERE order_id = @orderId AND version = @version AND status = 0`, orderArgs(o))
	return tag.RowsAffected(), err
}

// UpdateStatus は「受注」状態で version が一致する場合だけステータスを変える。戻り値は更新件数。
func (r *OrderRepository) UpdateStatus(ctx context.Context, orderID, version int, status model.OrderStatus) (int64, error) {
	tag, err := r.db.Exec(ctx, `
		UPDATE t_order
		SET status = @status, version = version + 1, updated_at = LOCALTIMESTAMP(0)
		WHERE order_id = @orderId AND version = @version AND status = 0`,
		pgx.NamedArgs{"orderId": orderID, "version": version, "status": status})
	return tag.RowsAffected(), err
}

func (r *OrderRepository) DeleteDetails(ctx context.Context, orderID int) error {
	_, err := r.db.Exec(ctx, `DELETE FROM t_order_detail WHERE order_id = @orderId`, pgx.NamedArgs{"orderId": orderID})
	return err
}

func orderArgs(o model.Order) pgx.NamedArgs {
	return pgx.NamedArgs{
		"orderId":     o.OrderID,
		"orderDate":   o.OrderDate,
		"customerId":  o.CustomerID,
		"status":      o.Status,
		"subTotal":    o.SubTotal,
		"taxAmount":   o.TaxAmount,
		"totalAmount": o.TotalAmount,
		"remarks":     o.Remarks,
		"version":     o.Version,
	}
}
