package web

import (
	"fmt"
	"net/http"

	"ordermanagement/internal/model"
)

func (s *Server) customerIndex(w http.ResponseWriter, r *http.Request) error {
	cond := model.CustomerSearchCondition{
		CustomerCode: queryString(r, "customer_code"),
		CustomerName: queryString(r, "customer_name"),
		Page:         queryInt(r, "page"),
	}
	result, err := s.customers.Search(r.Context(), cond)
	if err != nil {
		return err
	}
	return s.render(w, r, "customers/index", viewData{"Cond": cond, "Result": result})
}

func (s *Server) customerCreate(w http.ResponseWriter, r *http.Request) error {
	return s.renderCustomerEdit(w, r, CustomerForm{}, FieldErrors{}, nil)
}

func (s *Server) customerStore(w http.ResponseWriter, r *http.Request) error {
	form := parseCustomerForm(r, 0)
	customer, errs := form.Validate()
	if len(errs) > 0 {
		return s.renderCustomerEdit(w, r, form, errs, nil)
	}

	if err := s.customers.Create(r.Context(), customer); err != nil {
		if msg, ok := businessMessage(err); ok {
			return s.renderCustomerEdit(w, r, form, errs, []string{msg})
		}
		return err
	}
	return redirect(w, r, "/Customers", flash{Message: fmt.Sprintf("顧客「%s」を登録しました。", customer.CustomerName)})
}

func (s *Server) customerEdit(w http.ResponseWriter, r *http.Request) error {
	id, err := pathID(r)
	if err != nil {
		return err
	}
	customer, err := s.customers.FindByID(r.Context(), id)
	if err != nil {
		return err
	}
	if customer == nil {
		return errNotFound
	}
	return s.renderCustomerEdit(w, r, customerFormOf(*customer), FieldErrors{}, nil)
}

func (s *Server) customerUpdate(w http.ResponseWriter, r *http.Request) error {
	id, err := pathID(r)
	if err != nil {
		return err
	}
	form := parseCustomerForm(r, id)
	customer, errs := form.Validate()
	if len(errs) > 0 {
		return s.renderCustomerEdit(w, r, form, errs, nil)
	}

	if err := s.customers.Update(r.Context(), customer); err != nil {
		if msg, ok := businessMessage(err); ok {
			return s.renderCustomerEdit(w, r, form, errs, []string{msg})
		}
		return err
	}
	return redirect(w, r, "/Customers", flash{Message: fmt.Sprintf("顧客「%s」を更新しました。", customer.CustomerName)})
}

func (s *Server) customerDelete(w http.ResponseWriter, r *http.Request) error {
	id, err := pathID(r)
	if err != nil {
		return err
	}
	version, _ := parseVersion(r)

	if err := s.customers.Delete(r.Context(), id, version); err != nil {
		if msg, ok := businessMessage(err); ok {
			return redirect(w, r, "/Customers", flash{Error: msg})
		}
		return err
	}
	return redirect(w, r, "/Customers", flash{Message: "顧客を削除しました。"})
}

func (s *Server) renderCustomerEdit(w http.ResponseWriter, r *http.Request, form CustomerForm, errs FieldErrors, businessErrors []string) error {
	return s.render(w, r, "customers/edit", viewData{
		"IsNew":          form.CustomerID == 0,
		"Form":           form,
		"Errors":         errs,
		"BusinessErrors": businessErrors,
	})
}
