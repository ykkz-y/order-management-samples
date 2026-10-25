package service

import (
	"context"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgxpool"

	"ordermanagement/internal/model"
	"ordermanagement/internal/repository"
)

// TaxRatePercent は消費税率（%）。
const TaxRatePercent = 10

type OrderService struct {
	pool *pgxpool.Pool
	repo *repository.OrderRepository // トランザクション外で使う
}

func NewOrderService(pool *pgxpool.Pool) *OrderService {
	return &OrderService{pool: pool, repo: repository.NewOrderRepository(pool)}
}

func (s *OrderService) Search(ctx context.Context, cond model.OrderSearchCondition) (model.Page[model.Order], error) {
	return s.repo.Search(ctx, cond)
}

func (s *OrderService) FindByID(ctx context.Context, orderID int) (*model.Order, error) {
	return s.repo.FindByID(ctx, orderID)
}

func (s *OrderService) FindRecent(ctx context.Context) ([]model.Order, error) {
	return s.repo.FindRecent(ctx)
}

func (s *OrderService) DashboardSummary(ctx context.Context) (model.DashboardSummary, error) {
	return s.repo.DashboardSummary(ctx)
}

// Create は受注を登録し、採番された受注 ID を返す。
// ヘッダと明細を 1 トランザクションで登録し、途中でエラーになった場合はすべてロールバックされる。
func (s *OrderService) Create(ctx context.Context, order model.Order) (int, error) {
	if err := calculate(&order); err != nil {
		return 0, err
	}
	order.Status = model.StatusReceived

	var orderID int
	err := pgx.BeginFunc(ctx, s.pool, func(tx pgx.Tx) error {
		repo := repository.NewOrderRepository(tx)
		var err error
		if orderID, err = repo.Insert(ctx, order); err != nil {
			return err
		}
		return insertDetails(ctx, repo, orderID, order.Details)
	})
	return orderID, err
}

// Update は受注を変更する（明細は全件入れ替え）。変更できるのは「受注」状態のものだけ。
func (s *OrderService) Update(ctx context.Context, order model.Order) error {
	if err := calculate(&order); err != nil {
		return err
	}

	return pgx.BeginFunc(ctx, s.pool, func(tx pgx.Tx) error {
		repo := repository.NewOrderRepository(tx)
		if err := checkUpdated(repo.Update(ctx, order)); err != nil {
			return err
		}
		if err := repo.DeleteDetails(ctx, order.OrderID); err != nil {
			return err
		}
		return insertDetails(ctx, repo, order.OrderID, order.Details)
	})
}

func (s *OrderService) Ship(ctx context.Context, orderID, version int) error {
	return checkUpdated(s.repo.UpdateStatus(ctx, orderID, version, model.StatusShipped))
}

func (s *OrderService) Cancel(ctx context.Context, orderID, version int) error {
	return checkUpdated(s.repo.UpdateStatus(ctx, orderID, version, model.StatusCancelled))
}

// calculate は明細に行番号と金額を振り、ヘッダの金額を計算する（消費税は円未満切り捨て）。
func calculate(order *model.Order) error {
	if len(order.Details) == 0 {
		return &BusinessError{Message: "明細を1行以上入力してください。"}
	}

	order.SubTotal = 0
	for i := range order.Details {
		d := &order.Details[i]
		d.RowNo = i + 1
		d.Amount = d.UnitPrice * int64(d.Quantity)
		order.SubTotal += d.Amount
	}
	order.TaxAmount = order.SubTotal * TaxRatePercent / 100
	order.TotalAmount = order.SubTotal + order.TaxAmount
	return nil
}

func insertDetails(ctx context.Context, repo *repository.OrderRepository, orderID int, details []model.OrderDetail) error {
	for _, d := range details {
		d.OrderID = orderID
		if err := repo.InsertDetail(ctx, d); err != nil {
			return err
		}
	}
	return nil
}
