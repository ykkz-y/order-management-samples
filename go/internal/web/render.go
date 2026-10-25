package web

import (
	"bytes"
	"fmt"
	"html/template"
	"io/fs"
	"net/http"
	"path"
	"strconv"
	"strings"
	"time"
)

// viewData はテンプレートに渡す値。
type viewData map[string]any

// loadTemplates は画面ごとに「共通レイアウト + 部品 + 画面」を組み合わせたテンプレートを作る。
// キーは "customers/index" のような templates/ からの相対パス（拡張子なし）。
func loadTemplates(assets fs.FS) (map[string]*template.Template, error) {
	pages, err := fs.Glob(assets, "templates/*/*.html")
	if err != nil {
		return nil, err
	}

	templates := make(map[string]*template.Template)
	for _, page := range pages {
		t, err := template.New("layout.html").Funcs(templateFuncs).
			ParseFS(assets, "templates/layout.html", "templates/partials.html", page)
		if err != nil {
			return nil, err
		}
		name := strings.TrimSuffix(strings.TrimPrefix(page, "templates/"), path.Ext(page))
		templates[name] = t
	}
	return templates, nil
}

// render は画面を描画する。前の画面から引き継いだメッセージ（flash）もここで表示する。
func (s *Server) render(w http.ResponseWriter, r *http.Request, name string, data viewData) error {
	t, ok := s.templates[name]
	if !ok {
		return fmt.Errorf("template %q not found", name)
	}
	data["Flash"] = takeFlash(w, r)

	// 途中でエラーになったとき中途半端な HTML を返さないよう、いったんバッファに出力する
	var buf bytes.Buffer
	if err := t.ExecuteTemplate(&buf, "layout", data); err != nil {
		return err
	}
	w.Header().Set("Content-Type", "text/html; charset=utf-8")
	_, err := buf.WriteTo(w)
	return err
}

var templateFuncs = template.FuncMap{
	"number":     formatNumber,
	"date":       func(t time.Time) string { return t.Format("2006/01/02") },
	"datetime":   func(t time.Time) string { return t.Format("2006/01/02 15:04") },
	"fieldError": fieldError,
}

// formatNumber は 3 桁区切りの文字列にする。
func formatNumber(value any) string {
	var n int64
	switch v := value.(type) {
	case int:
		n = int64(v)
	case int64:
		n = v
	default:
		return fmt.Sprint(value)
	}

	digits := strconv.FormatInt(n, 10)
	sign := ""
	if n < 0 {
		sign, digits = "-", digits[1:]
	}
	var b strings.Builder
	for i, c := range digits {
		if i > 0 && (len(digits)-i)%3 == 0 {
			b.WriteByte(',')
		}
		b.WriteRune(c)
	}
	return sign + b.String()
}

// fieldError は入力欄の下に出すエラーメッセージの span。jQuery Validation もこの span に表示する。
func fieldError(errs FieldErrors, field string) template.HTML {
	class := "field-validation-valid"
	if errs.Has(field) {
		class = "field-validation-error"
	}
	return template.HTML(fmt.Sprintf(
		`<span class="text-danger small %s" data-valmsg-for="%s" data-valmsg-replace="true">%s</span>`,
		class, template.HTMLEscapeString(field), template.HTMLEscapeString(errs[field])))
}
