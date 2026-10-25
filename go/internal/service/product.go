package service

import (
	"context"
	"fmt"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgxpool"

	"ordermanagement/internal/model"
	"ordermanagement/internal/repository"
)

type ProductService struct {
	pool *pgxpool.Pool
	repo *repository.ProductRepository // トランザクション外で使う
}

func NewProductService(pool *pgxpool.Pool) *ProductService {
	return &ProductService{pool: pool, repo: repository.NewProductRepository(pool)}
}

func (s *ProductService) Search(ctx context.Context, cond model.ProductSearchCondition) (model.Page[model.Product], error) {
	return s.repo.Search(ctx, cond)
}

func (s *ProductService) FindAll(ctx context.Context) ([]model.Product, error) {
	return s.repo.FindAll(ctx)
}

func (s *ProductService) Categories(ctx context.Context) ([]string, error) {
	return s.repo.Categories(ctx)
}

func (s *ProductService) FindByID(ctx context.Context, productID int) (*model.Product, error) {
	return s.repo.FindByID(ctx, productID)
}

func (s *ProductService) Create(ctx context.Context, p model.Product) error {
	return pgx.BeginFunc(ctx, s.pool, func(tx pgx.Tx) error {
		repo := repository.NewProductRepository(tx)
		if err := ensureProductCodeIsUnique(ctx, repo, p.ProductCode, 0); err != nil {
			return err
		}
		_, err := repo.Insert(ctx, p)
		return err
	})
}

func (s *ProductService) Update(ctx context.Context, p model.Product) error {
	return pgx.BeginFunc(ctx, s.pool, func(tx pgx.Tx) error {
		repo := repository.NewProductRepository(tx)
		if err := ensureProductCodeIsUnique(ctx, repo, p.ProductCode, p.ProductID); err != nil {
			return err
		}
		return checkUpdated(repo.Update(ctx, p))
	})
}

// Delete は論理削除する。
func (s *ProductService) Delete(ctx context.Context, productID, version int) error {
	return checkUpdated(s.repo.Delete(ctx, productID, version))
}

func ensureProductCodeIsUnique(ctx context.Context, repo *repository.ProductRepository, code string, excludeID int) error {
	exists, err := repo.ExistsCode(ctx, code, excludeID)
	if err != nil {
		return err
	}
	if exists {
		return &BusinessError{Message: fmt.Sprintf("商品コード「%s」は既に使用されています。", code)}
	}
	return nil
}
