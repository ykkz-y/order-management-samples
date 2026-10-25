package repository

import (
	"context"

	"github.com/jackc/pgx/v5"

	"ordermanagement/internal/model"
)

// ProductRepository は商品マスタ（m_product）を読み書きする。
type ProductRepository struct {
	db DB
}

func NewProductRepository(db DB) *ProductRepository {
	return &ProductRepository{db: db}
}

const productColumns = `product_id, product_code, product_name, COALESCE(category, '') AS category,
	unit_price, version, updated_at`

// Search は入力された条件だけを WHERE 句に組み立てて検索する（動的 SQL）。
func (r *ProductRepository) Search(ctx context.Context, cond model.ProductSearchCondition) (model.Page[model.Product], error) {
	where := []string{"is_deleted = false"}
	args := pgx.NamedArgs{}
	if cond.ProductCode != "" {
		where = append(where, "product_code ILIKE @productCode || '%'")
		args["productCode"] = escapeLike(cond.ProductCode)
	}
	if cond.ProductName != "" {
		where = append(where, "product_name ILIKE '%' || @productName || '%'")
		args["productName"] = escapeLike(cond.ProductName)
	}
	if cond.Category != "" {
		where = append(where, "category = @category")
		args["category"] = cond.Category
	}

	return selectPage[model.Product](ctx, r.db,
		`SELECT COUNT(*) FROM m_product`+whereSQL(where),
		`SELECT `+productColumns+` FROM m_product`+whereSQL(where)+` ORDER BY product_code`,
		args, cond.Page)
}

// FindAll は削除されていない全商品（選択肢用）。
func (r *ProductRepository) FindAll(ctx context.Context) ([]model.Product, error) {
	return selectList[model.Product](ctx, r.db,
		`SELECT `+productColumns+` FROM m_product WHERE is_deleted = false ORDER BY product_code`)
}

// Categories は登録されているカテゴリの一覧（検索条件の選択肢用）。
func (r *ProductRepository) Categories(ctx context.Context) ([]string, error) {
	rows, err := r.db.Query(ctx, `
		SELECT DISTINCT category FROM m_product
		WHERE is_deleted = false AND category IS NOT NULL
		ORDER BY category`)
	if err != nil {
		return nil, err
	}
	return pgx.CollectRows(rows, pgx.RowTo[string])
}

// FindByID は削除されていない商品を 1 件取得する。無ければ nil。
func (r *ProductRepository) FindByID(ctx context.Context, productID int) (*model.Product, error) {
	return selectOne[model.Product](ctx, r.db,
		`SELECT `+productColumns+` FROM m_product WHERE product_id = @productId AND is_deleted = false`,
		pgx.NamedArgs{"productId": productID})
}

// ExistsCode は商品コードが他の商品（削除済みを含む）で使われているかどうか。
func (r *ProductRepository) ExistsCode(ctx context.Context, productCode string, excludeProductID int) (bool, error) {
	var exists bool
	err := r.db.QueryRow(ctx,
		`SELECT EXISTS (SELECT 1 FROM m_product WHERE product_code = @productCode AND product_id <> @excludeId)`,
		pgx.NamedArgs{"productCode": productCode, "excludeId": excludeProductID}).Scan(&exists)
	return exists, err
}

func (r *ProductRepository) Insert(ctx context.Context, p model.Product) (int, error) {
	var id int
	err := r.db.QueryRow(ctx, `
		INSERT INTO m_product (product_code, product_name, category, unit_price)
		VALUES (@productCode, @productName, NULLIF(@category, ''), @unitPrice)
		RETURNING product_id`, productArgs(p)).Scan(&id)
	return id, err
}

// Update は version が一致する場合だけ更新し、version を 1 進める。戻り値は更新件数。
func (r *ProductRepository) Update(ctx context.Context, p model.Product) (int64, error) {
	tag, err := r.db.Exec(ctx, `
		UPDATE m_product
		SET product_code = @productCode,
		    product_name = @productName,
		    category     = NULLIF(@category, ''),
		    unit_price   = @unitPrice,
		    version      = version + 1,
		    updated_at   = LOCALTIMESTAMP(0)
		WHERE product_id = @productId AND version = @version AND is_deleted = false`, productArgs(p))
	return tag.RowsAffected(), err
}

// Delete は論理削除する。戻り値は更新件数。
func (r *ProductRepository) Delete(ctx context.Context, productID, version int) (int64, error) {
	tag, err := r.db.Exec(ctx, `
		UPDATE m_product
		SET is_deleted = true, version = version + 1, updated_at = LOCALTIMESTAMP(0)
		WHERE product_id = @productId AND version = @version AND is_deleted = false`,
		pgx.NamedArgs{"productId": productID, "version": version})
	return tag.RowsAffected(), err
}

func productArgs(p model.Product) pgx.NamedArgs {
	return pgx.NamedArgs{
		"productId":   p.ProductID,
		"productCode": p.ProductCode,
		"productName": p.ProductName,
		"category":    p.Category,
		"unitPrice":   p.UnitPrice,
		"version":     p.Version,
	}
}
