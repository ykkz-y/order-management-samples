package repository

import (
	"context"

	"github.com/jackc/pgx/v5"

	"ordermanagement/internal/model"
)

// CustomerRepository は顧客マスタ（m_customer）を読み書きする。
type CustomerRepository struct {
	db DB
}

func NewCustomerRepository(db DB) *CustomerRepository {
	return &CustomerRepository{db: db}
}

// NULL 許容の列は COALESCE で空文字にして、Go の string で受け取れるようにする
const customerColumns = `customer_id, customer_code, customer_name,
	COALESCE(customer_kana, '') AS customer_kana, COALESCE(postal_code, '') AS postal_code,
	COALESCE(address, '') AS address, COALESCE(tel, '') AS tel, COALESCE(email, '') AS email,
	version, updated_at`

// Search は入力された条件だけを WHERE 句に組み立てて検索する（動的 SQL）。
func (r *CustomerRepository) Search(ctx context.Context, cond model.CustomerSearchCondition) (model.Page[model.Customer], error) {
	where := []string{"is_deleted = false"}
	args := pgx.NamedArgs{}
	if cond.CustomerCode != "" {
		where = append(where, "customer_code ILIKE @customerCode || '%'")
		args["customerCode"] = escapeLike(cond.CustomerCode)
	}
	if cond.CustomerName != "" {
		where = append(where, "(customer_name ILIKE '%' || @customerName || '%' OR customer_kana ILIKE '%' || @customerName || '%')")
		args["customerName"] = escapeLike(cond.CustomerName)
	}

	return selectPage[model.Customer](ctx, r.db,
		`SELECT COUNT(*) FROM m_customer`+whereSQL(where),
		`SELECT `+customerColumns+` FROM m_customer`+whereSQL(where)+` ORDER BY customer_code`,
		args, cond.Page)
}

// FindAll は削除されていない全顧客（選択肢用）。
func (r *CustomerRepository) FindAll(ctx context.Context) ([]model.Customer, error) {
	return selectList[model.Customer](ctx, r.db,
		`SELECT `+customerColumns+` FROM m_customer WHERE is_deleted = false ORDER BY customer_code`)
}

// FindByID は削除されていない顧客を 1 件取得する。無ければ nil。
func (r *CustomerRepository) FindByID(ctx context.Context, customerID int) (*model.Customer, error) {
	return selectOne[model.Customer](ctx, r.db,
		`SELECT `+customerColumns+` FROM m_customer WHERE customer_id = @customerId AND is_deleted = false`,
		pgx.NamedArgs{"customerId": customerID})
}

// ExistsCode は顧客コードが他の顧客（削除済みを含む）で使われているかどうか。
func (r *CustomerRepository) ExistsCode(ctx context.Context, customerCode string, excludeCustomerID int) (bool, error) {
	var exists bool
	err := r.db.QueryRow(ctx,
		`SELECT EXISTS (SELECT 1 FROM m_customer WHERE customer_code = @customerCode AND customer_id <> @excludeId)`,
		pgx.NamedArgs{"customerCode": customerCode, "excludeId": excludeCustomerID}).Scan(&exists)
	return exists, err
}

func (r *CustomerRepository) Insert(ctx context.Context, c model.Customer) (int, error) {
	var id int
	err := r.db.QueryRow(ctx, `
		INSERT INTO m_customer (customer_code, customer_name, customer_kana, postal_code, address, tel, email)
		VALUES (@customerCode, @customerName, NULLIF(@customerKana, ''), NULLIF(@postalCode, ''),
		        NULLIF(@address, ''), NULLIF(@tel, ''), NULLIF(@email, ''))
		RETURNING customer_id`, customerArgs(c)).Scan(&id)
	return id, err
}

// Update は version が一致する場合だけ更新し、version を 1 進める。戻り値は更新件数。
func (r *CustomerRepository) Update(ctx context.Context, c model.Customer) (int64, error) {
	tag, err := r.db.Exec(ctx, `
		UPDATE m_customer
		SET customer_code = @customerCode,
		    customer_name = @customerName,
		    customer_kana = NULLIF(@customerKana, ''),
		    postal_code   = NULLIF(@postalCode, ''),
		    address       = NULLIF(@address, ''),
		    tel           = NULLIF(@tel, ''),
		    email         = NULLIF(@email, ''),
		    version       = version + 1,
		    updated_at    = LOCALTIMESTAMP(0)
		WHERE customer_id = @customerId AND version = @version AND is_deleted = false`, customerArgs(c))
	return tag.RowsAffected(), err
}

// Delete は論理削除する。戻り値は更新件数。
func (r *CustomerRepository) Delete(ctx context.Context, customerID, version int) (int64, error) {
	tag, err := r.db.Exec(ctx, `
		UPDATE m_customer
		SET is_deleted = true, version = version + 1, updated_at = LOCALTIMESTAMP(0)
		WHERE customer_id = @customerId AND version = @version AND is_deleted = false`,
		pgx.NamedArgs{"customerId": customerID, "version": version})
	return tag.RowsAffected(), err
}

func customerArgs(c model.Customer) pgx.NamedArgs {
	return pgx.NamedArgs{
		"customerId":   c.CustomerID,
		"customerCode": c.CustomerCode,
		"customerName": c.CustomerName,
		"customerKana": c.CustomerKana,
		"postalCode":   c.PostalCode,
		"address":      c.Address,
		"tel":          c.Tel,
		"email":        c.Email,
		"version":      c.Version,
	}
}
