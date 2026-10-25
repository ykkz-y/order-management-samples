package web

import (
	"maps"
	"net/http"
	"regexp"
	"slices"
	"strconv"
	"strings"
	"time"
	"unicode/utf8"

	"ordermanagement/internal/model"
)

// 画面の入力内容は、再表示できるよう入力されたままの文字列で保持し、
// Validate で入力チェックしてから model の型に変換する。

// FieldErrors は項目名 → エラーメッセージ（項目ごとに最初の 1 件）。
type FieldErrors map[string]string

func (e FieldErrors) Has(field string) bool {
	_, ok := e[field]
	return ok
}

func (e FieldErrors) add(field, message string) {
	if !e.Has(field) {
		e[field] = message
	}
}

// InputClass は入力欄の class。エラーがある欄は赤枠にする。
func (e FieldErrors) InputClass(field string) string {
	if e.Has(field) {
		return "form-control input-validation-error"
	}
	return "form-control"
}

const invalidFormat = "入力値の形式が正しくありません。"

var (
	codePattern       = regexp.MustCompile(`^[0-9A-Za-z]{1,10}$`)
	postalCodePattern = regexp.MustCompile(`^\d{3}-\d{4}$`)
	telPattern        = regexp.MustCompile(`^[0-9\-]{1,20}$`)
	emailPattern      = regexp.MustCompile(`^[^@]+@[^@]+$`)
	detailFieldName   = regexp.MustCompile(`^details\[(\d+)\]\[(product_id|unit_price|quantity)\]$`)
)

func tooLong(value string, max int) bool {
	return utf8.RuneCountInString(value) > max
}

// postValue はフォームの値を前後の空白を除いて取り出す。
func postValue(r *http.Request, key string) string {
	return strings.TrimSpace(r.PostFormValue(key))
}

// ---- 検索条件（不正な値は「指定なし」として扱う）----

func queryString(r *http.Request, key string) string {
	return strings.TrimSpace(r.URL.Query().Get(key))
}

func queryInt(r *http.Request, key string) int {
	n, _ := strconv.Atoi(queryString(r, key))
	return n
}

func queryDate(r *http.Request, key string) string {
	value := queryString(r, key)
	if _, err := time.Parse(time.DateOnly, value); err != nil {
		return ""
	}
	return value
}

func queryStatus(r *http.Request, key string) *model.OrderStatus {
	n, err := strconv.Atoi(queryString(r, key))
	status := model.OrderStatus(n)
	if err != nil || !status.Valid() {
		return nil
	}
	return &status
}

// ---- 顧客 ----

type CustomerForm struct {
	CustomerID   int // 0 なら新規登録
	Version      int
	CustomerCode string
	CustomerName string
	CustomerKana string
	PostalCode   string
	Address      string
	Tel          string
	Email        string
}

func customerFormOf(c model.Customer) CustomerForm {
	return CustomerForm{
		CustomerID: c.CustomerID, Version: c.Version,
		CustomerCode: c.CustomerCode, CustomerName: c.CustomerName, CustomerKana: c.CustomerKana,
		PostalCode: c.PostalCode, Address: c.Address, Tel: c.Tel, Email: c.Email,
	}
}

func parseCustomerForm(r *http.Request, customerID int) CustomerForm {
	version, _ := strconv.Atoi(postValue(r, "version"))
	return CustomerForm{
		CustomerID:   customerID,
		Version:      version,
		CustomerCode: postValue(r, "customer_code"),
		CustomerName: postValue(r, "customer_name"),
		CustomerKana: postValue(r, "customer_kana"),
		PostalCode:   postValue(r, "postal_code"),
		Address:      postValue(r, "address"),
		Tel:          postValue(r, "tel"),
		Email:        postValue(r, "email"),
	}
}

func (f CustomerForm) Validate() (model.Customer, FieldErrors) {
	errs := FieldErrors{}
	if f.CustomerCode == "" {
		errs.add("customer_code", "顧客コードを入力してください。")
	} else if !codePattern.MatchString(f.CustomerCode) {
		errs.add("customer_code", "顧客コードは半角英数字10文字以内で入力してください。")
	}
	if f.CustomerName == "" {
		errs.add("customer_name", "顧客名を入力してください。")
	} else if tooLong(f.CustomerName, 100) {
		errs.add("customer_name", "顧客名は100文字以内で入力してください。")
	}
	if tooLong(f.CustomerKana, 100) {
		errs.add("customer_kana", "顧客名カナは100文字以内で入力してください。")
	}
	if f.PostalCode != "" && !postalCodePattern.MatchString(f.PostalCode) {
		errs.add("postal_code", "郵便番号は 123-4567 の形式で入力してください。")
	}
	if tooLong(f.Address, 200) {
		errs.add("address", "住所は200文字以内で入力してください。")
	}
	if f.Tel != "" && !telPattern.MatchString(f.Tel) {
		errs.add("tel", "電話番号は半角数字とハイフンで入力してください。")
	}
	if f.Email != "" && !emailPattern.MatchString(f.Email) {
		errs.add("email", "メールアドレスの形式が正しくありません。")
	} else if tooLong(f.Email, 100) {
		errs.add("email", "メールアドレスは100文字以内で入力してください。")
	}

	return model.Customer{
		CustomerID: f.CustomerID, Version: f.Version,
		CustomerCode: f.CustomerCode, CustomerName: f.CustomerName, CustomerKana: f.CustomerKana,
		PostalCode: f.PostalCode, Address: f.Address, Tel: f.Tel, Email: f.Email,
	}, errs
}

// ---- 商品 ----

type ProductForm struct {
	ProductID   int // 0 なら新規登録
	Version     int
	ProductCode string
	ProductName string
	Category    string
	UnitPrice   string
}

func productFormOf(p model.Product) ProductForm {
	return ProductForm{
		ProductID: p.ProductID, Version: p.Version,
		ProductCode: p.ProductCode, ProductName: p.ProductName, Category: p.Category,
		UnitPrice: strconv.FormatInt(p.UnitPrice, 10),
	}
}

func parseProductForm(r *http.Request, productID int) ProductForm {
	version, _ := strconv.Atoi(postValue(r, "version"))
	return ProductForm{
		ProductID:   productID,
		Version:     version,
		ProductCode: postValue(r, "product_code"),
		ProductName: postValue(r, "product_name"),
		Category:    postValue(r, "category"),
		UnitPrice:   postValue(r, "unit_price"),
	}
}

func (f ProductForm) Validate() (model.Product, FieldErrors) {
	errs := FieldErrors{}
	if f.ProductCode == "" {
		errs.add("product_code", "商品コードを入力してください。")
	} else if !codePattern.MatchString(f.ProductCode) {
		errs.add("product_code", "商品コードは半角英数字10文字以内で入力してください。")
	}
	if f.ProductName == "" {
		errs.add("product_name", "商品名を入力してください。")
	} else if tooLong(f.ProductName, 100) {
		errs.add("product_name", "商品名は100文字以内で入力してください。")
	}
	if tooLong(f.Category, 50) {
		errs.add("category", "カテゴリは50文字以内で入力してください。")
	}
	unitPrice, err := strconv.ParseInt(f.UnitPrice, 10, 64)
	if f.UnitPrice == "" {
		errs.add("unit_price", "単価を入力してください。")
	} else if err != nil {
		errs.add("unit_price", invalidFormat)
	} else if unitPrice < 0 || unitPrice > 99999999 {
		errs.add("unit_price", "単価は0～99999999の範囲で入力してください。")
	}

	return model.Product{
		ProductID: f.ProductID, Version: f.Version,
		ProductCode: f.ProductCode, ProductName: f.ProductName, Category: f.Category,
		UnitPrice: unitPrice,
	}, errs
}

// ---- 受注 ----

type OrderForm struct {
	OrderID    int    // 0 なら新規登録
	OrderNo    string // 変更時の表示用
	Version    int
	OrderDate  string
	CustomerID string
	Remarks    string
	Details    []OrderDetailForm
}

type OrderDetailForm struct {
	ProductID string
	UnitPrice string
	Quantity  string
}

// SelectsCustomer は顧客の選択肢を選択状態で表示するかどうか。
func (f OrderForm) SelectsCustomer(customerID int) bool {
	return f.CustomerID == strconv.Itoa(customerID)
}

// Selects は商品の選択肢を選択状態で表示するかどうか。
func (d OrderDetailForm) Selects(productID int) bool {
	return d.ProductID == strconv.Itoa(productID)
}

func orderFormOf(o model.Order) OrderForm {
	form := OrderForm{
		OrderID: o.OrderID, OrderNo: o.OrderNo, Version: o.Version,
		OrderDate:  o.OrderDate.Format(time.DateOnly),
		CustomerID: strconv.Itoa(o.CustomerID),
		Remarks:    o.Remarks,
	}
	for _, d := range o.Details {
		form.Details = append(form.Details, OrderDetailForm{
			ProductID: strconv.Itoa(d.ProductID),
			UnitPrice: strconv.FormatInt(d.UnitPrice, 10),
			Quantity:  strconv.Itoa(d.Quantity),
		})
	}
	return form
}

// parseOrderForm は受注の入力内容を取り出す。明細は details[0][product_id] の形で送信される。
func parseOrderForm(r *http.Request) (OrderForm, error) {
	if err := r.ParseForm(); err != nil {
		return OrderForm{}, err
	}
	version, _ := strconv.Atoi(postValue(r, "version"))
	form := OrderForm{
		Version:    version,
		OrderDate:  postValue(r, "order_date"),
		CustomerID: postValue(r, "customer_id"),
		Remarks:    postValue(r, "remarks"),
	}

	// 添字ごとに明細行をまとめ、添字の順に並べる
	rows := map[int]*OrderDetailForm{}
	for key, values := range r.PostForm {
		m := detailFieldName.FindStringSubmatch(key)
		if m == nil {
			continue
		}
		index, _ := strconv.Atoi(m[1])
		row, ok := rows[index]
		if !ok {
			row = &OrderDetailForm{}
			rows[index] = row
		}
		value := strings.TrimSpace(values[0])
		switch m[2] {
		case "product_id":
			row.ProductID = value
		case "unit_price":
			row.UnitPrice = value
		case "quantity":
			row.Quantity = value
		}
	}
	for _, index := range slices.Sorted(maps.Keys(rows)) {
		form.Details = append(form.Details, *rows[index])
	}
	return form, nil
}

// Validate は入力チェックをして、エラーメッセージを画面の項目順（明細は行番号順）に返す。
// 商品が選択されていない明細行は登録しない。
func (f OrderForm) Validate() (model.Order, []string) {
	var messages []string
	order := model.Order{OrderID: f.OrderID, Version: f.Version, Remarks: f.Remarks}

	if f.OrderDate == "" {
		messages = append(messages, "受注日を入力してください。")
	} else if date, err := time.Parse(time.DateOnly, f.OrderDate); err != nil {
		messages = append(messages, invalidFormat)
	} else {
		order.OrderDate = date
	}

	if f.CustomerID == "" {
		messages = append(messages, "顧客を選択してください。")
	} else if id, err := strconv.Atoi(f.CustomerID); err != nil {
		messages = append(messages, invalidFormat)
	} else {
		order.CustomerID = id
	}

	if tooLong(f.Remarks, 500) {
		messages = append(messages, "備考は500文字以内で入力してください。")
	}

	for _, row := range f.Details {
		productID, err := strconv.Atoi(row.ProductID)
		if row.ProductID != "" && err != nil {
			messages = append(messages, invalidFormat)
		}
		unitPrice, msg := parseRange(row.UnitPrice, 0, 99999999, "単価は0～99999999の範囲で入力してください。")
		if msg != "" {
			messages = append(messages, msg)
		}
		quantity, msg := parseRange(row.Quantity, 1, 9999, "数量は1～9999の範囲で入力してください。")
		if msg != "" {
			messages = append(messages, msg)
		}

		if productID != 0 {
			order.Details = append(order.Details, model.OrderDetail{
				ProductID: productID, UnitPrice: unitPrice, Quantity: int(quantity),
			})
		}
	}
	return order, messages
}

// parseRange は整数に変換して範囲をチェックする。エラーならメッセージを返す。
func parseRange(value string, min, max int64, rangeMessage string) (int64, string) {
	if value == "" {
		return 0, rangeMessage
	}
	n, err := strconv.ParseInt(value, 10, 64)
	if err != nil {
		return 0, invalidFormat
	}
	if n < min || n > max {
		return 0, rangeMessage
	}
	return n, ""
}
