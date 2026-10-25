package web

import (
	"fmt"
	"net/http"

	"ordermanagement/internal/model"
)

func (s *Server) productIndex(w http.ResponseWriter, r *http.Request) error {
	cond := model.ProductSearchCondition{
		ProductCode: queryString(r, "product_code"),
		ProductName: queryString(r, "product_name"),
		Category:    queryString(r, "category"),
		Page:        queryInt(r, "page"),
	}
	result, err := s.products.Search(r.Context(), cond)
	if err != nil {
		return err
	}
	categories, err := s.products.Categories(r.Context())
	if err != nil {
		return err
	}
	return s.render(w, r, "products/index", viewData{"Cond": cond, "Categories": categories, "Result": result})
}

func (s *Server) productCreate(w http.ResponseWriter, r *http.Request) error {
	return s.renderProductEdit(w, r, ProductForm{UnitPrice: "0"}, FieldErrors{}, nil)
}

func (s *Server) productStore(w http.ResponseWriter, r *http.Request) error {
	form := parseProductForm(r, 0)
	product, errs := form.Validate()
	if len(errs) > 0 {
		return s.renderProductEdit(w, r, form, errs, nil)
	}

	if err := s.products.Create(r.Context(), product); err != nil {
		if msg, ok := businessMessage(err); ok {
			return s.renderProductEdit(w, r, form, errs, []string{msg})
		}
		return err
	}
	return redirect(w, r, "/Products", flash{Message: fmt.Sprintf("商品「%s」を登録しました。", product.ProductName)})
}

func (s *Server) productEdit(w http.ResponseWriter, r *http.Request) error {
	id, err := pathID(r)
	if err != nil {
		return err
	}
	product, err := s.products.FindByID(r.Context(), id)
	if err != nil {
		return err
	}
	if product == nil {
		return errNotFound
	}
	return s.renderProductEdit(w, r, productFormOf(*product), FieldErrors{}, nil)
}

func (s *Server) productUpdate(w http.ResponseWriter, r *http.Request) error {
	id, err := pathID(r)
	if err != nil {
		return err
	}
	form := parseProductForm(r, id)
	product, errs := form.Validate()
	if len(errs) > 0 {
		return s.renderProductEdit(w, r, form, errs, nil)
	}

	if err := s.products.Update(r.Context(), product); err != nil {
		if msg, ok := businessMessage(err); ok {
			return s.renderProductEdit(w, r, form, errs, []string{msg})
		}
		return err
	}
	return redirect(w, r, "/Products", flash{Message: fmt.Sprintf("商品「%s」を更新しました。", product.ProductName)})
}

func (s *Server) productDelete(w http.ResponseWriter, r *http.Request) error {
	id, err := pathID(r)
	if err != nil {
		return err
	}
	version, _ := parseVersion(r)

	if err := s.products.Delete(r.Context(), id, version); err != nil {
		if msg, ok := businessMessage(err); ok {
			return redirect(w, r, "/Products", flash{Error: msg})
		}
		return err
	}
	return redirect(w, r, "/Products", flash{Message: "商品を削除しました。"})
}

func (s *Server) renderProductEdit(w http.ResponseWriter, r *http.Request, form ProductForm, errs FieldErrors, businessErrors []string) error {
	return s.render(w, r, "products/edit", viewData{
		"IsNew":          form.ProductID == 0,
		"Form":           form,
		"Errors":         errs,
		"BusinessErrors": businessErrors,
	})
}
