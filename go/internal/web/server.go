// Package web は URL と処理の対応付け、入力チェック、画面の描画を受け持つ。
package web

import (
	"errors"
	"html/template"
	"io/fs"
	"log"
	"net/http"
	"strconv"

	"github.com/jackc/pgx/v5/pgxpool"

	"ordermanagement/internal/service"
)

type Server struct {
	mux       *http.ServeMux
	templates map[string]*template.Template
	customers *service.CustomerService
	products  *service.ProductService
	orders    *service.OrderService
}

// errNotFound をハンドラが返すと 404 を返す。
var errNotFound = errors.New("not found")

// NewServer はルーティングを設定した http.Handler を返す。
// assets には templates/ と static/ を含むファイルシステムを渡す。
func NewServer(pool *pgxpool.Pool, assets fs.FS) (http.Handler, error) {
	templates, err := loadTemplates(assets)
	if err != nil {
		return nil, err
	}
	s := &Server{
		mux:       http.NewServeMux(),
		templates: templates,
		customers: service.NewCustomerService(pool),
		products:  service.NewProductService(pool),
		orders:    service.NewOrderService(pool),
	}

	s.handle("GET /{$}", s.home)

	s.handle("GET /Customers", s.customerIndex)
	s.handle("GET /Customers/Create", s.customerCreate)
	s.handle("POST /Customers/Create", s.customerStore)
	s.handle("GET /Customers/Edit/{id}", s.customerEdit)
	s.handle("POST /Customers/Edit/{id}", s.customerUpdate)
	s.handle("POST /Customers/Delete/{id}", s.customerDelete)

	s.handle("GET /Products", s.productIndex)
	s.handle("GET /Products/Create", s.productCreate)
	s.handle("POST /Products/Create", s.productStore)
	s.handle("GET /Products/Edit/{id}", s.productEdit)
	s.handle("POST /Products/Edit/{id}", s.productUpdate)
	s.handle("POST /Products/Delete/{id}", s.productDelete)

	s.handle("GET /Orders", s.orderIndex)
	s.handle("GET /Orders/Create", s.orderCreate)
	s.handle("POST /Orders/Create", s.orderStore)
	s.handle("GET /Orders/Details/{id}", s.orderDetails)
	s.handle("GET /Orders/Edit/{id}", s.orderEdit)
	s.handle("POST /Orders/Edit/{id}", s.orderUpdate)
	s.handle("POST /Orders/Ship/{id}", s.orderShip)
	s.handle("POST /Orders/Cancel/{id}", s.orderCancel)

	// CSS・JavaScript など（static/ 配下をそのまま返す）
	static, err := fs.Sub(assets, "static")
	if err != nil {
		return nil, err
	}
	files := http.FileServerFS(static)
	for _, pattern := range []string{"GET /css/", "GET /js/", "GET /lib/", "GET /favicon.ico"} {
		s.mux.Handle(pattern, files)
	}

	// CSRF 対策：ブラウザが付ける Sec-Fetch-Site / Origin ヘッダを見て、他サイトからの POST を拒否する
	return http.NewCrossOriginProtection().Handler(s.mux), nil
}

// handle はエラーを返すハンドラを登録する。
// errNotFound なら 404、それ以外のエラーはログに出して 500 を返す。
func (s *Server) handle(pattern string, h func(http.ResponseWriter, *http.Request) error) {
	s.mux.HandleFunc(pattern, func(w http.ResponseWriter, r *http.Request) {
		err := h(w, r)
		if errors.Is(err, errNotFound) {
			http.NotFound(w, r)
		} else if err != nil {
			log.Printf("ERROR %s %s: %v", r.Method, r.URL.Path, err)
			http.Error(w, "サーバーでエラーが発生しました。", http.StatusInternalServerError)
		}
	})
}

// pathID は URL の {id} を取り出す。数字でなければ 404。
func pathID(r *http.Request) (int, error) {
	id, err := strconv.Atoi(r.PathValue("id"))
	if err != nil || id <= 0 {
		return 0, errNotFound
	}
	return id, nil
}

// businessMessage は err が業務エラーならそのメッセージを返す。
func businessMessage(err error) (string, bool) {
	var be *service.BusinessError
	if errors.As(err, &be) {
		return be.Message, true
	}
	return "", false
}

// redirect は処理結果のメッセージを付けて別の画面へ移動する（POST 後のリダイレクト）。
func redirect(w http.ResponseWriter, r *http.Request, url string, f flash) error {
	setFlash(w, f)
	http.Redirect(w, r, url, http.StatusSeeOther)
	return nil
}
