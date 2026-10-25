package web

import (
	"context"
	"fmt"
	"net/http"
	"strconv"
	"time"

	"ordermanagement/internal/model"
)

func (s *Server) orderIndex(w http.ResponseWriter, r *http.Request) error {
	cond := model.OrderSearchCondition{
		OrderNo:       queryString(r, "order_no"),
		CustomerID:    queryInt(r, "customer_id"),
		OrderDateFrom: queryDate(r, "order_date_from"),
		OrderDateTo:   queryDate(r, "order_date_to"),
		Status:        queryStatus(r, "status"),
		Page:          queryInt(r, "page"),
	}
	result, err := s.orders.Search(r.Context(), cond)
	if err != nil {
		return err
	}
	customers, err := s.customers.FindAll(r.Context())
	if err != nil {
		return err
	}
	return s.render(w, r, "orders/index", viewData{
		"Cond":      cond,
		"Customers": customers,
		"Statuses":  model.OrderStatuses,
		"Result":    result,
	})
}

func (s *Server) orderDetails(w http.ResponseWriter, r *http.Request) error {
	order, err := s.findOrder(r)
	if err != nil {
		return err
	}
	return s.render(w, r, "orders/details", viewData{"Order": order})
}

func (s *Server) orderCreate(w http.ResponseWriter, r *http.Request) error {
	return s.renderOrderEdit(w, r, OrderForm{OrderDate: time.Now().Format(time.DateOnly)}, nil)
}

func (s *Server) orderStore(w http.ResponseWriter, r *http.Request) error {
	form, err := parseOrderForm(r)
	if err != nil {
		return err
	}
	order, messages := form.Validate()
	if len(messages) > 0 {
		return s.renderOrderEdit(w, r, form, messages)
	}

	orderID, err := s.orders.Create(r.Context(), order)
	if err != nil {
		if msg, ok := businessMessage(err); ok {
			return s.renderOrderEdit(w, r, form, []string{msg})
		}
		return err
	}
	return redirect(w, r, detailsURL(orderID), flash{Message: "受注を登録しました。"})
}

func (s *Server) orderEdit(w http.ResponseWriter, r *http.Request) error {
	order, err := s.findOrder(r)
	if err != nil {
		return err
	}
	if !order.CanEdit() {
		return redirect(w, r, detailsURL(order.OrderID), flash{Error: order.Status.Label() + "の受注は変更できません。"})
	}
	return s.renderOrderEdit(w, r, orderFormOf(*order), nil)
}

func (s *Server) orderUpdate(w http.ResponseWriter, r *http.Request) error {
	current, err := s.findOrder(r)
	if err != nil {
		return err
	}
	form, err := parseOrderForm(r)
	if err != nil {
		return err
	}
	form.OrderID, form.OrderNo = current.OrderID, current.OrderNo
	order, messages := form.Validate()
	if len(messages) > 0 {
		return s.renderOrderEdit(w, r, form, messages)
	}

	if err := s.orders.Update(r.Context(), order); err != nil {
		if msg, ok := businessMessage(err); ok {
			return s.renderOrderEdit(w, r, form, []string{msg})
		}
		return err
	}
	return redirect(w, r, detailsURL(order.OrderID), flash{Message: "受注を更新しました。"})
}

func (s *Server) orderShip(w http.ResponseWriter, r *http.Request) error {
	return s.changeStatus(w, r, s.orders.Ship, "出荷済にしました。")
}

func (s *Server) orderCancel(w http.ResponseWriter, r *http.Request) error {
	return s.changeStatus(w, r, s.orders.Cancel, "受注をキャンセルしました。")
}

func (s *Server) changeStatus(w http.ResponseWriter, r *http.Request,
	change func(ctx context.Context, orderID, version int) error, message string) error {
	id, err := pathID(r)
	if err != nil {
		return err
	}
	version, _ := parseVersion(r)

	if err := change(r.Context(), id, version); err != nil {
		if msg, ok := businessMessage(err); ok {
			return redirect(w, r, detailsURL(id), flash{Error: msg})
		}
		return err
	}
	return redirect(w, r, detailsURL(id), flash{Message: message})
}

func (s *Server) findOrder(r *http.Request) (*model.Order, error) {
	id, err := pathID(r)
	if err != nil {
		return nil, err
	}
	order, err := s.orders.FindByID(r.Context(), id)
	if err != nil {
		return nil, err
	}
	if order == nil {
		return nil, errNotFound
	}
	return order, nil
}

// renderOrderEdit は受注の登録（form.OrderID が 0）と変更で共通の入力画面を表示する。
func (s *Server) renderOrderEdit(w http.ResponseWriter, r *http.Request, form OrderForm, messages []string) error {
	if len(form.Details) == 0 {
		form.Details = []OrderDetailForm{{UnitPrice: "0", Quantity: "1"}}
	}
	customers, err := s.customers.FindAll(r.Context())
	if err != nil {
		return err
	}
	products, err := s.products.FindAll(r.Context())
	if err != nil {
		return err
	}
	return s.render(w, r, "orders/edit", viewData{
		"IsNew":     form.OrderID == 0,
		"Form":      form,
		"Messages":  messages,
		"Customers": customers,
		"Products":  products,
	})
}

func detailsURL(orderID int) string {
	return fmt.Sprintf("/Orders/Details/%d", orderID)
}

// parseVersion は削除・出荷・キャンセルのフォームで送られる version を取り出す。
func parseVersion(r *http.Request) (int, error) {
	return strconv.Atoi(postValue(r, "version"))
}
