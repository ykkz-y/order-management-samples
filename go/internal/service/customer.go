package service

import (
	"context"
	"fmt"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgxpool"

	"ordermanagement/internal/model"
	"ordermanagement/internal/repository"
)

type CustomerService struct {
	pool *pgxpool.Pool
	repo *repository.CustomerRepository // トランザクション外で使う
}

func NewCustomerService(pool *pgxpool.Pool) *CustomerService {
	return &CustomerService{pool: pool, repo: repository.NewCustomerRepository(pool)}
}

func (s *CustomerService) Search(ctx context.Context, cond model.CustomerSearchCondition) (model.Page[model.Customer], error) {
	return s.repo.Search(ctx, cond)
}

func (s *CustomerService) FindAll(ctx context.Context) ([]model.Customer, error) {
	return s.repo.FindAll(ctx)
}

func (s *CustomerService) FindByID(ctx context.Context, customerID int) (*model.Customer, error) {
	return s.repo.FindByID(ctx, customerID)
}

func (s *CustomerService) Create(ctx context.Context, c model.Customer) error {
	return pgx.BeginFunc(ctx, s.pool, func(tx pgx.Tx) error {
		repo := repository.NewCustomerRepository(tx)
		if err := ensureCustomerCodeIsUnique(ctx, repo, c.CustomerCode, 0); err != nil {
			return err
		}
		_, err := repo.Insert(ctx, c)
		return err
	})
}

func (s *CustomerService) Update(ctx context.Context, c model.Customer) error {
	return pgx.BeginFunc(ctx, s.pool, func(tx pgx.Tx) error {
		repo := repository.NewCustomerRepository(tx)
		if err := ensureCustomerCodeIsUnique(ctx, repo, c.CustomerCode, c.CustomerID); err != nil {
			return err
		}
		return checkUpdated(repo.Update(ctx, c))
	})
}

// Delete は論理削除する。
func (s *CustomerService) Delete(ctx context.Context, customerID, version int) error {
	return checkUpdated(s.repo.Delete(ctx, customerID, version))
}

func ensureCustomerCodeIsUnique(ctx context.Context, repo *repository.CustomerRepository, code string, excludeID int) error {
	exists, err := repo.ExistsCode(ctx, code, excludeID)
	if err != nil {
		return err
	}
	if exists {
		return &BusinessError{Message: fmt.Sprintf("顧客コード「%s」は既に使用されています。", code)}
	}
	return nil
}
